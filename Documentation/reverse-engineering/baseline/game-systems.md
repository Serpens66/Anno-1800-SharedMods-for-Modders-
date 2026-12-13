# Native game systems: a bounded semantic baseline

This is the human-readable map of the curated [function and field dossiers](contracts.json). It connects the existing feature audits so a new chat can start from a state owner, a field or a consumer rather than an unexplained function address. It is a **partial semantic baseline**, tied to one executable. The raw function/call/reference catalogue supplies discovery coverage; neither its size nor this chapter closes every gameplay contract.

The [platform overview](platform-overview.md) joins these dossiers into five reusable engine domains and existing scripting access routes. The object follow-up corrects the inspected context table to **64 slots**, using independent lookup bounds and traversal arithmetic; the earlier 32-slot wording remains only in its immutable historical audit. Current access entries separate exposure from callable ABI and runtime acceptance.

## Identity, confidence and reuse

The independently hashed installed `Anno1800.exe` is SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. The prior startup audit records PC build `18.4.1412158.165275`. All locations below are RVAs, not file offsets or ASLR-adjusted process addresses. The inspected preferred image base is `0x140000000`; use the actual loaded module base when observing a process.

On 2026-12-13, Capstone instruction assertions rechecked 35 selected anchors across the chains below. [The receipt](semantic-validation.json) records exact instruction bytes, decoded operands, tool versions and current schema/default/dataset hashes. These assertions are narrower than a whole-feature audit. A prior audit's explanation and its runtime limits remain the source of each dossier; a fresh local byte check does not silently turn every historical claim into a new independent result.

`confirmed` in the dossier means that its **bounded role or dataflow** is supported by the cited audit. It does not certify every parameter, a complete C++ signature, all callers, all branches, thread ownership or runtime behavior. Function names here are descriptive analyst labels. Empty parameter lists mean *no complete parameter mapping recorded*, rather than zero arguments. Unknown native types, units, ownership and registers are deliberately explicit.

The original extracted archive build has not been independently matched to the executable. New implementation work must recheck the user's current sources and complete the feature-specific audit. None of the following is permission to invoke an address using a guessed ABI.

## Loader startup: asynchronous prerequisites and a separate UI

Owner: the native mod-startup manager. Read [the complete startup audit](../modloader-startup.md) for all recorded gates, callback sites and historical test conditions.

| Stage | Function or site | Input and output contract |
| --- | --- | --- |
| Query feature policy | `0x3B6670`, `0x3B6390` | General loader and mod.io switches are separate. General diagnostics identify 0 disabled, 1 enabled, otherwise unknown. Readiness can return 2. |
| Update startup | `0x3C10C0` | Reads readiness byte `+0x69`, state `+0x30`, prior state `+0x34`, general switch `+0x38`, online switch `+0x3C`. |
| Begin online work | `0x3BF7C0` | State 2 with both switches enabled queues initialization and returns; queued work can select state 3. |
| Release normal startup | callback writes `0x3C06E3`, `0x451FCD` | Completion chooses states 4 or 5. State 3 itself does not call shared setup. |
| Shared setup | `0x3C0A90` | Entry to states 4/5 can perform setup. Guard `+0x62` and general switch can still return early. Online sources require both switches. |
| Apply data patches | `0x3BC950` -> `0xA5160` | Common path has manager/switch guards; actual direct loader call is at `0x3BCAE9`. |
| Present startup completion | `0x23BE9B0` decision region | Uses UI and scene state. The inspected decision does not check load-pass completion. |

These are different milestones: job queued, callback completed, setup attempted, patch pass entered, patch pass completed, data consumers ready. Manager byte `+0x62` is set after the common path returns, including possible early returns. It is not a substitute for observing the actual loader pass.

The isolated historical dispatcher harness executed the copied native decisions with external calls stubbed and passed eleven assertions. It did not contact mod.io or execute the real loader/UI. The historical failed boot's manager state was never captured. A pending online initialization is compatible with that incident, but the incident is not proof of that cause. A new diagnostic should capture switch writes, callback outcomes and UI/load-pass timestamps together.

## ConditionEvaluateTextSource: result representation controls comparison

Owner: a derived native condition and its shared negation wrapper. Read [the parser and schema audit](../condition-evaluate-textsource.md).

