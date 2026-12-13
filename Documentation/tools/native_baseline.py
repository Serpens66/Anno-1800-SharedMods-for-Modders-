"""Build and query a hash-bound, structural Anno native research index.

No executable is changed or launched. PE unwind entries are code ranges, not
proof of source-function identity. Decoding and direct edges are structural
evidence; indirect dispatch and semantic argument contracts require an audit.
"""

import argparse
from collections import Counter
from contextlib import closing, contextmanager
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import sqlite3
import struct
import sys
import tempfile
import uuid

from workspace_paths import DOC, configured_path, output_path


SCHEMA_VERSION = 1
RECORD_FILES = ("ranges.jsonl", "edges.jsonl", "references.jsonl", "imports.jsonl", "contracts.jsonl")
HEX = re.compile(r"^0x[0-9a-f]+$", re.I)
RIP = re.compile(r"\[rip\s*([+-])\s*(0x[0-9a-f]+|[0-9]+)\]", re.I)


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write_json(path, value):
    with Path(path).open("w", encoding="utf-8", newline="\r\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def number(value):
    return int(value, 0) if isinstance(value, str) else int(value)


def sqlite_integer(value):
    """Keep unsigned/out-of-image evidence in JSON without overflowing SQLite."""
    if value is None or not -(1 << 63) <= value < (1 << 63):
        return None
    return value


def classify_target(row, image_size, executable_sections):
    target = row.get("target_rva")
    if target is None:
        return row
    inside = 0 <= target < image_size
    row["target_status"] = "in-module" if inside else "outside-module"
    row["target_is_executable"] = inside and any(section["rva"] <= target < section["rva"] + section["virtual_size"] for section in executable_sections)
    return row


def read_contracts(path, binary_hash):
    if path is None or not Path(path).is_file():
        return [], None
    payload = json.loads(Path(path).read_text("utf-8-sig"))
    if not isinstance(payload, dict):
        raise ValueError("Contracts must be an object with a binary hash and a functions list.")
    bound_hash = next((payload[key] for key in ("binaryHash", "binary_sha256", "sha256") if key in payload), None)
    if bound_hash != binary_hash:
        raise ValueError("Semantic contracts have a missing or different binary hash.")
    rows = payload.get("functions", payload.get("contracts", []))
    if not isinstance(rows, list):
        raise ValueError("Semantic functions/contracts must be a list.")
    result = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each semantic contract must be an object.")
        raw_rva = next((row[key] for key in ("rva", "functionRva", "address_rva") if key in row), None)
        if raw_rva is None:
            raise ValueError("Each semantic contract needs an RVA.")
        result.append({**row, "rva": number(raw_rva)})
    return sorted(result, key=lambda row: (row["rva"], str(row.get("name", "")))), sha256(path)


def read_lua_leads(path, binary_hash):
    if path is None or not Path(path).is_file():
        return [], None
    payload = json.loads(Path(path).read_text("utf-8-sig"))
    if payload.get("sha256") != binary_hash:
        raise ValueError("Lua registration catalogue has a different binary hash.")
    rows = []
    for row in payload.get("entries", []):
        if not row.get("wrapper_rva"):
            continue
        if row.get("kind") not in ("direct-c-function", "c-closure-field", "field-followed-by-c-closure"):
            continue
        rows.append({"rva": number(row["wrapper_rva"]), "name": row["name"],
                     "kind": "lua-registration-lead", "confidence": "candidate",
                     "registrationKind": row["kind"], "metatableCandidates": row.get("metatable_candidates", []),
                     "registrationRva": row.get("registration_function_rva"),
                     "nameReferenceRva": row.get("name_reference_rva"),
                     "limitations": "Static registration lead, not an audited signature or public path. Adjacent closure registrations are weaker leads."})
    return sorted(rows, key=lambda row: (row["rva"], row["name"], str(row["nameReferenceRva"]))), sha256(path)


@contextmanager
def exclusive_lock(path):
    """Never let concurrent writers replace a research generation or its pointer."""
    try:
        stream = Path(path).open("x", encoding="utf-8")
    except FileExistsError:
        raise ValueError("A native baseline writer lock exists: " + str(path)) from None
    try:
        with stream:
            stream.write("Native baseline writer active; remove only after confirming no writer is running.\n")
            stream.flush()
            yield
    finally:
        Path(path).unlink(missing_ok=True)


def decode_range(code, begin, end, disassembler, string_reader=None):
    """Stop at undecodable bytes; never resynchronize inside an unknown span."""
    edges, references = [], []
    cursor, count = begin, 0
    for address, size, mnemonic, operands in disassembler.disasm_lite(code, begin):
        if address != cursor or address + size > end:
            break
        cursor = address + size
        count += 1
        rip = RIP.search(operands)
        rip_target = None
        if rip:
            delta = int(rip[2], 0) * (1 if rip[1] == "+" else -1)
            rip_target = address + size + delta
            reference = {"owner_rva": begin, "site_rva": address, "target_rva": rip_target,
                         "instruction": mnemonic + " " + operands}
            if string_reader:
                candidate = string_reader(rip_target)
                if candidate:
                    reference.update(candidate)
            references.append(reference)
        if mnemonic not in ("call", "jmp"):
            continue
        target = int(operands, 16) if HEX.fullmatch(operands) else None
        if mnemonic == "jmp" and target is not None and begin <= target < end:
            continue
        kind = ("direct-call" if mnemonic == "call" else "external-jump-candidate") if target is not None else ("indirect-call" if mnemonic == "call" else "indirect-jump")
        edges.append({"owner_rva": begin, "site_rva": address, "kind": kind,
                      "target_rva": target, "pointer_rva": rip_target,
                      "instruction": mnemonic + " " + operands})
    return {"decoded_bytes": cursor - begin, "instruction_count": count,
            "undecoded_tail_bytes": end - cursor}, edges, references


def candidate_string(pe, rva):
    try:
        raw = pe.get_data(rva, 402)
    except Exception:
        return None
    if len(raw) < 5:
        return None
    end = raw.find(b"\0")
    if 4 <= end <= 200 and all(32 <= byte < 127 or byte in (9, 10, 13) for byte in raw[:end]):
        return {"string": raw[:end].decode("ascii"), "string_encoding": "ascii", "string_status": "candidate-direct-reference"}
    if raw[1] == 0:
        chars = []
        for offset in range(0, min(len(raw) - 1, 400), 2):
            value = int.from_bytes(raw[offset:offset + 2], "little")
            if value == 0:
                if len(chars) >= 4:
                    return {"string": "".join(chars), "string_encoding": "utf-16le", "string_status": "candidate-direct-reference"}
                break
            if value < 32 or value >= 127:
                break
            chars.append(chr(value))
    return None


def jsonl_rows(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def validate_manifest(directory):
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text("utf-8"))
    if manifest.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported baseline schema.")
    hashes = manifest.get("record_files", {})
    if set(hashes) != set(RECORD_FILES):
        raise ValueError("Manifest does not bind the required record files.")
    for name in RECORD_FILES:
        if sha256(directory / name) != hashes[name]["sha256"]:
            raise ValueError("Record checksum mismatch: " + name)
    return manifest


def _create_database(directory):
    """Only a disposable index; JSONL and its checked manifest are the source."""
    directory = Path(directory)
    validate_manifest(directory)
    temporary = directory / ("index.sqlite." + uuid.uuid4().hex + ".new")
    connection = sqlite3.connect(temporary)
    try:
        connection.executescript("""
            CREATE TABLE ranges (rva INTEGER, end_rva INTEGER, payload TEXT);
            CREATE INDEX ranges_address ON ranges(rva, end_rva);
            CREATE TABLE edges (owner_rva INTEGER, site_rva INTEGER, target_rva INTEGER, payload TEXT);
            CREATE INDEX edge_owner ON edges(owner_rva);
            CREATE INDEX edge_target ON edges(target_rva);
            CREATE TABLE refs (owner_rva INTEGER, target_rva INTEGER, text TEXT, payload TEXT);
            CREATE INDEX ref_owner ON refs(owner_rva);
            CREATE TABLE imports (rva INTEGER UNIQUE, name TEXT, payload TEXT);
            CREATE TABLE contracts (rva INTEGER, name TEXT, payload TEXT);
            CREATE INDEX contract_address ON contracts(rva);
            CREATE TABLE metadata (name TEXT PRIMARY KEY, value TEXT);
        """)
        mappings = {
            "ranges.jsonl": ("INSERT INTO ranges VALUES (?,?,?)", lambda row: (row["rva"], row["end_rva"], canonical(row))),
            "edges.jsonl": ("INSERT INTO edges VALUES (?,?,?,?)", lambda row: (row["owner_rva"], row["site_rva"], sqlite_integer(row["target_rva"]), canonical(row))),
            "references.jsonl": ("INSERT INTO refs VALUES (?,?,?,?)", lambda row: (row["owner_rva"], sqlite_integer(row["target_rva"]), row.get("string", ""), canonical(row))),
            "imports.jsonl": ("INSERT INTO imports VALUES (?,?,?)", lambda row: (row["rva"], row["name"], canonical(row))),
            "contracts.jsonl": ("INSERT INTO contracts VALUES (?,?,?)", lambda row: (row["rva"], row.get("name", ""), canonical(row))),
        }
        for name, (statement, converter) in mappings.items():
            connection.executemany(statement, (converter(row) for row in jsonl_rows(directory / name)))
        connection.execute("INSERT INTO metadata VALUES (?,?)", ("manifest_sha256", sha256(directory / "manifest.json")))
        connection.commit()
        if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("New native index failed SQLite integrity_check.")
    finally:
        connection.close()
    temporary.replace(directory / "index.sqlite")


def create_database(directory):
    with exclusive_lock(Path(directory) / "index.writer.lock"):
        _create_database(directory)


def build(executable, contracts_path=None, lua_catalogue_path=None):
    base = output_path("native")
    base.mkdir(parents=True, exist_ok=True)
    with exclusive_lock(base / "build.writer.lock"):
        return _build(executable, contracts_path, lua_catalogue_path)


def _build(executable, contracts_path=None, lua_catalogue_path=None):
    import pefile
    import capstone

    executable = Path(executable)
    binary_hash = sha256(executable)
    semantic, semantic_hash = read_contracts(contracts_path, binary_hash)
    lua_leads, lua_hash = read_lua_leads(lua_catalogue_path, binary_hash)
    base = output_path("native")
    generations = base / binary_hash / "generations"
    generations.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".building-", dir=generations))
    counts = Counter()
    streams = {}
    try:
        streams = {name: (staging / name).open("w", encoding="utf-8", newline="\r\n") for name in RECORD_FILES}

        def emit(name, row):
            streams[name].write(canonical(row) + "\n")
            counts[name] += 1

        pe = pefile.PE(str(executable), fast_load=True)
        try:
            if pe.FILE_HEADER.Machine != 0x8664 or pe.OPTIONAL_HEADER.Magic != 0x20B:
                raise ValueError("This indexer currently supports native AMD64 PE32+ only.")
            image_base = pe.OPTIONAL_HEADER.ImageBase
            sections = [{"name": section.Name.rstrip(b"\0").decode("ascii", errors="replace"),
                         "rva": section.VirtualAddress, "virtual_size": section.Misc_VirtualSize,
                         "raw_size": section.SizeOfRawData, "characteristics": section.Characteristics}
                        for section in pe.sections]
            executable_sections = [section for section in sections if section["characteristics"] & 0x20000000]
            directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
            if directory.Size % 12:
                raise ValueError("The exception directory has an invalid record length.")
            ranges = sorted(set(struct.iter_unpack("<III", pe.get_data(directory.VirtualAddress, directory.Size))))
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
            for entry in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []):
                for symbol in entry.imports:
                    emit("imports.jsonl", {"rva": symbol.address - image_base,
                                          "library": entry.dll.decode("ascii", errors="replace"),
                                          "name": symbol.name.decode("ascii", errors="replace") if symbol.name else "ordinal:" + str(symbol.ordinal)})
            disassembler = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
            disassembler.skipdata = False
            structural = Counter()
            for index, (begin, end, unwind) in enumerate(ranges):
                if not begin < end or not any(section["rva"] <= begin < end <= section["rva"] + section["virtual_size"] for section in executable_sections):
                    structural["excluded_nonexecutecutable_or_invalid_ranges"] += 1
                    continue
                code = pe.get_data(begin, end - begin)
                if len(code) != end - begin:
                    structural["excluded_truncated_ranges"] += 1
                    continue
                decoded, edges, references = decode_range(code, begin, end, disassembler, lambda rva: candidate_string(pe, rva))
                emit("ranges.jsonl", {"rva": begin, "end_rva": end, "unwind_rva": unwind,
                                      "identity": "PE-exception-range-not-proven-source-function",
                                      "size": end - begin, "bytes_sha256": hashlib.sha256(code).hexdigest(), **decoded})
                for row in edges:
                    emit("edges.jsonl", classify_target(row, pe.OPTIONAL_HEADER.SizeOfImage, executable_sections))
                for row in references:
                    emit("references.jsonl", classify_target(row, pe.OPTIONAL_HEADER.SizeOfImage, executable_sections))
                structural["range_bytes"] += end - begin
                structural["decoded_bytes"] += decoded["decoded_bytes"]
                structural["undecoded_tail_bytes"] += decoded["undecoded_tail_bytes"]
                structural["instruction_count"] += decoded["instruction_count"]
                if decoded["undecoded_tail_bytes"]:
                    structural["partially_decoded_ranges"] += 1
                if index % 5000 == 0:
                    print(f"Decoded {index}/{len(ranges)} PE exception ranges", flush=True)
            for row in semantic:
                emit("contracts.jsonl", row)
            for row in lua_leads:
                emit("contracts.jsonl", row)
            manifest = {"schema_version": SCHEMA_VERSION, "binary_sha256": binary_hash,
                        "module": executable.name, "binary_size": executable.stat().st_size,
                        "image_base": image_base, "size_of_image": pe.OPTIONAL_HEADER.SizeOfImage,
                        "machine": pe.FILE_HEADER.Machine, "pe_timestamp": pe.FILE_HEADER.TimeDateStamp,
                        "sections": sections, "exception_directory_entries": len(ranges),
                        "structural_coverage": dict(structural),
                        "semantic_contracts_sha256": semantic_hash,
                        "semantic_contract_count": len(semantic),
                        "lua_catalogue_sha256": lua_hash, "lua_registration_lead_count": len(lua_leads),
                        "tool": {"name": "native_baseline.py", "sha256": sha256(__file__),
                                 "python": sys.version.split()[0], "pefile": importlib.metadata.version("pefile"),
                                 "capstone": importlib.metadata.version("capstone")},
                        "limitations": ["Exception records can be fragments and omit leaf functions.",
                                        "Disassembly stops at the first undecodable byte in each range.",
                                        "Direct-call and external-jump edges do not establish executed paths or tail-call semantics.",
                                        "Indirect, virtual, callback and dynamically generated targets remain unresolved.",
                                        "RIP references and printable strings are structural search leads.",
                                        "Semantic contracts retain their own evidence and confidence; the index does not prove them."]}
            if semantic_hash:
                semantic_payload = json.loads(Path(contracts_path).read_text("utf-8-sig"))
                manifest["semantic_catalogue_metadata"] = {key: value for key, value in semantic_payload.items() if key not in ("functions", "contracts")}
        finally:
            pe.close()
        for stream in streams.values():
            stream.close()
        streams = {}
        manifest["record_files"] = {name: {"sha256": sha256(staging / name), "records": counts[name]} for name in RECORD_FILES}
        generation = hashlib.sha256(canonical(manifest).encode("utf-8")).hexdigest()[:20]
        manifest["generation"] = generation
        write_json(staging / "manifest.json", manifest)
        create_database(staging)
        target = generations / generation
        if target.exists():
            existing = validate_manifest(target)
            if existing != manifest:
                raise ValueError("Generation identifier collision; existing generation retained.")
            shutil.rmtree(staging)
        else:
            staging.rename(target)
        pointer = {"schema_version": SCHEMA_VERSION, "binary_sha256": binary_hash,
                   "generation": generation, "directory": target.relative_to(base).as_posix(),
                   "manifest_sha256": sha256(target / "manifest.json")}
        temporary_pointer = base / "CURRENT.json.new"
        write_json(temporary_pointer, pointer)
        temporary_pointer.replace(base / "CURRENT.json")
        return target, manifest
    except BaseException:
        for stream in streams.values():
            stream.close()
        # A failed run leaves the previous CURRENT and every completed generation intact.
        if staging.is_dir():
            shutil.rmtree(staging)
        raise


