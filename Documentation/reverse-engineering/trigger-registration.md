# Trigger registration: argument, message, creator and runtime object

Static audit on 2026-12-13 of PC `Anno1800.exe`, SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. All addresses below are RVAs. The [byte receipt](baseline/evidence/trigger-registration-20261213.json) records selected instructions, constructor/vtable associations, source fingerprints and actual Rizin/Ghidra exports. Names are analyst labels unless diagnostics are explicitly identified. No game process, native call or hook was executed.

## Audited boundary

The audit follows `RegisterTriggerForCurrentParticipant` from its Lua integer check through the TextSource branch, serialized GUID, receiver context and `CConditionManager::RegisterTriggerForProcessingParticipant`. It then follows the common registration helper's output, creator selection, ordinary fresh-condition creation, initialization handoff and result ownership. A separate XML-action path was inspected to distinguish its existing-instance branch from the Lua entry point.

This closes the **recorded argument and selected fresh-registration handoff**, not every condition evaluator, action side effect, alternate creator, scheduler pass or save serializer. The ordinary and alternate creator branches remain distinct. The outer creator result can be null, and an initialized condition is not proof that its predicate or actions have completed. Existing [trigger lifecycle observations](../gameplay/triggers.md) retain their original test certainty.

## Current XML structures and a concrete instance

The complete current `Trigger`, `TriggerSetup`, `Condition` and `ActionRegisterTrigger` property definitions, relevant defaults and templates were read. The `Trigger` property contains an embedded TriggerCondition, vectors of embedded TriggerActions/SubTriggers and an embedded ResetTrigger. The ordinary Trigger template supplies Trigger/TriggerSetup alongside Standard; AutoCreateTrigger is an embedded shape. This is data composition, not a native function signature.

The full inspected asset `130221` is template Trigger, has no BaseAssetGUID, and uses ConditionPlayerCounter with PopulationByLevel, Context15000003 and CounterAmount1. Its action list unlocks/unhides specific assets, and its ResetTrigger is an inherited empty value. These facts identify the input's owning definition; this audit does not claim to execute that condition or its listed unlock actions.

The TriggerSetup template's effective auto-registration defaults differ from an empty explicit TriggerSetup block. Named native binder `0x2116BA0` independently maps AutoRegisterTrigger to config byte `+0x10`, AutoSelfUnlock to `+0x11`, and UsedBySecondParties to `+0x12`. These are **configuration** offsets, not runtime condition flags. The larger Trigger binder at `0x2114BF0` reads the named embedded condition/action/subtrigger/reset fields; its action and subtrigger vectors have distinct owning offsets.

`ActionRegisterTrigger` declares TriggerAsset as an Asset requiring Trigger, plus UnregisterTrigger and InheritArea. Its authoring description says registration resets an existing trigger; Serp's earlier observations report no effective registration while active. The native action has a real existing-instance restart route below. Neither that route's name nor this description replaces the unresolved active-state trace.

## Lua argument to typed message

| Stage | Native evidence | Contract |
| --- | --- | --- |
| Lua C wrapper | `0x1747CC0` | Exactly one explicit argument; exact Lua integer tag `0x13`. Reads its low DWORD. Wrong count/tag reaches overload/error helpers. |
| Expression bridge | Wrapper calls `0x1749520` | Builds the named operation. The bridge and native metadata are not evidence that every other interface accepts Lua's conversions. |
| TextSource dispatcher | `0x1747D30`, selected branch at `0x17485A1` | Requires one expression argument, evaluates it and tests conversion success before calling sender `0x98F3A0` at `0x17485EA`. |
| Sender | `0x98F3A0` | Consumes GUID32 from EDX and obtains manager/context through globals. The incoming RCX is not used as a certified manager argument in this span. |
| Frame | Header stores `0x98F475/0x98F47C` | Family `6783062F`, operation `EEB3637B`; routing metadata then one GUID DWORD. |
| Receiver | `0x14DE310` | Applies conditional participant/context/session metadata, reads GUID32 and invokes `0x98F530` at `0x14DE4BF` when the manager global is available. |

