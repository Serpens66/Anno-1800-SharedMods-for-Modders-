"""Extract Lua registration evidence from the audited Anno 1800 PC executable."""

import argparse
from bisect import bisect_right
import hashlib
import json
import re
import struct
from pathlib import Path

import pefile

from workspace_paths import configured_path, output_path


EXPECTED_HASH = "b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535"
LUA_SET_FIELD = 0x4087680
LUA_PUSH_CLOSURE = 0x4087290
LUA_GET_FIELD = 0x4087370
LUA_CREATE_METATABLE = 0x4084FD0
IDENTIFIER = re.compile(rb"[A-Za-z_][A-Za-z0-9_]*")

# In these blocks, type tag 0x16 marks the native Lua function being pushed.
# The two forms write the wrapper pointer using different registers.
DIRECT = (
    re.compile(rb"\x48\x8d\x0d(?P<wrapper>.{4})\x4c\x8d\x05(?P<name>.{4})"
               rb"\x48\x89\x08\x48\x8b\xcb\xc7\x40\x08\x16\x00\x00\x00"
               rb".{0,26}?\xe8(?P<store>.{4})", re.S),
    re.compile(rb"\x48\x8d\x15(?P<wrapper>.{4})\x4c\x8d\x05(?P<name>.{4})"
               rb"\x48\x89\x11\xc7\x41\x08\x16\x00\x00\x00\x48\x8b\xcb"
               rb".{0,26}?\xe8(?P<store>.{4})", re.S),
    re.compile(rb"\x48\x8d\x0d(?P<wrapper>.{4})\x4c\x8d\x05(?P<name>.{4})"
               rb"\x48\x89\x08\xc7\x40\x08\x16\x00\x00\x00"
               rb".{0,26}?\xe8(?P<store>.{4})", re.S),
    re.compile(rb"\x48\x8d\x0d(?P<wrapper>.{4})\x48\x89\x08"
               rb"(?:\xc7\x40\x08\x16\x00\x00\x00\x48\x8b\x53\x10)?"
               rb"\x4c\x8d\x05(?P<name>.{4})"
               rb"(?:\xc7\x40\x08\x16\x00\x00\x00|\x48\x8b\x53\x10|\x48\x8b\xcb|"
               rb"\x48\x83\xc2\x10|\x48\x89\x53\x10|\x48\x83\xc2\xe0){0,7}"
               rb"\xe8(?P<store>.{4})", re.S),
    re.compile(rb"\xc7\x40\x08\x16\x00\x00\x00\x48\x8d\x0d(?P<wrapper>.{4})"
               rb"\x48\x89\x08\x4c\x8d\x05(?P<name>.{4})"
               rb".{0,26}?\xe8(?P<store>.{4})", re.S),
)

# In this order the name is assigned before the next value on the Lua stack
# (a wrapper closure) is pushed. This includes property accessor registrations.
CLOSURE = re.compile(
    rb"\x4c\x8d\x05(?P<name>.{4})\x48\x8b\xcb\xe8(?P<store>.{4})"
    rb"\x45\x33\xc0\x48\x8d\x15(?P<wrapper>.{4})\x48\x8b\xcb"
    rb"\xe8(?P<push>.{4})", re.S
)
STORED_CLOSURE = re.compile(
    rb"\x45\x33\xc0\x48\x8d\x15(?P<wrapper>.{4})\x48\x8b\xcb"
    rb"\xe8(?P<push>.{4})\x48\x8b\x53\x10\x4c\x8d\x05(?P<name>.{4})"
    rb"\x48\x83\xea\x20\x48\x8b\xcb\xe8(?P<store>.{4})", re.S
)

FIELD = re.compile(
    rb"\x4c\x8d\x05(?P<name>.{4})\x48\x8b\xcb\xe8(?P<store>.{4})", re.S
)
METATABLE = re.compile(
    rb"\x4c\x8d\x05(?P<name>.{4})\x48\x83\x43\x10\xf0"
    rb"\x48\x83\xc2\x40\x48\x8b\xcb\xe8(?P<load>.{4})", re.S
)
METATABLE_INIT = re.compile(
    rb"\x48\x8d\x15(?P<name>.{4})\x48\x8b\xcb\xe8(?P<load>.{4})", re.S
)


