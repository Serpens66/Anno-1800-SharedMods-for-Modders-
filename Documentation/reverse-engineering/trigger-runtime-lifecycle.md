# Trigger runtime lifecycle: keys, indices, virtual state and action dispatch

This continuation of [registration ingress](trigger-registration.md) audits the same PC executable SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. RVAs are build-specific. [The receipt](baseline/evidence/trigger-runtime-lifecycle-20261213.json) pins current extracted sources, instruction/data anchors and actual Rizin/Ghidra exports. Native names below remain analyst labels unless a serialized field name is stated. No game, save or multiplayer execution occurred.

## Boundary and current input audit

The audit extends the original fresh-registration chain through selected alternate creators, index insertion/removal, a concrete condition vtable, result consumption, action-list dispatch and the common condition serialization record. It does not claim that every condition subclass, creator, action side effect, scheduler or disk/save version is reconstructed.

Current complete owning Trigger/TriggerSetup/Condition/ConditionEvaluateTextSource/ConditionPropsNegatable/ActionRegisterTrigger definitions, relevant templates/defaults and the SubConditionCompletionOrder/ComparisonOperator datasets were extracted and their relevant structures read. Full assets 130221 (Trigger) and 103532 (cut TutorialQuest) were retained; both have no BaseAssetGUID. The latter's configured nested TextSource condition is cut content, not runtime acceptance evidence. The earlier [TextSource evaluator audit](condition-evaluate-textsource.md) remains the authority for its Boolean/numeric behavior.

Condition configuration binder `0x208F160` maps SubConditionCompletionOrder to config WORD +0x10, IsOptional to byte +0x12 and LinkAllActionsToQuest to byte +0x13. Dataset order IDs are Parallel=0, Linear=1 and MutuallyExclusive=2; default is Parallel. These **configuration offsets differ** from runtime offsets below. They do not identify the special getter `0x1FFD5E0` flag +0x28: that getter selects native property ID 0x6D, and its complete authoring identity remains open. A nearby familiar property binder is insufficient proof.

## Generated registration key: correction of an inferred ordinal

Both `0x98DE00` (lookup key) and creator method `0xA56250` (generated key) use the identical narrow format literal at `0x50F34E8`: `AutoRegister%d_%d`. The first variable argument is the low32 GUID; the second is the signed16 processing selector from TLS +0x1574 promoted to signed32. The formatter receives those in R8D/R9D. Thus the inspected generated key is `AutoRegister<signed32 GUID>_<signed16 context>`.

The preceding registration chapter described a zero ordinal from a pre-call stack zero. That is **not an established third format argument or suffix**. The literal contains only two conversions. Helper `0x514D0` homes R8/R9 at entry RSP+0x18/+0x20, passes a va-list pointer beginning at entry RSP+0x18 to `0x51520`, and that lower helper passes the actual format and list onward at `0x515C8`. This is a bounded argument-to-format correspondence; no complete external formatter ABI or CRT symbol is assigned.

Equal GUIDs in different processing contexts therefore generate different inspected keys. Equality of these two format paths does not prove that every selector, explicit name or clone uses that key. The same GUID alone remains insufficient to identify an active runtime instance.

## All five selector tables, with different creation paths

Selector `0x98FCA0` sign-extends the WORD and accepts 0..4; unsupported values return null. Table identity and selected slots were independently checked as data:

| Selector | Vtable RVA | Root creator +0x08 | Embedded condition +0x20 | Post-setup +0x28 | Generated-name +0x48 |
| --- | --- | --- | --- | --- | --- |
| 0 | 0x50F7E18 | 0xA54960 | 0xA55D00 | no-op 0x4EE00 | 0xA56250 |
| 1 | 0x50F7E80 | 0xA510C0 | 0xE9430 | no-op 0x4EE00 | 0xA52CD0 |
| 2 | 0x50F8000 | 0xA54960 | 0xA505E0 | 0xA50B40 | 0xA51020 |
| 3 | 0x50EB0E8 | 0xA54960 | 0xA505E0 | no-op 0x4EE00 | 0xA50AB0 |
| 4 | 0x50EB150 | 0xA54470 | 0xA55D00 | no-op 0x4EE00 | 0xA56250 |