The accepted Lua wrapper returns EAX0: zero Lua return values. It is not a registration-success Boolean. Likewise the typed dispatcher recognizing the message does not establish that its gameplay consumer created a condition. See [message framing and context](meta-message-pipeline.md).

The sender temporarily clears TLS byte `0x1570`, obtains a 16-bit current-participant selector from a manager field `+0x72`, and installs it at TLS `0x1574` before writing routing metadata. It enters a temporary context through `0x363C00`; the payload itself has no second participant argument. It restores the saved participant unless it is sentinel `0xA9`, and restores the original TLS byte at return. Full identity/lifetime of the selector-producing manager remains outside this audit; a public participant GUID or list index must not be substituted by assumption.

## Receiver to registration request

Diagnostics in `0x98F530` identify `rdgs::CConditionManager::RegisterTriggerForProcessingParticipant`. Its principal machine inputs are manager RCX and GUID EDX. After optional diagnostics it calls common helper `0x98EFF0` with an output pair, no supplied existing asset pointer, the GUID and the following stack inputs:

| Common-helper input at entry | Value for this receiver path | Bounded meaning |
| --- | --- | --- |
| RCX | Condition manager | Owner of request state and indexing helpers. |
| RDX | Caller output pair | Runtime pointer plus shared ownership/control information. RAX returns this result-storage pointer. |
| R8 | Zero | No explicitly supplied asset pointer; creator can resolve the GUID. |
| R9D | Trigger GUID32 | Asset identity, not a live condition instance ID. |
| `[entry RSP+0x28]` byte | 1 | Creation/registration-mode byte passed onward; participates in generated-name and later initialization paths. Not a complete public flag name. |
| `[entry RSP+0x30]` WORD | 0 | Internal creator selector. It is not a ToolOne dataset ID established by this audit. |
| `[entry RSP+0x38]` pointer | Empty source/context pair | Passed into the selected creator. |
| `[entry RSP+0x40]` byte | 0 | Separate post-creation option. The XML fresh-registration path supplies 1 instead. |
| `[entry RSP+0x48]` pointer | Empty narrow string object | Name source; selected creator can generate a name when empty. |

Entry offsets above are not offsets after a prologue. The observed RDX result pair must not be replaced by a single Boolean or treated as a Lua return value. Shared ownership increments/decrements and destructor paths are part of the code, not proof that an arbitrary caller may retain a raw pointer.

## Stateful request views and creator selection

The helper uses scoped request views constructed by `0x1925540`, `0x1924AB0` and `0x1924C10`. These save/copy request settings around a manager-held object at `+0x538`; the GUID setter writes an optional GUID/value pair, while the selector setter writes a WORD plus validity byte. This is a separate **request object** origin, not fields at the same offsets in a runtime condition. Its full original type names and concurrent-use contract remain unknown.

Creator selector `0x98FCA0` sign-extends the WORD, handles values0 through4 and produces a null result for unsupported values. Different cases install different vtables. The selected case0 installs `0x50F7E18`; its slot `+8` points to `0xA54960`. The case's destructor and other slots are separate methods. Obfuscated RTTI names do not supply a meaningful public scope enum.

The creator records GUID at `+0x10`, asset pointer at `+8`, and a separate byte at `+0x14`. When no asset pointer is supplied, it invokes the asset resolver's virtual slot `+0x18` with the GUID. That resolution result is later checked; writing a GUID does not create an asset definition.

## Ordinary fresh creation and initialization handoff

Creator method `0xA54960` obtains its configured embedded condition through vtable slot `+0x20`, resolved for the selected table to `0xA55D00`. That helper requires an asset pointer and the property view reached through `0x1FFE1E0`, then returns its embedded-condition pointer at `+0x10`. A missing view returns zero; the creator propagates an empty output pair.

