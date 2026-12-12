"""Compare observed and static Lua names with old TextSource metadata."""

import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
import ctypes
from functools import lru_cache
import hashlib
import json
import re
import struct

from capstone import Cs, CS_ARCH_X86, CS_MODE_64
import pefile

from extract_lua_bindings import EXPECTED_HASH
from inspect_script_bindings import inspect_script_bindings
from workspace_paths import DOC, configured_path, output_path


IDENTIFIER = re.compile(rb"[A-Za-z_]\w*")
CLASS = re.compile(rb"(?:[A-Za-z_]\w*TextSource|TextSourceRoots)")
PROTOTYPE = re.compile(rb"\([^\x00-\x1f]*\) -> [\x20-\x7e]+")
MEMBER = re.compile(r"(?:Get|Set)(?=[A-Z])")
CALLABLE = {"direct-c-function", "c-closure-field"}
# The live dump links ts.<metatable> to CRootTextSource*MT. The generated
# native registration exposes that same root as TextSourceRoots.
ROOT_CLASS = "CRootTextSource"


def metadata_scope(scope):
    return "TextSourceRoots" if scope == ROOT_CLASS else scope


def old_scope_names(scope, classes, all_names):
    # The old JSON describes root aliases among the classes they return.
    return all_names if scope == ROOT_CLASS else classes.get(scope.removesuffix("TextSource"), set())


def load_old_catalogue():
    path = configured_path("vanillaPath") / "data/config/http/textsourcelist.json"
    text = path.read_text(encoding="utf-8-sig")
    # Keep valid JSON escapes and restore literal slashes in outdated comments.
    text = re.sub(r'\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4})|\\',
                  lambda match: "\\\\" if match[0] == "\\" else match[0], text)
    content = json.loads(text)
    old_classes = {name: {item["Alias"] for item in members} for name, members in content.items()}
    return old_classes, set.union(*old_classes.values())


