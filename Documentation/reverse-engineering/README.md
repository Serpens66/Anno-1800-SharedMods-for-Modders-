# Reverse engineering Anno 1800

This is the separate workflow for native EXE/DLL analysis, RVAs, calling conventions/ABI, memory layouts, instruction patches, hooks and native host/patch DLLs. Ordinary XML/ModOps, existing Lua/script interfaces and UI/CFG/resource mods use [the mod workflow](../workflow.md) and [modding topic index](../README.md#ordinary-modding-topic-index). A research result may inform a mod without turning it into an EXE patch.

For current local Steam inputs, use the [retained workspace references](local-references.md). The temporary Downloads tree has been deleted; historical audit paths identify earlier inputs and are not setup requirements.

For the existing Python/Lua interface and future extensions, use the [current function comparison](python-function-surface.md), [payload contracts](python-event-payloads.md), [file routing](script-entry-routing.md) and [binding architecture](script-binding-extension.md). These separate present native wiring from proposed host behavior and untested runtime acceptance.

Use this chapter to investigate a gameplay, UI or rendering defect that needs a native patch or hook because the available XML, Lua or resource interfaces cannot reach the relevant behavior. The [tool inventory](tools.md) covers local tooling. [Public projects](public-projects.md) point to reviewed Anno 1800 examples, including a historical runtime patch and a loader hook.

For the reusable cross-system overview, current Python/event routes and evidence-qualified access catalogue, start with [engine foundations and scripting access](baseline/platform-overview.md). It covers object/component lifetime, events/update, serialization, modifiers/effects and command/MP context, with explicit effort/value choices.

The [native call logging example](native-call-logging.md) shows the debugger setup on the inspected executable. The [attack-notification audit](attack-notification-audit.md) follows the same call into the native dispatcher and cooldown manager.

The [Lua binding catalogue](lua-binding-catalogue.md) extracts known registration patterns from the executable and provides a companion Lua inventory script. The [ConditionEvaluateTextSource audit](condition-evaluate-textsource.md) follows a Vanilla condition into the native parser and comparison branches.

The [native Lua multiplayer audit](lua-multiplayer-audit.md) follows Lua wrappers into direct mutations and typed message producers and receivers. It includes examples without a `Net` suffix and records participant and session scope.

The [parent-condition object filter audit](object-use-parent-condition-objects.md) identifies the conditions that provide object references to actions, traces the separate quest fallback and locates a possible hook for additional providers.

[The integrated modloader startup audit](modloader-startup.md) traces the account feature switches, mod.io initialization and the shared load pass on PC build 18.4.

[Season and EcoSystem in Sandbox](season-and-ecosystem-sandbox.md) traces the scenario checks, manager initialization and Lua enable or pause bindings on the inspected PC build.

## Shared native baseline

Read the [native baseline](baseline/README.md) before starting a new game-code investigation. It provides reproducible PE/Capstone indexes and read-only function/caller/callee queries, targeted Rizin/Ghidra exports, and a curated [game-system catalogue](baseline/game-systems.md) linking parameter origins, native fields, branches and downstream state. The [Stronghold methodology transfer](baseline/stronghold-methodology.md) explains the evidence, layout, diagnosis and hook-lifetime rules adapted to Anno. Use the [native contract worksheet](../templates/native-contract.md) to close the selected feature audit. Automatically indexed code ranges and call edges are research leads, not a completed semantic or ABI audit.

## Additional native system audits

The [unlock-state audit](unlock-state.md), [simulation-clock audit](simulation-clock.md), [economy-storage audit](economy-storage.md) and [shared message-pipeline audit](meta-message-pipeline.md) extend the baseline with original scoped instruction/dataflow research. They connect Lua parameters, native payload fields, manager state and downstream consumers while retaining initialization, policy, lifetime and runtime frontiers. Use the [system map](baseline/game-systems.md) to choose the owning audit before using a function address.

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

## Shared native hooks

A shared hook host can own each audited native target and expose named, typed events to multiple bugfix modules. Keep
the host API version separate from the per-build target table. Modules declare a unique ID, a supported host API range
and their required hook capabilities. A verified capability means the host recognized the executable, checked the target
and successfully installed the hook. An unavailable capability disables dependent modules. Each hook contract documents
its call phase, thread, re-entry behavior, data lifetime and permitted changes.

**Comparison source.** The Stronghold Crusader Definitive Edition Script Extender uses BepInEx to start a C# host. In
the local source snapshot inspected on 2026-12-12, its NativeHooks/DetourManager.cs installs and publishes native patch
ranges. Detours/BulkBuildingDetours.cs raises the same OnBuildStructure event before and after the original call. The
pre-event supplies mutable parameters used by the original. The post-event in this example is built from the incoming
values. EventAPI/R3EventHook.cs gives multiple subscribers one observable and documents callback-scoped event data.
LUA/EventSystem/LUAHookManager.cs exposes named hooks and LUAR3Hook.cs catches Lua callback exceptions. The sample
plugin declares a hard BepInEx dependency. These are source findings from that snapshot. SHA-256 for
NativeHooks/DetourManager.cs is
`70803a3593be22aefa588ed966c1ad9e66019a620c8e08aa33e9b0ff59c8a38d`. Anno's audited executable has no CLR header,
and the reviewed integrated loader exposes no native plugin entry point in a mod folder. [Stronghold project](https://gitlab.com/rawra-stronghold-crusader/shcde-script-extender) · [Anno loader evidence](native-call-logging.md)

**Bootstrap candidate for Anno 18.4.** A read-only PE inspection with pefile 2023.2.7 found three ordinary imports
from version.dll in the executable identified in the [startup audit](modloader-startup.md). They are
GetFileVersionInfoSizeA, VerQueryValueA and GetFileVersionInfoA. The inspected executable directory contained no local
version.dll, and the machine's KnownDLLs registry list did not contain that name. Ultimate ASI Loader documents a
Win64 version.dll variant and initialization after DLL loading. The import and directory checks establish a candidate
for an explicitly installed native host. Actual module selection, export forwarding, initialization time and normal
Anno startup still need a game test. The installed python35.dll is separately imported for 141 symbols, some of
which are data symbols. The old Python wrapper is historical evidence. [ASI Loader documentation](https://github.com/ThirteenAG/Ultimate-ASI-Loader#ultimate-asi-loader) · [Windows DLL search order](https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order) · [External loader history](../reference/loader-history-and-tests.md)

**Proposed composition rules.** Begin with observation events and stable subscriber ordering by module ID and handler
ID. Catch callback errors at the handler boundary and log the owner's ID. Call the original exactly once for each
observed invocation. For future mutation hooks, define allowed edits per field. Allow independent edits to compose and
reject competing claims to an exclusive field or operation unless the hook defines a specific combination rule. Commit
only validated edits returned by a successful handler. Reserve return replacement and original-call suppression for
hooks whose contracts explicitly support those operations. Validate each feature's targets before installing its
hooks. Log unavailable targets and conflicts, including overlapping native patch ranges. Use owned copies if event data
crosses thread boundaries. A Lua bridge can follow once a specific game Lua state, its lifetime and its owning thread
are verified.

**First integration test.** Check host initialization with a log-only module and verify the normal loader pass and
game startup on the audited build. Then use the [attack warning dispatch trace](native-call-logging.md#log-the-attack-notification-dispatch)
as a reference for an observation-only hook. Two independent subscribers should see the same dispatch attempts
while one native interception leaves Vanilla behavior intact. Test one subscriber failing, either subscriber disabled,
a build mismatch and restoration by starting without the host. Distinguish dispatch attempts from visible warnings
and queue insertions. Choosing the actual bugfix still needs the in-game failing and control traces described in the
[attack side-notification audit](attack-notification-audit.md). The first live
compatibility test used the mod-loader entry instead of an attack.

### Live prototype test on 18.4

The 2026-12-12 Windows test used the audited executable and Ultimate ASI Loader v10.1.2 x64. The official
NoPDB x64 archive matched SHA-256 `b0ba9ddb919ea41f206c3acfbb016264bfecbb4a1683a8c3529ce02eec330c9f`.
The loader used the version.dll proxy name and reported loading AnnoHookHost.asi. The prototype used
MinHook v1.3.4 at commit `c3fcafdc10146beb5919319d0683e44e3c30d537`. The host verified the executable
and loaded instruction bytes before installing the two detours. The direct game start used a separate inactive
Win32 desktop and an already-running Ubisoft Connect session. The run did not load a save.

The live compatibility check used the integrated mod loader's patch-pass entry at RVA `0xA5160`.
Two independently loaded observer DLLs each logged event 1 for the same final Anno process, PID 61624.
The game's own log still reported `Startup Complete (A)`, and the integrated loader reported `Loading complete`,
as in a control launch. The observed startup flow and completion are unchanged by this test. The attack notification
detour also installed. A live attack, visible warning, queue behavior, reload and multiplayer remain unverified.
The added proxy files, host and temporary observer modules were removed from the game directory after the run.

The project now lives under `NativeModBase` in SharedMods. The current host bundles
callback registrations per module and rejects competing module IDs or duplicate hook subscriptions. In an isolated
Windows test, two DLLs received the same synthetic callback. A third DLL that claimed an existing module ID was
rejected. A fourth attempted a duplicate registration, and the host removed its earlier subscription before
unloading the DLL. This checks module registration and delivery. The earlier in-game result applies to the
prototype build under its then-current name.

## Verify and record the result

- Run the same case on Vanilla, with observation enabled, with the fix enabled and with the fix disabled or restored. Compare the intended result, the normal path and repeat behavior. Verify unsupported-build rejection and rollback in an isolated test.
- Exercise relevant lifecycle boundaries such as repeated calls, loading the same save again or changing sessions. If the patch changes persistent state, compare separate save copies and reload both. Gameplay-state changes need separate multiplayer and Coop verification before claiming support.
- Record the game build and module hash, target RVA, evidence for the caller and ABI, baseline and fixed observations, original bytes for a direct patch, dependencies, and rollback results. Link public sources at the reviewed revision. Label disassembly evidence, source evidence, game observations and unresolved behavior separately. Use the [finding template](../templates/finding.md) and [maintenance workflow](../maintenance.md).

This chapter documents the workflow and public precedents. A future patch needs its own feature audit and game verification.

The [parameter/state-chain continuation](baseline/state-chains.md) connects timer-to-tick integration, storage configuration/capacity, unlock lifecycle/telemetry and trigger registration to their bounded function dossiers. Each chain records resolved parameters and remaining initialization, consumer or persistence frontiers.

## Bounded patch-source review (2026-12-13)

**Source evidence, not gameplay certification.** A read-only review of the local "Bug Fixes Mods - 2026-12-12" archive (release 1.2.0) found the following reusable native-host issues. Its source targets Steam build 21.35902.2.34201; that executable was unavailable. The local Ubisoft executable has the different identity recorded in the baseline. No bundled DLL, test executable or game was executed in this review.

- src/common/detour.h, SHA-256 `de55a606d95a6e6a74a3d03366b0e5b4caaaeebbdf3ece889541ff9e8290644`, lines 187-277: snapshot failure returns an empty thread list; OpenThread/SuspendThread failures skip threads; GetThreadContext failure skips the instruction-pointer check. Apply can still write and report installed. Write/WriteCall ignore VirtualProtect results and have no partial-write rollback. SuspendOthers performs vector::push_back after suspending threads, risking allocation on a lock held by a suspended thread. This is a static risk, not an observed hang. Successful-path harness checks do not establish safe failure handling or all-or-nothing installation.
- src/fixes/DlcSlotFix/DlcSlotFix.cpp, SHA-256 `f7a558c9156bc9737d0d36479e0215a8e07f31054d5e14124af43e96b63c6fd9`, lines 56, 89-106: an atomic started flag is set before resolving pointers and setting ordinary g_ready. A concurrent SessionEnter can skip the required first event, and g_ready is accessed without synchronization. A started flag does not publish writes performed later by the worker. Initialization completion and event delivery require distinct handling.
- src/fixes/StatusChainFix/StatusChainFix.cpp, SHA-256 `0e32b9a81f917788017d8c3ad344f1d0ec156ca3c36ea4e0cc06c1089cf9cb55`, line 50 reads an int64 index at entry+0x20. The package's own chain_sim.cpp documents/consumes int32 there but zeroes all upper bytes. The local signature-resolved original function independently reads a signed dword at VA 0x140ceef3d; the Steam layout remains unverified. Simulation fixtures must preserve verified field widths and exercise nonzero padding instead of hiding width mismatches.

Eight signature arrays from BlueprintAIFix, PirateTowerLoopFix and StatusChainFix uniquely matched executable sections of the different local Ubisoft build. This establishes byte recognition only, not compatible offsets or ABI, and disproves automatic rejection of every other build. A unique signature is not a full executable identity gate. A storefront comparison starts with both executables and follows any relevant external DLL and data dependencies; identical XML/Lua/resources require their own hash comparison.

The build discovers seven fixes, but its harness lists six and never calls DlcSlotFix's SessionEnter export. check_stolen.py is not invoked by build.ps1. The LOS simulation substitutes terrain testing for the native Walking shortcut described by the same archive. Its KNOWN-BUGS-STATUS says the six combat fixes were loaded but not yet observed correcting their bugs in game. Keep installation, model tests, partial original-code execution and observed gameplay correction separate. Complete feature audits of the intended target build and lifecycle/game tests remain pending.

## Supplied Steam-like build comparison (2026-12-13)

[The initial binary comparison](build-comparison.md) preserves the historical modified-loader inventory and old-address probe results. Use the [replacement-file follow-up](build-comparison.md#replacement-file-follow-up-and-a-shared-patch-design-2026-12-13) for the restored loader and signature checks, and the [current local reference registry](local-references.md) for the retained workspace EXE/DLL. Semantic migration and runtime acceptance retain their recorded limits.

## NativeModBase development gates

The [native safety and release checklist](native-safety.md) turns the bounded archive findings above into concrete host/module requirements and verification cases. NativeModBase/AGENTS.md requires it for future work. Existing safeguards and unverified current-host gates are listed separately; this addition does not certify native execution or gameplay.

## Shared Ubisoft and Steam patch architecture (2026-12-13)

[The supplied-file follow-up](build-comparison.md#replacement-file-follow-up-and-a-shared-patch-design-2026-12-13) records restored/signed input identities, bounded current-host target mappings and a concrete pattern false positive. It supports developing one patch DLL with hash-selected target profiles; the current host remains unchanged and Steam live acceptance is pending.