def resolve_baseline(path=None):
    path = Path(path) if path else output_path("native/CURRENT.json")
    if path.is_dir():
        return path.resolve()
    pointer = json.loads(path.read_text("utf-8"))
    relative = Path(pointer["directory"])
    directory = (path.parent / relative).resolve()
    if relative.is_absolute() or not directory.is_relative_to(path.parent.resolve()):
        raise ValueError("Baseline pointer escapes its research root.")
    if sha256(directory / "manifest.json") != pointer["manifest_sha256"]:
        raise ValueError("Baseline pointer manifest checksum mismatch.")
    manifest = json.loads((directory / "manifest.json").read_text("utf-8"))
    if manifest["binary_sha256"] != pointer["binary_sha256"] or manifest["generation"] != pointer["generation"]:
        raise ValueError("Baseline pointer identity mismatch.")
    return directory


def open_database(directory):
    database = Path(directory) / "index.sqlite"
    if not database.is_file():
        raise ValueError("Disposable SQLite index missing. Run restore for this baseline.")
    connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        row = connection.execute("SELECT value FROM metadata WHERE name='manifest_sha256'").fetchone()
        if not row or row[0] != sha256(Path(directory) / "manifest.json"):
            raise ValueError("Disposable index belongs to a different manifest. Restore this generation.")
    except BaseException:
        connection.close()
        raise
    return connection


