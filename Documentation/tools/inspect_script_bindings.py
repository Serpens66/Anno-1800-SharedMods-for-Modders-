"""Find current-build evidence for game Lua functions outside TextSource classes."""

import re
import struct
from bisect import bisect_right
from collections import defaultdict


LEA_RIP = re.compile(rb"[\x48\x4c]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d]")
LUA_NUMBER = "0x4086e90"
LUA_TRUTH_VALUE = "0x4086ee0"
LUA_STRING_OR_NUMBER = "0x4086f10"
LUA_CHECK_INTEGER = "0x4085270"
LUA_SET_FIELD = "0x4087680"
LUA_PUSH_CLOSURE = "0x4087290"
PYTHON_GAME_REGISTRAR = 0x15E89C0

# These build-specific handlers use inline Lua slot reads or delegate to
# a type-specific helper. The address identifies the reviewed conversion.
REVIEWED_MARSHALERS = {
    0x55DF10: (),  # no stack reads before calling the captured callback
    0x55E330: ("integer",),  # 0x553980 reads slot 1 and passes the property ID
    0x55E480: ("string-or-number",),  # 0x553360 converts slot 1 to a string
    0x55F020: ("number converted to integer", "number", "number", "boolean"),  # 0x5521D0
    0x5E1310: (),
    0x5E1390: (),
    0x5E14C0: ("string-or-number", "boolean"),  # 0x61C8E0
    0x5E1590: (),
    0x5E1600: ("string-or-number",),
    0x5E1750: ("number converted to integer",),
    0x5E18E0: ("string-or-number",),
    0x5E1CA0: ("string-or-number",),
    0x5E1DE0: ("string-or-number", "boolean"),  # 0x61CA60
    0x5E1FE0: ("number",),
    0x5E2120: (),
    0x5E2190: (),
    0x5E2200: (),
    0x5E2270: ("number converted to integer",),
    0x1674BD0: ("number converted to integer",),
}


def named_references(native, names):
    pe = native.pe
    alternatives = b"|".join(re.escape(name.encode("ascii")) for name in sorted(names))
    if not alternatives:
        return
    literals = re.compile(rb"(?<=\x00)(?:" + alternatives + rb")(?=\x00)")
    strings = {}
    for section in pe.sections[1:3]:
        for match in literals.finditer(section.get_data()):
            strings[section.VirtualAddress + match.start()] = match[0].decode("ascii")
    section = pe.sections[0]
    code = section.get_data()
    for match in LEA_RIP.finditer(code[:-7]):
        relative, = struct.unpack_from("<i", code, match.start() + 3)
        reference = section.VirtualAddress + match.start()
        name = strings.get(reference + 7 + relative)
        if name is None:
            continue
        index = bisect_right(native.starts, reference) - 1
        if index < 0:
            continue
        begin, end, _ = native.ranges[index]
        if reference < end:
            yield name, reference, begin


def rip_target(instruction):
    address, size, op, args = instruction
    match = re.fullmatch(r"\w+, \[rip ([+-]) (0x[0-9a-f]+)\]", args)
    if op != "lea" or not match:
        return None
    displacement = int(match[2], 16)
    return address + size + (displacement if match[1] == "+" else -displacement)


def earlier_closure(instructions, index):
    for i in range(index - 1, max(-1, index - 33), -1):
        _, _, op, args = instructions[i]
        if op == "call" and args == LUA_SET_FIELD:
            break
        if op == "call" and args == LUA_PUSH_CLOSURE:
            return next((target for line in reversed(instructions[max(i - 6, 0):i])
                         if line[3].startswith("rdx, ") and (target := rip_target(line))), None)
    return None


def callable_userdata_thunk(native, registrar):
    # The metatable-name array initialized at 0x3012f0 holds "__call" at
    # offset 0x80. The registration supplies it together with its code pointer.
    for _, _, op, args in registrar:
        if op != "call" or not args.startswith("0x"):
            continue
        setup = native.instructions(int(args, 16))
        for i, row in enumerate(setup):
            if row[2:] != ("call", "0x3012f0"):
                continue
            following = setup[i + 1:i + 8]
            if not any(op == "sub" and args == "rax, -0x80" or
                       op == "add" and args == "rax, 0x80" for _, _, op, args in following):
                continue
            for line in following:
                if line[3].startswith("rax, ") and (target := rip_target(line)):
                    return target
    return None