The serialization/configuration routine `0x1927300` binds expression `+0x170`, operator `+0x178` and float threshold `+0x17C`. Constructor `0x1AF5EF0` installs vtable `0x51D1228`. The shared wrapper `0x13CBE70` calls the derived evaluator `0x1AF61D0` through virtual slot `+0x108` and then applies negation.

The dataflow is:

1. Evaluate configured expression through `0x773930` and inspect its tagged result.
2. Result tag 4 enters the inspected wide-text path. Other tags go to a local zero result.
3. Boolean parser `0x54E20` runs first. Successful Boolean parsing returns directly; neither comparison field is fetched on that path.
4. Only Boolean parsing failure permits floating-point comparison. All five operators are implemented. An additional integer fallback truncates the configured float threshold.
5. Unhandled parsing also returns local zero. The outer wrapper applies the same negation logic to that result and Boolean true. Boolean false returns `0xFFFF` locally.

| Representation or field | Meaning established here | What cannot be inferred |
| --- | --- | --- |
| `ComparisonType` | `AtLeast=0`, `AtMost=1`, `Equals=2`, `LessThan=3`, `MoreThan=4` in the audited dataset/mapping | That comparison is reached for every configured expression |
| Boolean text | Exact `true`, `false`, `True`, `False` recognized | Every spelling/casing or every TextSource return type |
| Integer Boolean fallback | Some characters consumed, no parser error; result is `parsedInteger == 0` | Full-string numeric validation |
| Text `0`, `2`, `0.5` on this helper's path | Integer conversion can yield true, false, true respectively | That an actual historical expression returned this text and tag |
| Local result 0 / `0xFFFF` | Shared negation wrapper handles these statuses | That zero universally means success in every engine subsystem |

The complete Boolean helper and its evaluator caller were additionally inspected in the current image. At helper entry, `RCX` is output storage and `RDX` is a nullable wide-string pointer. Byte `output+0` contains the Boolean only when `output+1` reports a valid parse. `RAX` returns the output pointer. Null input and failed conversion clear validity while leaving the value byte undefined or stale. The evaluator tests validity before using the value; a diagnostic must do the same. This bounded machine contract is not a public API declaration.

The lone configured asset found by the prior audit is cut tutorial content using a Boolean binding. A numeric threshold on that asset does not show that the engine performed a numeric comparison. Historical always-true/false observations remain observations: they lack the tag/string/branch trace needed to assign a cause. Capture the tag, actual wide string, Boolean parse status, numerical branch entry and outer negation for a new diagnosis.

## Parent-condition objects: Boolean success and object delivery are separate

Owner: runtime object filter, action context, optional condition interface and quest fallback. Read [the complete object-provider audit](../object-use-parent-condition-objects.md), including all nine concrete providers.

`ObjectUseParentConditionObjects` becomes the runtime filter byte `+0x56`. Its branch at `0xA58FF8` calls `0xA5AA80` at `0xA5902B`, bypassing the ordinary GUID/participant/area/session search. Additional ordinary filter fields beside the flag do not automatically narrow the inherited list.

| Handoff | Contract |
| --- | --- |
| Action -> list helper | `ActionStopObjectMovement::OnExecute` region `0x1542590` calls shared helper `0xA58A40` at `0x15425E8`. List-returning wrappers may impose `MaxObjectCount`. |
| Context -> condition | `0xA57C90` tries the condition references carried by the action context. |
| Condition -> provider | RTTI cast at `0xA73CD0` checks condition base descriptor `0x5F43780` against provider descriptor `0x5F4DB60`. Slot zero of the resulting interface is called at `0xA5AAD5`. |
| Provider -> action callback | The helper walks 16-byte object references. `0xADE000` resolves an OID when its cached pointer is empty; existing callback consumes resolved objects. |
| No provider -> quest fallback | Separate quest lookup can enumerate through `0xA5AD90`. A valid provider returning an empty list stays on the provider path. |

`ConditionShipsInRange` provider `0x168F460` copies the matching ships in `ValidTargets` at `+0x1D8`. `TargetObjects` at `+0x1C0` identifies the objects those ships approach. Reversing these vectors would change which objects an action affects. `ConditionQuestPickup` provider `0xA2D080` returns the collector's stored ID, which is not the pickup object's identity.

