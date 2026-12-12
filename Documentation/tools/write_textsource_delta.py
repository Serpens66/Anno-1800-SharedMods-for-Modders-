"""Write a compact catalogue of observed TextSource additions."""

import csv
import json
import re
from collections import defaultdict

from compare_lua_bindings import live_scope, load_old_catalogue, old_scope_names
from workspace_paths import output_path


ACCESSOR = re.compile(r"^(?:(?:Get|Set)(?=[A-Z]))+")
RETURNS = {
    "bool": "bool", "int": "int", "void": "void",
    "class rdsdk::CStrictTypedef<__int64,struct rdgs::StatsValueParameter,1,void>": "StatsValueParameter",
}


def canonical(name):
    return ACCESSOR.sub("", name).casefold()


def argument_lists(lua_parameters):
    if not lua_parameters:
        return [None]
    return [
        {f"arg{index}": {"Type": {"integer": "int", "boolean": "bool", "?": None}.get(argument, argument)}
         for index, argument in enumerate(signature[1:-1].split(", ") if signature != "()" else (), 1)}
        for signature in lua_parameters.split(" | ")
    ]


def return_type(signatures):
    kinds = {native_type(signature.split(" (__cdecl*)")[0]) for signature in signatures.split(" | ")}
    return next(iter(kinds)) if len(kinds) == 1 else None


def native_type(raw):
    raw = raw.strip()
    if raw in RETURNS:
        return RETURNS[raw]
    if raw in {"float", "double", "__int64", "unsigned int", "unsigned __int64", "unsigned long"}:
        return raw
    string_type = re.match(r"(?:class )?rdsdk::CStringBase<(wchar_t|char),", raw)
    if string_type:
        return "rdsdk::CRDStringW" if string_type[1] == "wchar_t" else "rdsdk::CRDString"
    if re.fullmatch(r"(?:wchar_t|char) const \*(?: __ptr64)?", raw):
        return "string"
    equivalent = re.fullmatch(r"(?:class |struct |enum )?(?:rdgs::)?(\w+)TextSource(?: \* __ptr64)?", raw)
    return equivalent[1] if equivalent else None


def native_arguments(signatures):
    match = re.fullmatch(r".+ \(__cdecl\*\)\((.*)\)", signatures)
    if not match or " | " in signatures:
        return None
    raw = match[1]
    if raw in {"", "void"}:
        return {}
    types = []
    start = depth = 0
    for index, character in enumerate(raw):
        if character in "<([":
            depth += 1
        elif character in ">)]":
            depth -= 1
        elif character == "," and depth == 0:
            types.append(raw[start:index])
            start = index + 1
    types.append(raw[start:])
    resolved = [native_type(part) for part in types]
    return {f"arg{index}": {"Type": item} for index, item in enumerate(resolved, 1)}


def existing_wrappers(old_classes, old_names):
    bindings = json.loads(output_path("lua/lua-bindings-static.json").read_bytes())
    known = set()
    for row in bindings["entries"]:
        if row["kind"] != "direct-c-function":
            continue
        member = canonical(row["name"])
        wrapper = row["wrapper_rva"]
        for candidate in row["metatable_candidates"]:
            scope = candidate.removesuffix("*MT")
            old = old_scope_names(scope, old_classes, old_names)
            if member in {canonical(name) for name in old}:
                known.add((member, wrapper))
    return known


def main():
    old_classes, old_names = load_old_catalogue()
    known_wrappers = existing_wrappers(old_classes, old_names)
    classes = defaultdict(list)

    with output_path("lua/lua-bindings-live-parameters.tsv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            scope = live_scope(row["runtime_path"])
            if not scope or row["area"] != "game":
                continue
            name = row["runtime_path"].rsplit(".", 1)[-1]
            member = canonical(name)
            former_names = old_scope_names(scope, old_classes, old_names)
            if member in {canonical(old) for old in former_names}:
                continue
            wrappers = {(member, wrapper) for wrapper in row["lua_wrapper_rvas"].split(" | ") if wrapper}
            if wrappers and wrappers <= known_wrappers:
                continue

            old_style_class = "TextSourceRoots" if scope == "CRootTextSource" else scope.removesuffix("TextSource")
            for arguments in argument_lists(row["lua_parameters"]):
                entry = {
                    "Alias": name,
                    "ReturnType": return_type(row["native_signatures"]),
                    "Arguments": arguments,
                }
                if arguments is None:
                    maybe_arguments = native_arguments(row["native_signatures"])
                    if maybe_arguments is not None:
                        entry["Arguments"] = maybe_arguments
                        entry["Comment"] = "Argument types from the native binding. Lua acceptance unverified."
                classes[old_style_class].append(entry)

    if not classes:
        raise SystemExit("No observed TextSource additions passed the filters.")
    for members in classes.values():
        members.sort(key=lambda member: member["Alias"])
    destination = output_path("lua/textsourcelist-neuerungen.json")
    destination.write_text(
        json.dumps(dict(sorted(classes.items())), indent=2) + "\n", encoding="utf-8", newline="\r\n"
    )
    print(f"{sum(map(len, classes.values()))} entries in {len(classes)} classes")
    print(destination)


if __name__ == "__main__":
    main()
