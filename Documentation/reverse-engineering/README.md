# Reverse engineering Anno 1800

Use this chapter to investigate a gameplay, UI or rendering defect that needs a native patch or hook because the available XML, Lua or resource interfaces cannot reach the relevant behavior. The [tool inventory](tools.md) covers local tooling. [Public projects](public-projects.md) point to reviewed Anno 1800 examples, including a historical runtime patch and a loader hook.

The [native call logging example](native-call-logging.md) shows the debugger setup on the inspected executable. The [attack-notification audit](attack-notification-audit.md) follows the same call into the native dispatcher and cooldown manager.

The [Lua binding catalogue](lua-binding-catalogue.md) extracts known registration patterns from the executable and provides a companion Lua inventory script. The [ConditionEvaluateTextSource audit](condition-evaluate-textsource.md) follows a Vanilla condition into the native parser and comparison branches.

[The integrated modloader startup audit](modloader-startup.md) traces the account feature switches, mod.io initialization and the shared load pass on PC build 18.4.

## Trace the defect to its owner

1. Reproduce the defect in a clean single-player session or a disposable copy of a save. Record the game build, storefront, DLC, mods, steps, expected behavior and actual result. Keep a control case that takes the normal path.
2. Complete the [feature-specific Vanilla audit](../foundations/vanilla-research.md) on the same game build. Trace the relevant XML definitions, inherited defaults, Lua or textsource calls and resource consumers. Record the exact operation the exposed interfaces cannot express. A save field describes serialized state. An infotip binding identifies a UI consumer. Follow either lead to the code that owns the state or decision.
3. Identify the module and its SHA-256 before importing a local copy into Ghidra or Cutter. Start with names or strings from the audit and follow cross-references into callers and callees. Compare the decompiler view with the disassembly and inspect multiple call sites. Record candidate names as analyst labels, and record locations as module-relative addresses (RVAs) with their build identity. Keep the executable and analysis database in local research storage.
4. Observe the candidate under the failing case and the control case before changing behavior. Check which call or branch differs, which thread owns the state, and what the caller does with the result. For a lookup or UI refresh, trace both the input and the eventual consumer to separate a display defect from a gameplay-state defect. For rendering, a frame capture can identify the draw and resources involved. Native analysis can then trace the CPU-side setup if needed.

A function name, decompiler type, signature hit or published offset is a research lead. Promote it to a build-specific finding when the disassembly, callers and observations establish what the target does.

## Choose a native intervention

| Intervention | Use when | Evidence to collect |
| --- | --- | --- |
| Observation-only hook | The suspected function is reachable and the missing evidence is call order, arguments or return values. | Target identity, calling convention, thread, call count and unchanged results with the hook enabled. |
| Function detour | The defect occurs in a specific function and the fix needs input, output or state context. | Argument and return types, object lifetime, side effects, original-call path and conditions under which the correction applies. |
| Instruction patch | The faulty decision is isolated to a narrow instruction sequence and the intended change can be checked against the exact executable. | Original bytes and instruction boundaries, affected branch or call, surrounding control flow, expected effect and restoration behavior. |

Confirm the Windows x64 ABI at the target, including implicit object arguments, return representation and register or stack behavior. For a detour and its original-call trampoline, verify that both use the same signature and calling convention as the target. Account for re-entry and callbacks before enabling the detour. Keep an unmodified path for calls outside the defect case and verify its original side effects and call count. [Windows x64 calling convention](https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention?view=msvc-170) Â· [Microsoft Detours transaction and signature documentation](https://github.com/microsoft/Detours/wiki/Using-Detours/9d7f9116d70729a26b759dc8e188f22a3d05909d)

Resolve a target only inside the expected module. Check the build identity and original bytes before applying a change. If a signature is used, require a unique match and verify the surrounding instructions and expected target independently. A matching byte pattern can survive an update that changes the behavior. Skip the patch and log the cause on an unreviewed build, a mismatch or ambiguous ownership. Validate all targets before changing a multi-part feature, and restore any partial change on failure. Use the hook library's supported transaction and thread handling. Stage the first test with a runtime-only change and a way to disable it on the next launch.

## Verify and record the result

- Run the same case on Vanilla, with observation enabled, with the fix enabled and with the fix disabled or restored. Compare the intended result, the normal path and repeat behavior. Verify unsupported-build rejection and rollback in an isolated test.
- Exercise relevant lifecycle boundaries such as repeated calls, loading the same save again or changing sessions. If the patch changes persistent state, compare separate save copies and reload both. Gameplay-state changes need separate multiplayer and Coop verification before claiming support.
- Record the game build and module hash, target RVA, evidence for the caller and ABI, baseline and fixed observations, original bytes for a direct patch, dependencies, and rollback results. Link public sources at the reviewed revision. Label disassembly evidence, source evidence, game observations and unresolved behavior separately. Use the [finding template](../templates/finding.md) and [maintenance workflow](../maintenance.md).

This chapter documents the workflow and public precedents. A future patch needs its own feature audit and game verification.