The audit enumerates nine providers from RTTI, secondary vtables and runtime tables. Runtime type indices differ from ToolOne `ConditionType` dataset IDs. A condition can evaluate true without implementing this interface; forcing an RTTI cast cannot manufacture its subobject, result list or lifetime contract. The proposed XML combination and any extension hook have no game test. Nested conditions, delayed actions and quest-level handlers must verify which parent context actually reaches the consumer.

## Attack notifications: dispatch, matching and blocking are separate stages

Owner: damage warning state, notification dispatcher, runtime notification and notification manager. Read [the attack audit](../attack-notification-audit.md) and [the caller-specific logging contract](../native-call-logging.md).

The recorded chain is positive-hit caller `0xCE8AA4` -> warning selection `0x8B5B80` -> dispatch call `0x8B5E29` -> `0x950350`. Direct/queued paths converge at `0x96B5C0`, resolve the asset and submit it to `AddNotification` at `0x3D09A0`.

At that specific dispatch call, `R9` points to a stack record. Its first DWORD contains warning GUID `500694` for a ship or `501653` for a building; further payload includes object/location data. This does not establish a general signature for every caller of `0x950350`. The existing host checks the attack caller's return address before interpreting `R9` using this contract.

| Value or decision | Producer -> consumer | Remaining boundary |
| --- | --- | --- |
| Warning selection | Component lookup -> immediate GUID and bit-0/bit-2 gate -> dispatch | Record reset and diplomatic-war relationship unresolved |
| Blocking duration | XML `NotificationBlockingTime` -> base config `+0x20` -> runtime notification `+0x70` | Complete native duration type/unit and archive/executable build pairing not independently certified here |
| Prior-entry match | `AddNotification` virtual match -> SideNotification matcher `0xB9EF60` and base matcher | Complete identity criteria unresolved |
| Block registration | Accepted insertion -> clock + duration -> expiration | Full expiration lifecycle and actual in-game queue count unresolved |

Ship warning explicitly supplies `900000`; building warning inherits the SideNotification template's `0`, while the base property default is `50000`. These levels must stay separate. Native code does consume the XML duration, but Serp reports ineffective cooldown and ineffective attempted XML edits in the tested attack scenario. That combination leaves a diagnosis to resolve; it does not justify removing the native duration consumer from the model.

Count damage events, dispatch attempts, accepted queue insertions, visible warnings and voice lines separately. The existing observer event counts the audited dispatch attempt. More observer events do not prove more accepted notifications. A new fix needs the missing matching/reset/expiration evidence and a failing/control trace.

## Seasons and EcoSystem: enable flags depend on initialization and context

Owner: scenario asset state, Season manager, area EcoSystem manager and downstream effect consumers. Read [the full scenario and Sandbox audit](../season-and-ecosystem-sandbox.md), including hot-load scope and multiplayer gate.

Season feature resolver `0x8D5D60` calls scenario predicate `0x841A10` with **internal** type values 1 and 4 and resolves hardcoded feature GUIDs 24831 and 5917. These internal numbers differ from the authoring dataset IDs. No matching active scenario means no feature.

| Operation | Data/state flow | Consequence |
| --- | --- | --- |
| `SetEnabled` -> `0x8D52F0` | `RCX` is manager; `DL` stored to byte `+0x4D`; feature queried separately | Enables update prerequisite; does not initialize pool or clean up effects |
| Initialize -> `0x8D3AB0` | Feature availability -> enabled; absent current season -> default pool -> selection | An enabled byte alone does not reproduce initialization |
| Select -> `0x8D5340` | Feature + pool/history/overrides -> upcoming entry | Successive/random/loop behavior belongs to this layer |
| Override -> `0x8D6F50` | Season GUID and unsigned priority -> pending entry | Larger unsigned priority wins; equal priority prefers earlier queued timestamp; promotion is later |
| Expire -> `0x8D3990`, `0x8D4E80` | Simulation time and feature -> outgoing removal -> attempted promotion | An expired getter GUID may remain after attempted removal |
| Promote -> `0x8D4F50` | Queued entry -> active state/end timestamp -> effects/audio/trade refresh | Queueing and application are separate operations |
| Apply/remove effects -> `0x8D5AF0` | SeasonEffect GUIDs + participant mask -> resolved participants -> effect calls | A Human0 mask does not include unrelated Human1; Coop peers share Human0 |
| Serialize -> `0x8D30F0` | Pool/times/current/next/overrides/effect cycle -> stored state | Serialization support is not proof of correct Sandbox hot-load restoration |