def function_ranges(connection, token, image_base):
    try:
        address = number(token)
    except (ValueError, TypeError):
        records = connection.execute("SELECT r.rva,r.end_rva,r.payload FROM ranges r JOIN contracts c ON c.rva>=r.rva AND c.rva<r.end_rva WHERE c.name=? ORDER BY r.rva", (token,)).fetchall()
        return list(dict.fromkeys(records))
    if address >= image_base:
        address -= image_base
    return connection.execute("SELECT rva,end_rva,payload FROM ranges WHERE rva<=? AND end_rva>? ORDER BY rva DESC", (address, address)).fetchall()


def dossier(connection, row, edge_limit=200):
    begin, end, payload = row
    result = {"range": json.loads(payload),
            "contracts": [json.loads(value[0]) for value in connection.execute("SELECT payload FROM contracts WHERE rva>=? AND rva<? ORDER BY rva", (begin, end))],
            "outgoing_edges": [json.loads(value[0]) for value in connection.execute("SELECT payload FROM edges WHERE owner_rva=? ORDER BY site_rva LIMIT ?", (begin, edge_limit))],
            "incoming_edges": [json.loads(value[0]) for value in connection.execute("SELECT payload FROM edges WHERE target_rva>=? AND target_rva<? ORDER BY site_rva LIMIT ?", (begin, end, edge_limit))],
            "references": [json.loads(value[0]) for value in connection.execute("SELECT payload FROM refs WHERE owner_rva=? ORDER BY target_rva LIMIT ?", (begin, edge_limit))],
            "per_list_limit": edge_limit}
    for name, statement, params in (
        ("outgoing_edges", "SELECT COUNT(*) FROM edges WHERE owner_rva=?", (begin,)),
        ("incoming_edges", "SELECT COUNT(*) FROM edges WHERE target_rva>=? AND target_rva<?", (begin, end)),
        ("references", "SELECT COUNT(*) FROM refs WHERE owner_rva=?", (begin,)),
    ):
        total = connection.execute(statement, params).fetchone()[0]
        result[name + "_total"] = total
        result[name + "_truncated"] = total > len(result[name])
    return result