class NativeEvidence:
    def __init__(self, pe):
        self.pe = pe
        self.disassembler = Cs(CS_ARCH_X86, CS_MODE_64)
        directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
        self.ranges = list(struct.iter_unpack("<III", pe.get_data(directory.VirtualAddress, directory.Size)))
        self.starts = [begin for begin, _, _ in self.ranges]

    def instructions(self, rva, max_size=3000):
        index = bisect_right(self.starts, rva) - 1
        if index < 0:
            return []
        begin, end, _ = self.ranges[index]
        if begin != rva or end - begin > max_size:
            return []
        return list(self.disassembler.disasm_lite(self.pe.get_data(begin, end - begin), begin))

    def referenced_string(self, instruction, register, offset=0):
        address, size, op, args = instruction
        prefix = f"{register}, [rip + "
        if op != "lea" or not args.startswith(prefix):
            return b""
        target = address + size + int(args[len(prefix):-1], 16)
        if not 0x4EC6000 <= target < 0x6450000:
            return b""
        return self.pe.get_string_at_rva(target + offset, 200) or b""

    @lru_cache(maxsize=None)
    def prototypes(self, rva, follow_helper=True):
        instructions = self.instructions(rva)
        results = []
        for index, instruction in enumerate(instructions):
            signature = self.referenced_string(instruction, "r8")
            if not PROTOTYPE.fullmatch(signature):
                continue
            after = instructions[index + 1:index + 12]
            if not any(op == "call" and arg == "0xf1af0" for _, _, op, arg in after):
                continue
            pointer = next(
                (name for row in after if (name := self.referenced_string(row, "rax", 16)).startswith(b".P6")),
                None,
            )
            native_type = undecorate_type(pointer) if pointer else None
            results.append((signature.decode("ascii"), instruction[0], native_type))
        if not results and follow_helper:
            for _, _, op, args in instructions:
                if op == "call" and args.startswith("0x") and 0x1260000 < int(args, 16) < 0x1390000:
                    results.extend(self.prototypes(int(args, 16), False))
        return results

    def textsource_prototypes(self):
        # This build's generated BindPythonInterface registration function.
        instructions = self.instructions(0x120A610, max_size=300000)
        results = defaultdict(list)
        scope = None
        for index, instruction in enumerate(instructions[:-2]):
            class_name = self.referenced_string(instruction, "r8")
            next_instruction, later_instruction = instructions[index + 1:index + 3]
            if CLASS.fullmatch(class_name) and next_instruction[2] == "mov" and next_instruction[3].startswith("rdx, "):
                scope = class_name.decode("ascii")
            member = self.referenced_string(instruction, "rdx")
            if not scope or not IDENTIFIER.fullmatch(member):
                continue
            if not (next_instruction[2] == "mov" and next_instruction[3].startswith("rcx, qword ptr [rsp + ")
                    and later_instruction[2] == "call" and later_instruction[3].startswith("0x")):
                continue
            target = int(later_instruction[3], 16)
            if not 0x1260000 < target < 0x1390000:
                continue
            for signature, rva, cpp_type in self.prototypes(target):
                results[(scope, member.decode("ascii"))].append({
                    "prototype": signature,
                    "prototype_reference_rva": hex(rva),
                    "registration_reference_rva": hex(instruction[0]),
                    "cpp_pointer_type": cpp_type,
                })
        return results

    @lru_cache(maxsize=None)
    def wrapper_arguments(self, wrapper_rva):
        """Only report stack checks that reject straight to the overload error."""
        instructions = self.instructions(wrapper_rva)
        blocks = {address: index for index, (address, _, _, _) in enumerate(instructions)}

        def jump_to_overload_error(row):
            _, _, op, args = row
            if op != "jne" or not args.startswith("0x"):
                return False
            target = blocks.get(int(args, 16))
            if target is None:
                return False
            for line in instructions[target:target + 4]:
                if self.referenced_string(line, "rdx") == b"no matching overload found":
                    return True
            return False

        for index, (address, _, op, args) in enumerate(instructions[:55]):
            if op != "sar" or not args.endswith(", 4") or index < 2:
                continue
            base = args.split(",")[0]
            previous = instructions[index - 1]
            if previous[2:] != ("sub", f"{base}, 0x10"):
                continue
            if index + 2 >= len(instructions):
                break
            count_check, reject = instructions[index + 1:index + 3]
            if not jump_to_overload_error(reject):
                continue
            register = {"rax": "eax", "rbx": "ebx", "rcx": "ecx", "rdx": "edx"}.get(base, base)
            if count_check[2:] == ("test", f"{register}, {register}"):
                return {"count": 0, "stack_check_rva": hex(address)}
            match = re.fullmatch(rf"{register}, (0x[0-9a-f]+|[0-9]+)", count_check[3])
            if count_check[2] != "cmp" or not match:
                continue
            count = int(match[1], 0)
            result = {"count": count, "stack_check_rva": hex(address)}
            if count == 1:
                for i in range(index + 3, min(len(instructions) - 1, index + 28)):
                    test, branch = instructions[i:i + 2]
                    if test[2] == "call":
                        break
                    if test[2] != "cmp" or not jump_to_overload_error(branch):
                        continue
                    prior = instructions[i - 1]
                    if re.fullmatch(r"(?:al|cl|dl), [134]", test[3]) and prior[2] == "and" and prior[3].endswith(", 0xf"):
                        result["type"] = {1: "boolean", 3: "number", 4: "string"}[int(test[3][-1])]
                        result["type_check_rva"] = hex(test[0])
                    if result.get("type") == "number" and test[3].endswith(", 0x13"):
                        result["type"] = "integer"
                        result["type_check_rva"] = hex(test[0])
            return result
        return None


def undecorate_type(name):
    buffer = ctypes.create_string_buffer(2048)
    result = ctypes.WinDLL("dbghelp").UnDecorateSymbolName(name[1:], buffer, len(buffer), 0x2000)
    return buffer.value.decode("ascii") if result else name.decode("ascii")


def runtime_rows(relative):
    if relative is None:
        return []
    with output_path(relative).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if not rows or set(rows[0]) != {"kind", "path", "detail"}:
        raise ValueError(f"{relative} has no well-formed runtime rows")
    return rows


def compare(static, prototypes, old_classes, old_names, live, native):
    live_by_name = defaultdict(list)
    for row in live:
        if row["kind"] == "function" and row["detail"] == "C":
            live_by_name[row["path"].split(".")[-1]].append(row["path"])

    for entry in static:
        if entry["kind"] not in CALLABLE:
            continue
        name = entry["name"]
        scopes = [scope.removesuffix("*MT") for scope in entry["metatable_candidates"]]
        old_scoped = set.union(set(), *(old_scope_names(scope, old_classes, old_names) for scope in scopes))
        base_name = MEMBER.sub("", name, count=1)
        spelling = "exact name in old catalogue" if name in old_names else "exact name absent"
        if name in old_scoped:
            spelling = "exact name in old class"
        elif base_name != name and base_name in old_scoped:
            spelling = "possible accessor of old class alias"

        same_class = [path for path in live_by_name[name] if any(path.startswith(f"registry.{scope}*MT.") for scope in scopes)]
        metadata = {scope: prototypes[(metadata_scope(scope), name)] for scope in scopes
                    if (metadata_scope(scope), name) in prototypes}
        yield {
            "name": name,
            "registration_kind": entry["kind"],
            "metatable_candidates": scopes,
            "old_catalogue": spelling,
            "lua_wrapper_rva": entry["wrapper_rva"],
            "lua_wrapper_parameter_evidence": native.wrapper_arguments(int(entry["wrapper_rva"], 16)),
            "python_textsource_metadata": metadata,
            "live_same_metatable_and_name": same_class,
            "live_other_exact_name_matches": [path for path in live_by_name[name] if path not in same_class],
        }