This resolves virtual target identity, not a public scope enum or complete semantics of cases 1/4. Cases 2/3 get their embedded condition through property accessor `0x1FFE0E0` (native property ID 0x78), taking its +0x10 pointer or returning null. Their slot +0x18 produces an empty three-pointer action view through `0xA505B0`, rather than the case-0 action source. Case 2's `0xA50B40` sets runtime IsPermanent +0x162, calls `0x13C8E40` to set UpdateManually +0x163 and register the selected update route, then calls `0x13CA080`. The latter sets IsActive +0x169 when previously clear and reaches manager helper 0x993130 before virtual +0xD8. Full scheduler ownership is still unestablished.

The common root creator's special branch `0xA56C20` rechecks its condition view, property 0x6D and byte +0x28; absent/false returns an empty result. An empty source pair allocates through `0x98DB00` with type0, rejects null, writes GUID through root +0x78, records creator selector through root +0x15E, and sets IsPermanent +0x162. It contains distinct manager/name-index and nested construction paths. A nonempty source instead iterates existing source children through virtual +0xA8 and invokes their +0x58 with the configuration. This branch is therefore not interchangeable with ordinary fresh allocation. Its entire multi-stage construction and authoring flag remain partial.

## Runtime membership has owners, roots and guards

Factory result finalizer `0x98EA60` returns immediately when its byte R8B is nonzero. Otherwise it installs a weak self association at runtime +0x10/+0x18 and a weak parent association on existing children at +0x120/+0x128. It distinguishes runtime IsNetSafe +0x40 when choosing the manager's monotonic counters +0x470 versus +0x474 and generated identity handling. It eventually invokes root slot +0x48. None of these counters is the asset GUID.

Named active insertion `0x98C5A0` accepts manager RCX, runtime/control pair RDX and name R8. It rejects a null runtime and the 16-bit processing-selector sentinel 0xFFFF. Otherwise it addresses manager +0x440 and inserts a value containing a retained strong pair plus processing WORD. The common registrar also inserts a named weak reference at manager +0x460 in its selected registration branch (`0x98F231..0x98F24A`), then performs initialization. These are different indices and ownership strengths.

Removal `0x98C670` erases the named +0x440 entry, handles a separate +0x450 membership, recursively removes children from virtual +0xA8, and conditionally erases +0x460. Its predicate `0x13C8BE0` attempts to lock the weak parent association +0x120/+0x128 and returns true when no live parent is obtained. Thus weak-name removal is root-sensitive, not simply unconditional erasure of every child. Initial type/active guards and secondary-index cleanup also remain part of the call.

This closes local producers/readers for the named indices further than a lookup-only explanation. It does **not** close all duplicate-name/collision behavior, expired-parent cases, iteration reentrancy or a runtime explanation of Serp's active XML registration observation. Existing restart code and observed no-op remain separate evidence.

## Concrete condition: initialization, evaluation and action handoff

The independently associated ConditionEvaluateTextSource vtable is 0x51D1228. Its relevant slots are:

| Slot | Target | Bounded role |
| --- | --- | --- |
| +0x40 | 0x4EE00 | Exact `ret 0` no-op: the immediate operand is zero stack cleanup, not an RAX/Boolean return assignment. Initialization dispatch alone does not evaluate this condition. |
| +0x100 | 0x13CAED0 | Common guarded state/child update. |
| +0x108 | 0x1AF61D0 | Previously audited concrete expression evaluator. |
| +0x110 | 0x13CB860 | Separate status predicate; do not infer its result solely from local WORD value. |
| +0x118 | 0x13CBC10 | Selected zero-result completion/action handoff. |
| +0x120 | 0x13CBD40 | Tail-dispatch to +0x128. |
| +0x128 | 0x13CBD50 | Shared terminal callback path. |
| +0x130 | 0x13CBE70 | Shared negation wrapper, calling +0x108. |