Silver summer 24992 supplies specific productivity buffs to Human0. Their data and the native application path establish intended targets; the historical Sandbox run did not measure actual production modifiers. Weather/UI changes alone do not prove simulation effects. Likewise skip-visual-updates at manager `+0x340` is narrower than a complete pause.

A concrete decompiler pitfall appears in the current Rizin/Ghidra Season setter output: its inferred prototype lists one argument and treats `in_DL` as an extra input. The instructions preserve `RCX` as the manager (`0x8D52F6`) and store `DL` to that manager at `+0x4D` (`0x8D52F9`). Both inputs are part of the observed machine contract. An inferred prototype can omit an argument; reconstruct types from instructions and callers before designing a detour.

EcoSystem initializes separately at `0x78C770`: internal scenario type 0 plus area/session checks select feature 667, seed quality entries and set active byte `+0x40`. Update `0x78C870` requires that active byte and checks independent pause byte `+0x41`. Releasing pause does not initialize the manager.

ToolOne scenario hot-load changes shared scenario asset state and reloads broad scenario overlays. It does not recreate the world using that scenario's normal setup/session. The native readiness gate rejects the ordinary active multiplayer-world case under the inspected helper state. Same-tick Lua calls do not bypass that gate. Automatic Sandbox progression, measured gameplay effects, save restoration and live multiplayer remain open. The historical single-player evidence is narrower: scenario context switches and explicit queued transitions succeeded in the stated cases.

## Lua dispatch and multiplayer: preserve exact receiver and arguments

The [binding catalogue](../lua-binding-catalogue.md) and [message-path audit](../lua-multiplayer-audit.md) extend this semantic map beyond the five chains. They keep an exact Lua path, receiver/metatable, wrapper, argument checks, native signature metadata, dispatch alias and message receiver distinct.

One common TextSource front end `0x7339B0` builds an expression through `0xF8F520` and `0x124D420`. Operation dispatch can compare a case-sensitive ASCII token's CRC32. For example, Lua `SetUnlockNet` maps to alias `UnlockNet`; its scoped writer and matching typed receiver differ from direct `SetUnlock`. A shared spelling across metatables is a search lead; it does not establish shared behavior.

Typed message submission, direct mutation, read-only queries and local presentation effects are different contracts. `Net` in a name is insufficient, and many audited message paths have no `Net` suffix. Trace both type IDs and the matching receiver, payload and participant/session/object context. A request can be synchronized across clients while affecting a single participant. Multiple Coop peers submitting the same operation can duplicate it.

The prior audit covers 238 scoped message paths from the captured 3,590 callable paths, with partial transport coverage. Existing observed multiplayer results retain their original conditions. The function catalogue does not promote an unresolved binding to a confirmed command or native ABI.

## Unlock state: GUID, scope, map state and policy

Read [the unlock-state audit](../unlock-state.md) for the complete bounded argument/routing/mutation/query chain and exact frontiers. `SetUnlockNet` and `SetRelockNet` require one integer-tagged Lua argument; their 32-bit GUID payloads converge with the direct commands on native routers `0x77FAF0` and `0x780250`. The `Locked` configuration's signed16 Scope routes Account, MetaGame, Participant, GGJ and CrossPlatform differently. These switches are not symmetric: the inspected relock and query switches lack the unlock router's CrossPlatform case.

The global table is keyed by GUID, not indexed by its numeric value. Reader `0xFFEF70` returns **AL** true for an absent entry or signed state greater than one. Unlock can erase a node or preserve an Unpackable node at state 2; relock inserts/finds a node and writes0. The callback payload follows mutation, while duplicate guards can return without callbacks. A callback returning true can also describe continuation after a null manager, rather than a successful effect.

That leaf reader has no PE unwind entry. Its independently read instruction span and bytehash are recorded; exact-address caller queries remain useful even when there is no indexed body. The high-level `GetIsUnlocked` path adds policy/context gates beyond the raw-table predicate. Initial default-state seeding, entitlement internals, save persistence and downstream UI/event consumers remain open. No construction-menu availability or DLC bypass is inferred from a raw table state.