def userdata_boolean_marshalling(native, address):
    thunk = list(native.disassembler.disasm_lite(native.pe.get_data(address, 12), address))
    if len(thunk) < 2 or thunk[1][2:] != ("jmp", "0x301e80"):
        return None
    handler = rip_target(thunk[0])
    if handler is None:
        return None
    if handler in REVIEWED_MARSHALERS:
        return REVIEWED_MARSHALERS[handler], handler
    instructions = native.instructions(handler, max_size=500)
    if not instructions:
        return None
    ops = [row[2:] for row in instructions]
    # Slot 1 is the callable userdata. In this pattern the first user argument
    # is tested for nil and false at stack offset 0x20, then passed as DL.
    stack_read = [("add", "rdx, 0x20"), ("cmp", "rdx, qword ptr [rbx + 0x10]"),
                  ("cmovb", "rcx, rdx"), ("mov", "edx, dword ptr [rcx + 8]"),
                  ("test", "edx, edx")]
    for i in range(len(ops) - len(stack_read)):
        if ops[i:i + len(stack_read)] != stack_read:
            continue
        tail = ops[i + len(stack_read):i + len(stack_read) + 12]
        if ("cmp", "edx, 1") in tail and ("mov", "dl, 1") in tail and ("xor", "dl, dl") in tail:
            return ("boolean",), handler
    return None


def lua_marshalling(native, address):
    thunk = list(native.disassembler.disasm_lite(native.pe.get_data(address, 12), address))
    if len(thunk) < 2 or thunk[1][2:] != ("jmp", "0x301e80"):
        return None
    handler = rip_target(thunk[0])
    if handler is None:
        return None

    if handler in REVIEWED_MARSHALERS:
        return REVIEWED_MARSHALERS[handler], handler
    kinds = {LUA_NUMBER: "number", LUA_TRUTH_VALUE: "boolean", LUA_STRING_OR_NUMBER: "string-or-number",
             LUA_CHECK_INTEGER: "integer"}
    # In the small straight-line marshalers the first indirect call invokes the
    # underlying native callback. Only recognize Lua stack reads before that call.
    parameters = {}
    current_index = None
    r8_is_zero = False
    for _, _, op, args in native.instructions(handler, max_size=1200):
        if op == "call":
            if not args.startswith("0x"):
                return (tuple(parameters[i] for i in range(1, len(parameters) + 1)), handler) if (
                    parameters and set(parameters) == set(range(1, len(parameters) + 1))
                ) else None
            if args not in kinds or current_index is None or current_index in parameters:
                return None
            parameters[current_index] = kinds[args]
            current_index = None
            r8_is_zero = False
        elif op == "mov" and (match := re.fullmatch(r"edx, (0x[0-9a-f]+|[0-9]+)", args)):
            current_index = int(match[1], 0)
        elif op == "xor" and args == "r8d, r8d":
            r8_is_zero = True
        elif op == "lea" and r8_is_zero and (match := re.fullmatch(r"edx, \[r8 \+ (\d+)\]", args)):
            current_index = int(match[1])
        elif args.startswith(("edx, ", "rdx, ")):
            current_index = None
    return None


def inspect_script_bindings(native, names):
    native_matches = defaultdict(dict)
    lua_matches = defaultdict(dict)
    functions = {}
    for name, reference, owner in named_references(native, names):
        if owner not in functions:
            instructions = native.instructions(owner, max_size=300000)
            functions[owner] = instructions, {row[0]: index for index, row in enumerate(instructions)}
        instructions, positions = functions[owner]
        index = positions.get(reference)
        if index is None:
            continue
        window = instructions[index + 1:index + 8]
        next_call = next(((pos, row[3]) for pos, row in enumerate(window) if row[2] == "call"), None)
        if next_call is None:
            continue
        pos, callee = next_call
        matches = []
        if callee == "0xed3f0" and 0x160D000 <= owner < 0x1620000:
            matches = native.prototypes(owner)
        elif owner == PYTHON_GAME_REGISTRAR and callee.startswith("0x"):
            matches = native.prototypes(int(callee, 16))
        for signature, rva, cpp_type in matches:
            native_matches[name][signature, cpp_type] = {
                "prototype": signature, "cpp_pointer_type": cpp_type,
                "prototype_reference_rva": hex(rva), "registration_reference_rva": hex(reference),
            }

        closure = None
        userdata = False
        if callee == LUA_SET_FIELD:
            closure = earlier_closure(instructions, index + 1 + pos)
        elif instructions[index][3].startswith("rax, ") and callee.startswith("0x"):
            helper = native.instructions(int(callee, 16))
            if any(row[2:] == ("call", LUA_SET_FIELD) for row in helper):
                for i, row in enumerate(helper):
                    if row[2:] == ("call", LUA_PUSH_CLOSURE):
                        closure = earlier_closure([*helper[:i + 1], (0, 0, "nop", "")], i + 1)
                        break
                if closure is None:
                    closure = callable_userdata_thunk(native, helper)
                    userdata = closure is not None
        if closure:
            result = userdata_boolean_marshalling(native, closure) if userdata else lua_marshalling(native, closure)
            if result:
                args, handler = result
                lua_matches[name][args] = {
                    "parameters": args, "handler_reference_rva": hex(handler),
                    "registration_reference_rva": hex(reference),
                }

    return native_matches, lua_matches