def query(directory, command, token=None, limit=50):
    manifest = json.loads((Path(directory) / "manifest.json").read_text("utf-8"))
    if command == "stats":
        return manifest
    with closing(open_database(directory)) as connection:
        if command == "search":
            # LIKE metacharacters are escaped; the user asks for literal text.
            escaped = token.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            pattern = "%" + escaped + "%"
            result, totals = {}, {}
            for table, column in (("contracts", "payload"), ("refs", "text"), ("imports", "name")):
                result[table] = [json.loads(row[0]) for row in connection.execute(f"SELECT payload FROM {table} WHERE {column} LIKE ? ESCAPE '\\' LIMIT ?", (pattern, limit))]
                total = connection.execute(f"SELECT COUNT(*) FROM {table} WHERE {column} LIKE ? ESCAPE '\\'", (pattern,)).fetchone()[0]
                totals[table] = {"total": total, "truncated": total > len(result[table])}
            return {"binary_sha256": manifest["binary_sha256"], "matches": result, "counts": totals, "per_category_limit": limit}
        rows = function_ranges(connection, token, manifest["image_base"])
        if not rows:
            # Leaf functions may have contracts but no unwind range.
            semantic = [json.loads(row[0]) for row in connection.execute("SELECT payload FROM contracts WHERE name=?", (token,))]
            targets = {row["rva"] for row in semantic}
            try:
                address = number(token)
                if address >= manifest["image_base"]:
                    address -= manifest["image_base"]
                targets.add(address)
                semantic.extend(json.loads(row[0]) for row in connection.execute("SELECT payload FROM contracts WHERE rva=?", (address,)))
            except (TypeError, ValueError):
                pass
            incoming, total = [], 0
            for target in sorted(targets):
                if sqlite_integer(target) is None:
                    continue
                total += connection.execute("SELECT COUNT(*) FROM edges WHERE target_rva=?", (target,)).fetchone()[0]
                incoming.extend(json.loads(row[0]) for row in connection.execute(
                    "SELECT payload FROM edges WHERE target_rva=? ORDER BY site_rva LIMIT ?", (target, limit)))
            result = {"binary_sha256": manifest["binary_sha256"], "ranges": [], "unmapped_contracts": semantic,
                      "indexed_body": False, "incoming_edges": incoming, "incoming_edges_total": total,
                      "incoming_edges_truncated": total > len(incoming),
                      "status": "No indexed exception range; exact-target incoming edges remain available. Outgoing body coverage is unavailable."}
            if command in ("callers", "callees"):
                result.update({"edges": incoming if command == "callers" else [],
                               "total": total if command == "callers" else None,
                               "truncated": total > len(incoming) if command == "callers" else False,
                               "coverage": "Exact-address incoming transfers only; no decoded body for outgoing edges."})
            return result
        if command == "function":
            return {"binary_sha256": manifest["binary_sha256"], "ranges": [dossier(connection, row, limit) for row in rows]}
        values, total_count = [], 0
        for begin, end, _ in rows:
            if command == "callers":
                selected = connection.execute("SELECT payload FROM edges WHERE target_rva>=? AND target_rva<? ORDER BY site_rva LIMIT ?", (begin, end, limit))
                total_count += connection.execute("SELECT COUNT(*) FROM edges WHERE target_rva>=? AND target_rva<?", (begin, end)).fetchone()[0]
            else:
                selected = connection.execute("SELECT payload FROM edges WHERE owner_rva=? ORDER BY site_rva LIMIT ?", (begin, limit))
                total_count += connection.execute("SELECT COUNT(*) FROM edges WHERE owner_rva=?", (begin,)).fetchone()[0]
            values.extend(json.loads(row[0]) for row in selected)
        return {"binary_sha256": manifest["binary_sha256"], "edges": values, "per_range_limit": limit,
                "total": total_count, "truncated": total_count > len(values),
                "coverage": "Structural indexed edges only. Indirect targets are unresolved; external jumps are candidates."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build", help="Read the installed executable and write a new ignored generation.")
    build_parser.add_argument("--exe", type=Path)
    build_parser.add_argument("--contracts", type=Path)
    build_parser.add_argument("--lua-catalogue", type=Path, help="Optional static Lua catalogue; defaults to outputPath/lua/lua-bindings-static.json when present.")
    for command in ("stats", "search", "function", "callers", "callees", "verify", "restore"):
        item = subparsers.add_parser(command)
        item.add_argument("--baseline", type=Path, help="Generation directory or CURRENT.json; defaults to outputPath/native/CURRENT.json.")
        if command in ("search", "function", "callers", "callees"):
            item.add_argument("token")
            item.add_argument("--limit", type=int, default=50)
        if command == "verify":
            item.add_argument("--exe", type=Path, help="Also compare this module hash with the recorded identity.")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            executable = args.exe or configured_path("gamePath") / "Bin/Win64/Anno1800.exe"
            contracts = args.contracts or DOC / "reverse-engineering/baseline/contracts.json"
            lua_catalogue = args.lua_catalogue or output_path("lua/lua-bindings-static.json")
            directory, manifest = build(executable, contracts, lua_catalogue)
            print(json.dumps({"baseline": str(directory), "binary_sha256": manifest["binary_sha256"], "records": manifest["record_files"]}, indent=2))
        else:
            directory = resolve_baseline(args.baseline)
            if args.command == "verify":
                manifest = validate_manifest(directory)
                if args.exe and sha256(args.exe) != manifest["binary_sha256"]:
                    raise ValueError("Current module hash differs from baseline; do not reuse its addresses.")
                with closing(open_database(directory)) as connection:
                    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
                    if integrity != "ok":
                        raise ValueError("SQLite integrity check failed: " + integrity)
                    for name, table in zip(RECORD_FILES, ("ranges", "edges", "refs", "imports", "contracts")):
                        count = connection.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
                        if count != manifest["record_files"][name]["records"]:
                            raise ValueError("SQLite record count differs from source: " + name)
                        digest = hashlib.sha256()
                        for row in connection.execute("SELECT payload FROM " + table + " ORDER BY rowid"):
                            digest.update((row[0] + "\r\n").encode("utf-8"))
                        if digest.hexdigest() != manifest["record_files"][name]["sha256"]:
                            raise ValueError("SQLite content differs from checksum-verified source: " + name)
                print(json.dumps({"status": "verified", "binary_sha256": manifest["binary_sha256"], "module_compared": bool(args.exe)}, indent=2))
            elif args.command == "restore":
                create_database(directory)
                print("Restored disposable index from checksum-verified JSONL; manifest unchanged.")
            else:
                if getattr(args, "limit", 1) < 1:
                    raise ValueError("--limit must be positive.")
                print(json.dumps(query(directory, args.command, getattr(args, "token", None), getattr(args, "limit", 50)), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, OverflowError, sqlite3.Error) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