## Pause and speed: requests, consensus and clock settings

Read [the simulation-clock audit](../simulation-clock.md). A named command reaches a typed message containing requester string, internal state 32 and two flag bytes. Receiver `0x1509930` calls request processor `0x752A30`; requester-map policy `0x7538F0`, later commit `0x753340` and final setting `0x7540F0` are distinct stages.

| State/value | Producer -> later consumer | Boundary |
| --- | --- | --- |
| Manager +0x34 pending | Accepted request/map decision -> later update | Successful Lua dispatch does not prove a pending or current change. |
| Manager +0x38 current | Later commit -> pause query/map policy/clock setter | Separate from +0x34 and from a generic nonzero pause marker. |
| Manager +0x3C remembered | Commit preserves nonpause state -> Continued request | Initial/default value and every reset lifecycle are not inferred. |
| State 3 / state 4 / state 5 | Fast / fastest / slow -> factor 2 / factor 5 / cached slowdown | State numbers are not factors; TripleFastForward's inspected factor is5. |
| GameSpeedFeature140416 SlowdownSpeed | XML0.5 -> native config+0x2C -> mutable global cache -> clock factor+0x88 | Runtime clamp0.1..5 differs from authoring bounds; startup cache is not live XML reload. |

Multiplayer mode can reject a request when its fifth flag is false and normalizes states3/4/5 to 0. Request-map unanimity and the fourth override flag determine pending-state selection; pause-boundary transitions can update all map entries. This is not a majority vote. `PausedInMenu` actually requests state 1 with allow-multiplayer false; the distinct state 2 clock-pause branch must not be assigned to that helper from its name alone. The [clock integration follow-up](../game-clock-integration.md) now traces timer units, accepted frame delta and 100 ms simulation commits. Smoothing, all alternative callers, requester lifecycle, saves and live multiplayer remain open.

## Economy storage: overloads, context and accepted changes

Read [the economy-storage audit](../economy-storage.md). `AddAmount(productGUID, amount)` and `AddAmount(amount)` have different message IDs and semantics. Integer-tagged Lua arguments narrow to 32 bits before TextSource parsing and native payload serialization. Area operations add an area WORD to the operation payload; meta operations select a participant economy through execution context. No extra participant argument is implied.

Area receiver resolves area economy+0x178, then its storage subobject+0x18. Constructors, vtables and slot targets connect the interface to ordinary area and meta overrides. The one-product helper rejects Influence1010190 and requires the product's high-level unlock query before virtual mutation. The one-amount helper enumerates existing product-map keys; it does not enumerate every Product asset.

For ordinary representable values, generic add accepts at most max(0,capacity-current) and generic remove clips to current stock unless its per-record negative gate permits otherwise. Negative amounts route to the opposite operation. Missing product records report zero actual change; this differs from an area's special-list counter insertion path. The actual-change output is discarded by this Lua command route. Reason 42 also takes a different accounting branch from reasons29/43/44/48.

The original audit left CanBeNegative initialization and capacity rebuilding open. The [storage lifecycle follow-up](../economy-storage-lifecycle.md) now connects both bounded chains, including existing-record preservation and final current clamping. Special-counter flush, alternate area classes, complete overflow behavior and outer save/UI consumers remain open. This does not establish a complete storage invariant or safe memory-write contract.

## Shared message frames and execution context

Read [the message-pipeline audit](../meta-message-pipeline.md). It connects the producer's12-byte length/family/operation header and conditional2/4/2 routing fields to staging, context installation, frame iteration and typed dispatch. Manager, collector, writer subview and reader state have different offset origins.

The inspected local staging function returns in multiplayer; it is not the multiplayer transport. The sixteen-slot consumer maps each slot to an internal participant context, drains its collector and clears used length. It restores the prior context only when that prior WORD is not sentinel0xA9. Sixteen slots do not mean sixteen active human players.

The dispatcher returns AL1 for a recognized type pair and AL0 for an unknown pair. Its caller ignores that result and advances using the stored frame length. Recognition, context selection, command acceptance, state mutation and visible result remain separate milestones. Optional observers, malformed-input handling, transport scheduling and full context/mapping lifecycle remain open.