def target(match, group, section_rva):
    displacement, = struct.unpack("<i", match[group])
    return section_rva + match.end(group) + displacement


def extract(pe):
    section = next(section for section in pe.sections if section.Name.rstrip(b"\0") == b".xtls")
    code = section.get_data()
    start = section.VirtualAddress

    # The PE exception table supplies actual function boundaries for this build.
    directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
    ranges = list(struct.iter_unpack("<III", pe.get_data(directory.VirtualAddress, directory.Size)))
    starts = [begin for begin, _, _ in ranges]

    def owner(rva):
        index = bisect_right(starts, rva) - 1
        if index >= 0 and rva < ranges[index][1]:
            return starts[index]
        return None

    scopes = {}
    for pattern, callee in ((METATABLE_INIT, LUA_CREATE_METATABLE), (METATABLE, LUA_GET_FIELD)):
        for match in pattern.finditer(code):
            if target(match, "load", start) == callee:
                scope = pe.get_string_at_rva(target(match, "name", start), 160)
                function = owner(start + match.start())
                if function is not None and re.fullmatch(rb"[A-Za-z_][A-Za-z0-9_]*\*MT", scope or b""):
                    scopes.setdefault(function, set()).add(scope.decode("ascii"))

    entries = {}
    for pattern, kind in [
        *((pattern, "direct-c-function") for pattern in DIRECT),
        (STORED_CLOSURE, "c-closure-field"),
        (CLOSURE, "field-followed-by-c-closure"),
        (FIELD, "field-assignment"),
    ]:
        for match in pattern.finditer(code):
            if target(match, "store", start) != LUA_SET_FIELD:
                continue
            if "push" in match.groupdict() and target(match, "push", start) != LUA_PUSH_CLOSURE:
                continue
            reference = start + match.start("name") - 3
            if reference in entries:
                continue
            name = pe.get_string_at_rva(target(match, "name", start), 160)
            if not IDENTIFIER.fullmatch(name or b""):
                continue
            wrapper = None
            if "wrapper" in match.groupdict():
                wrapper = target(match, "wrapper", start)
                if not start <= wrapper < start + len(code):
                    continue
            function = owner(reference)
            entries[reference] = {
                "name": name.decode("ascii"),
                "kind": kind,
                "name_reference_rva": f"0x{reference:x}",
                "wrapper_rva": f"0x{wrapper:x}" if wrapper is not None else None,
                "registration_function_rva": f"0x{function:x}" if function is not None else None,
                "metatable_candidates": sorted(scopes.get(function, ())),
            }
    return sorted(entries.values(), key=lambda entry: (entry["name"].casefold(), entry["name_reference_rva"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, help="Override the executable resolved from gamePath.")
    args = parser.parse_args()
    executable = args.exe or configured_path("gamePath") / "Bin" / "Win64" / "Anno1800.exe"
    with executable.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != EXPECTED_HASH:
        parser.exit(1, f"Unsupported executable SHA-256: {digest}\n")

    with pefile.PE(str(executable), fast_load=True) as pe:
        entries = extract(pe)
    if not entries:
        parser.exit(1, "The expected registration patterns produced no entries.\n")

    counts = {kind: sum(entry["kind"] == kind for entry in entries) for kind in sorted({e["kind"] for e in entries})}
    result = {
        "executable": executable.name,
        "sha256": digest,
        "coverage": "Recognized static Lua registrations. Field assignments may be non-callable. "
                    "Metatable candidates come from the same registration function. "
                    "Runtime paths, argument types and completeness are unverified.",
        "entry_counts": counts,
        "entries": entries,
    }
    destination = output_path("lua/lua-bindings-static.json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\r\n")
    print(destination)
    for kind, count in counts.items():
        print(f"{kind}: {count}")


if __name__ == "__main__":
    main()