def live_only(static, live, old_names):
    static_by_name = defaultdict(list)
    for row in static:
        static_by_name[row["name"]].append(row)
    for row in live:
        if row["kind"] != "function" or row["detail"] != "C":
            continue
        path = row["path"]
        name = path.split(".")[-1]
        if name in old_names:
            continue
        qualified_scope = path.split(".")[1] if path.startswith("registry.") else None
        candidates = static_by_name.get(name, [])
        if qualified_scope and any(qualified_scope in candidate["metatable_candidates"] for candidate in candidates):
            continue
        yield {
            "path": path,
            "static_exact_name_site_count": len(candidates),
            "static_evidence_kinds": sorted({candidate["kind"] for candidate in candidates}),
        }


def live_scope(path):
    match = re.fullmatch(r"registry\.([^.*]+)\*MT\.([^.]+)", path)
    if match:
        return match[1]
    return None


def describe_lua_checks(checks):
    descriptions = set()
    for check in checks:
        count = check["count"]
        args = [check.get("type", "?")] if count == 1 else ["?"] * count
        descriptions.add("(" + ", ".join(args) + ")")
    return " | ".join(sorted(descriptions))


def embedded_script_parameters(native):
    source = native.pe.get_data(0x5090930, 0x475)
    definitions = {}
    types = {"entryPoint": "function", "label": "optional table key",
             "absTime": "number", "relTime": "number"}
    for match in re.finditer(rb"function (system\.\w+)\(([^)]*)\)", source):
        names = match[2].decode("ascii").split(", ") if match[2] else []
        definitions[match[1].decode("ascii")] = (
            "(" + ", ".join(f"{name}: {types[name]}" for name in names) + ")",
            hex(0x5090930 + match.start()),
        )
    return definitions


def vanilla_call_examples():
    root = configured_path("vanillaPath") / "data/script"
    sources = {
        "benchmark/benchmark.lua": {
            "render.benchmarkStarted": [("render.benchmarkStarted()", "()")],
            "render.benchmarkStopped": [("render.benchmarkStopped()", "()")],
        },
        "benchmark/bench.lua": {
            "game.setBenchTag": [
                ('game.setBenchTag("end seq ", tostring(sequenceInfo.cameraSequenceID))', "(string, string)"),
                ('game.setBenchTag("start seq ", playlist[nextSequence])', "(string, integer)"),
            ],
        },
        "automation/visitallmarkets.lua": {
            "session.getObjectGroupByProperty": [("session.getObjectGroupByProperty(735)", "(propertyID: integer)")],
            "session.selectNextObjectInWorld": [("session.selectNextObjectInWorld(true)", "(boolean)")],
        },
    }
    examples = {}
    for relative, members in sources.items():
        path = root / relative
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        for name, calls in members.items():
            for call, signature in calls:
                for number, line in enumerate(lines, 1):
                    if line.lstrip().startswith(call):
                        signatures, positions = examples.setdefault(name, ([], []))
                        signatures.append(signature)
                        positions.append(f"data/script/{relative}:{number}")
    return examples


def multiplayer_evidence():
    path = DOC / "reverse-engineering" / "lua-multiplayer-evidence.tsv"
    evidence = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            runtime_path = row.pop("runtime_path")
            if runtime_path in evidence:
                raise ValueError(f"Duplicate multiplayer evidence for {runtime_path}")
            evidence[runtime_path] = row
    return evidence