## Extend a system dossier

Start with its owner and the unresolved boundary above. Follow inputs backward to writers/creation and outputs forward to consumers, normalization, destruction and terminal state. Include alternate, failure and fallback branches. For each argument or field record origin, exact position/register or stack location, native representation, signedness, unit, ID namespace, transformations, lifetime and return/out values; leave unknowns explicit.

Add durable evidence with the full module hash, RVA and instruction/call-site anchor. Preserve original audit/source hashes and distinguish independent rechecks, prior source findings and runtime observations. Only verified direct calls belong in a raw callgraph; a virtual-target inference or a logical dataflow relation needs its own edge kind. Do not silently flatten an indirect provider, queued callback or message receive into a direct call.

After a new finding, update the existing topic chapter and its dossier rather than creating a parallel edition of the same knowledge. The dossier is an index into maintained explanations, not authority to bypass the mandatory audit or erase pending work.

## Lifecycle follow-ups and corrected frontiers

Use the [state-chain register](state-chains.md) and four continuation chapters above the older frontier text when assessing current coverage:

- [Clock integration](../game-clock-integration.md) now connects timer units, physical/frame/simulation counters, the 100 ms commit and exact CorporationTime context query. Direct GameClock levels use a different enum from PauseManager states.
- [Storage lifecycle](../economy-storage-lifecycle.md) closes Product.CanBeNegative to config +0x28 and the new record gate +0x50, including existing-record and mode-2 skips. Capacity reset, Warehouse provider recomputation, signed delta and final current clamp are traced. The special-list counter's final consumer remains open.
- [Unlock lifecycle](../unlock-lifecycle.md) closes the bounded default flag producer and distinguishes raw state 1 visibility from raw unlocked state >1. Unlock/relock vectors +0x168/+0x180 belong to TrackingManager and drain into telemetry; they do not establish UI refresh. Typed map restoration is known, while outer save and complete bootstrap remain open.
- [Trigger registration](../trigger-registration.md) adds an actual message-to-creator parameter audit. Fresh registration, returned runtime/control pair, initialization and XML restart have separate branches. Static restart calls do not supersede Serp's observed active-trigger no-op without resolving key/index membership and runtime effects.

These refinements are additive provenance, not retroactive changes to the earlier source receipts. The catalogue's function `followups` expose corrections alongside historical statements.

## Current formerly-partial chain results

[The frontier audit](state-chains.md) advances the four earlier partial chains. The ordinary area's special map is a pending-delta accumulator: the selected synchronous participant/session/area route copies values into a per-GUID tree, clears source maps, then submits nonzero sums to meta storage with reason 47. Clearing precedes the final stock operation; zero cancellation and clipped/rejected changes do not leave a retry balance. See [the complete consumer audit](../economy-auxiliary-consumer.md).

[Unlock owner/codec evidence](../unlock-bootstrap-persistence.md) now connects concrete constructors, selector records, participant seed callbacks and two actual VisibleWhenLocked consumers. That flag can admit GUIDs to a particular list; it does not write state 1. Participant UnlockData/Data records reach the existing typed map codec. Clearing a selected map does not prove that the outer selector vector is replaced or cleared.

[Trigger runtime evidence](../trigger-runtime-lifecycle.md) now connects a concrete vtable's no-op initialization, guarded update, cached result, child combination and action snapshot/executor gates. Registration and actual action execution remain distinct. Both inspected auto-name/lookup paths use AutoRegister%d_%d with GUID and processing context; the prior inferred extra ordinal is corrected through additive function follow-ups. Other creators, full scheduler/graph restoration and the observed active XML outcome remain open.

## Python interfaces and future extension foundation

The [function surface](../python-function-surface.md) provides current names and signature evidence with scoped Lua comparison; [event payloads](../python-event-payloads.md) closes selected signed fields and ownership while registering unresolved converters. [File routing](../script-entry-routing.md) connects ActionExecuteScript schema/storage to extension dispatch and bounded native file readers. [Binding architecture](../script-binding-extension.md) follows actual per-language publication/invocation and a shared native query, then defines a separate proposed host contract. Use these chapters before interpreting a missing Lua dump entry as a new engine capability or treating a getter as a usable event.