For mode1 and an empty input name, slot `+0x48` calls `0xA56250`. It formats the GUID together with the signed16 processing selector from TLS `0x1574` and a zero ordinal using a native format string. This is a named instance key, not simply the trigger GUID. The companion manager helper `0x98DE00` constructs a similarly context-qualified key for lookup. Exact formatting and all uniqueness/collision rules are not inferred from the argument list alone.

The creator then queries a separate property through `0x1FFD5E0`. A present view with byte `+0x28` set chooses `0xA56C20`; otherwise it chooses ordinary builder `0xA562B0`. The selected property/flag's complete authoring identity is not established, so this is not renamed as a known XML Boolean. The large alternate branch and other selector cases remain explicit frontiers.

For the recorded ordinary branch:

- An empty source pair enters the embedded-condition type/factory path through `0x1933090` and `0x98DB00`. Failure yields a null runtime result.
- Successful creation sets up the runtime asset/context fields and condition graph. The selected virtual handoffs load configured action/subcondition views and supply them to consumers through `0xA7CF40`/`0xA7D7D0` and corresponding condition slots. These calls establish configuration transfer, not action execution.
- A nonempty source pair takes a separate cloning/reuse branch. It must not be described as identical to fresh allocation.
- The common registrar checks the returned pointer. On the recorded mode/source combination, it invokes root virtual slot `+0x40`, then recurses through child pairs at root `+0x28..+0x30` using `0x13C83E0`. That helper repeats slot`+0x40` and child recursion. All subclass implementations and subsequent evaluation effects are not closed here.
- A separate post-creation option can invoke root slot`+0x100` when root byte`+0x163` is clear. The Lua receiver path supplies false for this option; the XML fresh path supplies true.
- Secondary helper `0xA49710` receives manager subobject `+0x558` and the root. Its registrations depend on additional properties. Full consumers of those secondary indexes remain outside the selected fresh-ingress boundary.

The output pair is moved to caller storage and temporary references are released. No code in this audited boundary proves that the condition immediately evaluates true, that TriggerActions completed, or that a save now contains the new graph.

## XML existing-instance path is not the Lua ingress

Native `CActionRegisterTrigger::OnExecute` at `0x1531DC0` validates the requested asset/property and manager, builds a context-qualified key and looks it up through `0x98D850`. The unregister branch calls `0x98C670` when a result exists. The registration branch can obtain inherited area through `0x1532520`, then reaches helper `0x15323C0`.

`0x15323C0` has a concrete branch on an existing result pair. With an existing pointer it calls `0x98FA30`; without one it calls `0x98EFF0` with selector0, an empty source pair and post-creation option1. The restart helper looks up a named entry, obtains its weak/shared pair where possible, calls manager removal `0x98C670`, enters recursive removal `0x13C86F0`, and then calls the common registration helper again. Recursive removal itself depends on a valid parent reference and manager; it visits children and performs additional manager cleanup before a local reset helper.

This is **static restart-route evidence**, not a new game observation and not a completed explanation of every active-instance result. Key construction, map membership, runtime flags, weak-pair expiration and subclass/reset behavior still determine what actually happens. The earlier [Serp registration observations](../gameplay/triggers.md#savegames-removal-and-extension-points) remain intact. Do not silently replace them with a claim of unconditional reset, no-op or code refresh based on a function label. A failing/control trace or a full remaining active-state audit is required to resolve the comparison.

## What remains open

Closed here: exact Lua argument shape, low32 GUID handoff, typed message/receiver association, scoped native request inputs, selected creator/vtable boundary, ordinary fresh result/null handling, initialization dispatch and distinct XML existing-result route.

Open: every creator selector and special-property branch, full named-key uniqueness and duplicate lifetime, all virtual initialization/evaluation/action implementations, active XML restart effect, saved-definition snapshot implementation, scheduler registration/persistence, context/thread ownership and live multiplayer. Existing tests about these subjects are not repeated or promoted by this audit. Before an implementation, close every frontier relevant to its chosen feature rather than treating this bounded explanation as a callable native API.