Common update `0x13CAED0` first inspects IsPermanent +0x162, UpdateManually +0x163 and IsResolved +0x165. Selected repeated work can return early. Other branches reset Result WORD +0x15C to -1, consult parent status, and call +0x130 only when the local cached/changed-state gates permit. It writes the resulting WORD to +0x15C. This connects the earlier raw evaluator return to the stored result; registering a pointer does not force that call on every path.

It then combines child states according to runtime SubConditionCompletionOrder +0x15A, visiting the +0x28/+0x30 vector in 16-byte pairs. `0x13C9900` handles the Parallel/Linear aggregate branch, skips IsOptional +0x166 children, updates selected manual children through +0x100, and preserves local -1/0/1 distinctions. The MutuallyExclusive branch has separate completion and child handling in 0x13CAED0. Exact complete scheduling and every subclass's status predicate remain outside this audit.

At the common update's final handoff, +0x110 true together with stored Result==0 selects +0x118; other paths select +0x120. For this vtable, `0x13CBC10` executes an optional callback at object +0xA0 (guarded by +0xD8), then passes the configured action vector at +0x48 to `0x13CB8A0`, and finally tail-dispatches +0x128. The callbacks and action vector are separate; a callback cannot substitute for proving an individual action ran.

Action context helper 0x13CB8A0 has additional quest/root/permanence/manual and optional context branches. Its selected handoffs call `0x990550` with an action-vector receiver and a condition ownership pair. The wrapper supplies selector 0xFFFF to `0x990330`; that helper first copies the 16-byte action pairs and retains references, then iterates the snapshot through `0x990850`. Snapshotting prevents the loop from simply borrowing the original mutable vector; it does not prove arbitrary action reentrancy safe.

`0x990850` reaches `0xA8EB20` with RCX action, RDX action pair, R8 condition pair and R9W selector. The executor checks action byte +0x35; when false it compares action WORD +0x2A with a current selector read through manager +0x72 and skips on mismatch. The permitted path stores selector +0x3C, installs source/parent associations, invokes action virtual +0x38, then releases temporary association/ownership. These are actual action-dispatch gates. Byte +0x35 and the selector namespace are not renamed as a public multiplayer guarantee. Individual action implementation side effects, nested action chains and transport remain open.

## Serialization record is not a full save contract

Common serializer `0x13C7C00` uses RCX runtime condition and RDX serializer (R8 is an additional serializer context, not a certified arbitrary caller argument). Named bindings identify Result WORD +0x15C, SubConditionCompletionOrder WORD +0x15A, IsPermanent +0x162, UpdateManually +0x163, IsResolved +0x165, IsOptional +0x166, AllowResetTrigger +0x167, IsActive +0x169, IsNegated +0x16C, ShouldBeSerialized +0x16A and LinkAllActionsToQuest +0x16B. UniqueID +0x154, AssetGUID +0x150, Trigger +0x15E, SessionID +0x20 and AreaID +0x160 have separate named operations.

It also serializes Actions at +0x48, condition-history/quest-data objects and SubConditionKeys, with different read/write branches keyed by serializer byte +0x40. Subcondition keys are built from runtime names rather than being a plain list of asset GUIDs; post-processing 0x13CDE90 follows. This is tangible saved graph/state structure evidence, but does not close outer disk chunks, version migration, all derived serializers, restoration order or a live roundtrip. In particular it does not demonstrate that XML definitions are refreshed for already saved instances.

## Resulting frontier

The original chain remains **partial-static**: key formatting, selected alternate targets, named index producers/removal, a concrete update/evaluator/action dispatch path and named common serialization are now traced. Remaining work includes property 0x6D/+0x28 authoring identity and complete special construction, full cases1/4, all subclass gates/side effects, world scheduler/lifetime, duplicate and active-restart runtime outcomes, outer graph restoration/save versions and multiplayer authority. The [Stronghold method](baseline/stronghold-methodology.md) requires keeping those frontiers visible instead of relabelling a broad chain closed after tracing one concrete vtable.