def write_sync_table(table):
    fields = ("command", "receiver", "lua_parameters", "target_or_limit", "name_has_net")
    rows = []
    for row in table:
        if row["mp_status"] != "sync_message_path":
            continue
        receiver, _, name = row["runtime_path"].rpartition(".")
        receiver = receiver.removeprefix("registry.").removeprefix("_G.")
        rows.append({
            "command": name,
            "receiver": receiver.removesuffix("*MT").removesuffix(".<metatable>"),
            "lua_parameters": row["lua_parameters"],
            "target_or_limit": row["mp_scope"],
            "name_has_net": row["mp_name_has_net"],
        })
    rows.sort(key=lambda row: (row["name_has_net"], row["receiver"].casefold(), row["command"].casefold()))
    path = output_path("lua/lua-bindings-multiplayer-synced.tsv")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def write_runtime_table(live, compared, prototypes, old_classes, old_names, native):
    by_path = defaultdict(list)
    for entry in compared:
        for path in entry["live_same_metatable_and_name"]:
            by_path[path].append(entry)

    path_counts = defaultdict(int)
    for item in live:
        if item["kind"] == "function" and not item["path"].startswith("registry."):
            path_counts[item["path"].split(".")[-1]] += 1
    names = {path.split(".")[-1] for path in (item["path"] for item in live)
             if not path.startswith("registry.") and path.split(".")[-1] not in old_names
             and re.fullmatch(r"[A-Za-z]\w*", path.split(".")[-1])
             and path_counts[path.split(".")[-1]] == 1}
    external_metadata, marshalers = inspect_script_bindings(native, names)
    scripted = embedded_script_parameters(native)
    vanilla_examples = vanilla_call_examples()
    multiplayer = multiplayer_evidence()
    table = []
    for item in live:
        if item["kind"] != "function":
            continue
        path, kind = item["path"], item["detail"]
        name = path.split(".")[-1]
        scope = live_scope(path)
        old_scoped = old_scope_names(scope, old_classes, old_names) if scope else set()
        base_name = MEMBER.sub("", name, count=1)
        if name in old_scoped:
            old_status = "in-old-catalogue"
        elif base_name != name and base_name in old_scoped:
            old_status = "possible-accessor-of-old-alias"
        elif name in old_names:
            old_status = "name-in-old-catalogue-scope-unconfirmed"
        else:
            old_status = "absent"

        checks = [row["lua_wrapper_parameter_evidence"] for row in by_path[path]
                  if row["lua_wrapper_parameter_evidence"]]
        metadata = prototypes.get((metadata_scope(scope), name), [])
        lua_parameters = describe_lua_checks(checks)
        parameter_rvas = {row["lua_wrapper_rva"] for row in by_path[path]}
        source_positions = []
        native_candidates = []
        if checks:
            evidence = "lua-wrapper-and-native-metadata" if metadata else "lua-wrapper"
        else:
            evidence = "native-metadata-only" if metadata else "unknown"
        if scope is None and name in names:
            native_candidates = list(external_metadata.get(name, {}).values())
            scripts = list(marshalers.get(name, {}).values())
            if native_candidates:
                # The generated Python interface can expose a different shape.
                # Keep same-name counterpart evidence apart from the Lua column.
                evidence = "parallel-engine-binding"
            if len(scripts) == 1:
                script = scripts[0]
                lua_parameters = "(" + ", ".join(script["parameters"]) + ")"
                parameter_rvas.add(script["handler_reference_rva"])
                evidence = "lua-stack-conversion"
            if path in scripted:
                lua_parameters, source_rva = scripted[path]
                parameter_rvas.add(source_rva)
                evidence = "embedded-lua-source"
            example_path = path.removeprefix("_G.").replace(".<metatable>", "")
            if not lua_parameters and example_path in vanilla_examples:
                signatures, source_positions = vanilla_examples[example_path]
                lua_parameters = " | ".join(signatures)
                evidence = "vanilla-lua-call"

        parts = path.split(".")
        if name.startswith("__") or "__type" in parts or name in {"class_cast", "class_check"}:
            area = "binding-infrastructure"
        elif path.startswith("_G.") and (len(parts) == 2 or parts[1] in {
            "coroutine", "debug", "io", "math", "os", "package", "string", "table", "utf8",
        }):
            area = "lua-global-or-library"
        else:
            area = "game"

        mp = multiplayer.get(path, {
            "mp_status": "unknown" if area == "game" else "not_game_command",
            "mp_evidence": "",
            "mp_scope": "",
        })
        table.append({
            "runtime_path": path,
            "runtime_kind": kind,
            "area": area,
            "old_catalogue": old_status,
            "lua_parameters": lua_parameters,
            "native_signatures": " | ".join(sorted({
                row["cpp_pointer_type"] or row["prototype"] for row in [*metadata, *native_candidates]
            })),
            "parameter_evidence": evidence,
            "lua_wrapper_rvas": " | ".join(sorted(parameter_rvas)),
            "native_signature_rvas": " | ".join(sorted({
                row["prototype_reference_rva"] for row in [*metadata, *native_candidates]
            })),
            "vanilla_lua_sources": " | ".join(source_positions),
            "mp_status": mp["mp_status"],
            "mp_name_has_net": int("Net" in name),
            "mp_evidence": mp["mp_evidence"],
            "mp_scope": mp["mp_scope"],
        })

    def sort_key(row):
        return (row["old_catalogue"] == "in-old-catalogue",
                row["area"] != "game", row["old_catalogue"] != "absent",
                row["parameter_evidence"] == "unknown", row["runtime_path"].casefold())

    destination = output_path("lua/lua-bindings-live-parameters.tsv")
    if table:
        with destination.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=table[0], delimiter="\t", lineterminator="\r\n")
            writer.writeheader()
            writer.writerows(sorted(table, key=sort_key))
        write_sync_table(table)

    new_game_functions = [row for row in table if row["area"] == "game" and row["old_catalogue"] == "absent"]
    return {
        "runtime_table_rows": len(table),
        "runtime_game_paths_absent_from_old_catalogue": len(new_game_functions),
        "runtime_game_paths_with_lua_parameter_evidence": sum(bool(r["lua_parameters"]) for r in new_game_functions),
        "runtime_game_paths_with_only_native_parameter_evidence": sum(
            r["parameter_evidence"] in {"native-metadata-only", "parallel-engine-binding"} for r in new_game_functions
        ),
        "runtime_game_paths_without_parameter_evidence": sum(
            r["parameter_evidence"] == "unknown" for r in new_game_functions
        ),
        "runtime_game_paths_with_sync_message": sum(r["mp_status"] == "sync_message_path" for r in table),
        "runtime_game_paths_with_sync_message_without_net_in_name": sum(
            r["mp_status"] == "sync_message_path" and not r["mp_name_has_net"] for r in table
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", help="Optional TSV path relative to the configured output directory.")
    args = parser.parse_args()
    exe = configured_path("gamePath") / "Bin" / "Win64" / "Anno1800.exe"
    with exe.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != EXPECTED_HASH:
            parser.exit(1, "The executable hash does not match the reviewed binding code.\n")
    static = json.loads(output_path("lua/lua-bindings-static.json").read_bytes())
    if static["sha256"] != EXPECTED_HASH:
        parser.exit(1, "Regenerate the static binding catalogue for this build.\n")
    old_classes, old_names = load_old_catalogue()
    live = runtime_rows(args.runtime)
    with pefile.PE(str(exe), fast_load=True) as pe:
        native = NativeEvidence(pe)
        prototypes = native.textsource_prototypes()
        compared = list(compare(static["entries"], prototypes, old_classes, old_names, live, native))
        runtime_summary = write_runtime_table(live, compared, prototypes, old_classes, old_names, native) if live else {}
    missing = [row for row in compared if row["name"] not in old_names]
    missing.sort(key=lambda row: (
        row["old_catalogue"] != "exact name absent",
        not bool(row["live_same_metatable_and_name"]),
        not bool(row["python_textsource_metadata"] or row["lua_wrapper_parameter_evidence"]),
        row["name"].casefold(), row["lua_wrapper_rva"],
    ))
    unmatched = list(live_only(static["entries"], live, old_names))
    without_alias = [row for row in missing if row["old_catalogue"] == "exact name absent"]
    summary = {
        "sha256": EXPECTED_HASH,
        "runtime_input": args.runtime,
        "runtime_c_function_paths": sum(row["kind"] == "function" and row["detail"] == "C" for row in live),
        "callable_registration_sites": len(compared),
        "missing_exact_name_sites": len(missing),
        "missing_with_possible_old_accessor_alias": len(missing) - len(without_alias),
        "missing_without_old_accessor_alias_sites": len(without_alias),
        "missing_without_old_accessor_alias_distinct_names": len({row["name"] for row in without_alias}),
        "missing_without_old_accessor_alias_with_lua_parameter_evidence": sum(
            bool(row["lua_wrapper_parameter_evidence"]) for row in without_alias
        ),
        "missing_with_python_textsource_metadata": sum(bool(r["python_textsource_metadata"]) for r in missing),
        "missing_with_lua_wrapper_parameter_evidence": sum(bool(r["lua_wrapper_parameter_evidence"]) for r in missing),
        "missing_with_live_same_metatable_and_name": sum(bool(r["live_same_metatable_and_name"]) for r in missing),
        "runtime_without_scoped_static_match_or_old_name": len(unmatched),
    }
    summary.update(runtime_summary)
    path = output_path("lua/lua-bindings-missing-from-old.json")
    document = {**summary, "entries": missing, "runtime_without_scoped_static_match": unmatched}
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\r\n")
    print(json.dumps(summary, indent=2))
    print(path)


if __name__ == "__main__":
    main()
