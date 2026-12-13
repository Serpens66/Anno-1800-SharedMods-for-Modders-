# Native safety and release gates

This is the maintained development and review checklist for NativeModBase (the sibling project under SharedMods/NativeModBase), its observers and future native fixes. Read it before planning or changing native code. It supplements the mandatory [feature audit](../foundations/vanilla-research.md), [native baseline](baseline/README.md) and [native intervention workflow](README.md). A checklist does not establish that the current implementation has passed it.

## Evidence and scope

The motivating [bounded patch-source review](README.md#bounded-patch-source-review-2026-12-13) records the source identities, concrete failure paths and limits of a separate patch archive. Findings from that archive are regression scenarios to avoid, not claims that NativeModBase contains the same implementation. The review did not execute its DLLs or establish its Steam gameplay contracts. Do not migrate its RVAs, layouts or cause claims into this host without the target-build audit.

For each change retain a compact review record: feature and intended scope; source/module hashes; target RVAs and loaded bytes; caller, parameter, field and state evidence; tests and actual assertions; remaining frontiers. Link original audits and preserve their certainty. Record model tests, original-code offline execution, source inspection and game observations separately. A successful build, DLL load, hook counter or signature match proves none of the later tiers by itself.

## Identity and native contracts

- Identify the actual loaded module and its source file, executable SHA-256, storefront provenance where known and audited build profile. Check relevant loaded instructions before writing. A file hash alone does not detect another tool's memory patch.
- Reject unknown profiles or conflicting loaded bytes before any hook is enabled. A signature is a discovery aid, not an executable identity or semantic compatibility check. Do not claim that every different build is rejected unless a test exercises the actual identity gate.
- A new profile needs all relevant callers, alternate/error paths, parameters, state writers and downstream readers audited. Record native argument order, return/out storage, hidden arguments, stack alignment, ownership, re-entry and thread context. Leave unresolved contracts unavailable to dependent features.
- Read each field at its verified width, signedness, alignment and offset. Distinguish dword fields plus padding from qwords. Prefer explicit layout declarations with offset/size assertions and bounded access helpers; assertions against an invented struct do not prove Vanilla's layout.
- Check bounds and arithmetic before pointer construction. Do not rely on overflowing arithmetic or out-of-range pointer comparisons as validation. An unknown object/table layout must not trigger guessed reads or writes.
- Audit STL/compiler ABI boundaries explicitly, including iterator/callback representation, allocator ownership and destruction. Matching compiler brands do not prove binary compatibility.
- Storefront comparison begins with both EXEs. Follow relevant external DLL/import contracts and compare required XML/Lua/resource hashes independently. Similar code or a matching version label does not establish identical files, layouts or behavior.

## Hook preparation, activation and failure

- Keep DllMain minimal. Perform filesystem work, observer registration, scans and hook setup through the documented initialization route outside the loader lock. State the activation timing and events that can occur before readiness.
- Use the pinned hook library's relocation/trampoline facilities. Verify displaced instruction boundaries, relative operands, target reachability, register/stack preservation and unwind handling for the actual targets. Adding an assembly entry needs its own ABI and unwind review.
- Do not silently skip failed thread enumeration, open, suspension, context inspection or instruction-pointer adjustment. Review these failure paths in the exact dependency version as well as the host. A library dependency is not proof of safe thread handling.
- Do not allocate, grow containers, format/log or acquire application locks while other threads are suspended: a stopped thread may own a needed allocator, loader or application lock. Prepare bookkeeping first and keep the stopped interval bounded. Track exactly which suspensions must be undone on every exit.
- Check every relevant library/OS result: creation, queueing, application, protection changes, writes, instruction-cache maintenance, restoration and cleanup. Capture the original error before cleanup changes it. Log success only after the promised activation is established.
- For a multi-hook feature, validate and prepare every required hook before activation. Do not describe a queued batch as atomic without reviewing and testing partial failure. Define rollback ownership and verify original bytes, protections and thread resumption after injected failures. Do not remove hooks belonging to another component.
- If rollback cannot be verified, report a distinct failure and do not unload code or free trampolines still reachable by a hook. Require a clean process restart before retrying an unsafe residual state. Do not announce successful recovery from a cleanup attempt alone.
- Detect overlapping patch ownership and other hook providers. Preserve the supported original path and exact intended call count. No hot unload, live disable or retry is supported until in-flight callbacks, reachable code, worker threads and dependent modules have an audited quiescence protocol.

## Initialization, publication and module lifetime

- Distinguish uninitialized, initializing, ready and failed states. An idempotence/start flag is not completion. Publish immutable pointers and readiness only after successful preparation with an explicit synchronization relation.
- Define concurrent initialization, failure, retry and re-entry behavior. A required first session/load event must not disappear because a worker is still initializing. Waiting must respect the loader lock and game-thread dependencies; otherwise arrange delivery on the verified owning thread once ready.
- Registration is transactional: remove every registration from a rejected module before unloading it. Rejected modules must leave no callbacks, timers, workers or other live resources. Do not start background work during provisional registration without a supported cancellation/join protocol.
- Accepted modules and their callback code must outlive all possible deliveries. Callback event data is borrowed only for the documented callback duration; copy permitted values for deferred use and establish their separate lifetime and thread rules.
- Keep the registry immutable during delivery, or provide an explicit concurrency design. Callback C++ exceptions must not escape the ABI boundary. Catching C++ exceptions does not establish recovery from invalid memory, Windows structured exceptions or corrupted game state.
- Preserve the original invocation's required registers, stack, thread-local/error state and return behavior. Define recursion policy and test nested calls; suppressing observer recursion must not suppress the original game call.

## Gameplay, caches and persistence

- Observation remains observation: count dispatch attempts separately from accepted queue entries and visible UI. A reached hook and an acted counter are not proof that the reported bug was fixed.
- Define every cache/cooldown key and lifetime: process, world/save, participant, session, area and object identity as relevant. Reset or re-key on load, world replacement, session/participant changes and ID reuse. Account for object destruction and stale handles.
- Record the time domain and units, including pause, speed changes, clock resets and reloads. Choose real time versus game time deliberately. Test first-use, expiry and capacity eviction.
- Bound the intervention to the audited defect. A global danger-cell veto, a general CanAttack check or an area cooldown may change valid behavior outside the named bug. Document and test those cases; user-visible trade-offs need an explicit feature decision.
- For game-object mutation, audit registration/counters, iteration validity, ownership, save serialization, repeated application and rollback/removal behavior. In-memory code patches can still cause persistent gameplay changes. DLL data absence does not prove save compatibility.
- Multiplayer and Coop require their own state/transport/thread audit and relevant live tests. UI appearance or a Net-style name alone does not prove synchronization safety.

## Required verification matrix

Use the applicable rows for each change. Retain the actual outputs/assertions and dependency/source identities. A missing fixture or unavailable executable leaves a gate pending. Avoid implementation-mirroring tests that merely repeat the hook's assumptions.

| Area | Required cases and assertions |
| --- | --- |
| Build identity | Audited profile accepted; unknown hash rejected before writes; correct file with modified loaded bytes rejected; ambiguous/missing signatures rejected if discovery is used. |
| Hook activation | Every declared capability and required target exercised; failures at each preparation/activation step; partial application and cleanup failure; original bytes/protections restored where recovery is claimed; threads resumed. |
| Coverage | Compare the production module/capability inventory with the executed test inventory. A combined DLL does not imply every export, event or fix was tested. Required instruction/layout checks must actually run in the release build path. |
| ABI/layout | Verified field offsets and widths, nonzero padding, signed/boundary values, safe bounds rejection, relative-instruction relocation and register/stack/unwind behavior as applicable. |
| Initialization | Simultaneous entry, first event during initialization, repeated entry, failed initialization and defined retry; no premature ready publication or lost required event. |
| Modules/callbacks | Multiple observers, deterministic order, duplicate ID/hook rejection, partial registration rejection, callback failure and recursion; original called as promised and rejected code never called. |
| Models | Independently exercise every changed decision path; do not skip a second hook because the first rejected a candidate. Include documented native shortcuts, fallback paths and counterexamples. Explain which game behavior remains substituted. |
| Lifecycle | Same-save reload, a different save with reused IDs, session return, destruction/replacement, cooldown reset/expiry and any persisted mutation. |
| Gameplay | Reproduce the reported defect in Vanilla, observe it with a behavior-preserving hook, compare with the fix, test normal and out-of-scope cases, then disable/restart and verify restoration. |
| Distribution | Rebuild from recorded sources/toolchain, validate artifact hashes and package contents, keep install/test documentation current. Rejection, save and MP claims require their corresponding evidence. |

Release status must name the passed tier, such as source-reviewed, structurally checked, model-tested, original-code-offline-tested or game-observed. Use ready/tested claims only within their recorded scope. A pending gameplay test cannot be promoted by an installation success.

## NativeModBase status at introduction of this checklist

Source inspected on 2026-12-13: host.cpp, api.h, hooks.asm, CMakeLists.txt and README.md. Existing safeguards include an exact executable hash, loaded prologue/call-site checks, pinned MinHook, an observation-only API, per-module registration rollback and retention of accepted modules. Existing historical tests remain qualified in the [host workflow](README.md#live-prototype-test-on-184).

This documentation change did not modify native code, rebuild the host or run the game. It does not certify the full matrix. Explicit open work includes dependency thread/error handling, injected partial activation/rollback failures, observer initialization/re-entry and lifecycle cases, assembly/ABI preservation checks and a production/test inventory gate. The host logs setup/rollback errors, but complete recovery is not independently established by those logs. Its initialized atomic flag currently prevents another initialization attempt; it is not a reusable ready/completion signal. Do not expose it as one in a future API. Full live attack-notification behavior, save reload and multiplayer acceptance remain pending under their original audit limits.
