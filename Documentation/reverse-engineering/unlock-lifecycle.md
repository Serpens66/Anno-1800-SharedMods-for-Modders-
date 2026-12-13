# Unlock lifecycle: defaults, visibility, restoration and telemetry

This continues [Unlock state](unlock-state.md) with a static audit of the state producers and consumers that were previously open. It preserves that chapter and its historical receipt. The two changed-GUID vectors previously identified at manager offsets `+0x168` and `+0x180` now have a proved owner and consumer: they belong to **TrackingManager telemetry**. They are not established UI refresh queues.

The current executable was independently hashed in full: SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, matching the previously recorded build `18.4.1412158.165275`. All addresses below are RVAs; names are analyst descriptions. The [immutable receipt](baseline/evidence/unlock-lifecycle-20261213.json) records current instruction/data assertions, current extracted-source hashes and targeted Rizin/Ghidra export fingerprints. This is a bounded static contract, not a callable native API.

## Audit boundary and closed phases

The selected initializer, reset callback, raw visibility/unhide/unpack operations, serializer wrappers and map reader/writer, and TrackingManager append/drain/event-enqueue paths were read through their complete native instruction spans. Capstone was used to check dataflow independently of decompiler expressions. Leaf boundaries without unwind metadata were reviewed separately. Rizin/Ghidra exports were compared with the instruction listings; removed-block/uninitialized-local artifacts in the large serializers were not adopted as semantics.

| Previously open frontier | Closed static phase chain | Remaining boundary |
| --- | --- | --- |
| Default state seeding | Locked configuration bytes → scope-filtered per-asset callback → find/insert → node state `0` or `2`, or no insertion | Complete world bootstrap and participant-manager construction remain open; the no-insert branch does not erase an existing entry |
| State `1` | Existing state `0` → explicit unhide → state `1` → visible predicate true while unlocked predicate remains false | Consumption of `VisibleWhenLocked` and XML action/group expansion remain open |
| Unpack lifecycle | Existing state ≥ `2`, or forced existing state → node erase → absent-state query policy | Higher scope routing has distinct account/context branches; no entitlement bypass or public Lua unpack API inferred |
| Persistence mechanism | Map node GUID/state → typed serializer writer; read mode clears table → GUID find/insert → typed state restoration | Complete save component binding, disk compatibility and a live save/load round trip remain open |
| Changed GUID consumers | Mutation → TrackingManager vectors → GUID string batches → named telemetry events → tracking event queue | Actual delivery, remote acceptance, UI subscribers and scheduling guarantees remain open |

No game, debugger attachment, hook, patch, save write or multiplayer experiment was performed. Extracted XML was re-read and hashed; archive build correspondence to the executable remains unproven.

## Configuration and effective state are separate

The current complete `Locked` property definition, its property defaults, `LockScope` dataset and action templates were re-read. Native field binding is the prior audited `0x22A42C0`: `DefaultLockedState` byte `+0x10`, `Unpackable` byte `+0x11`, `DLCDependency` DWORD `+0x14`, signed scope WORD `+0x18`, and `VisibleWhenLocked` byte `+0x1A`. `DefaultLockedState` has exported default `1`; scope defaults to `Participant`. The current scope sequence remains Account `0`, MetaGame `1`, Participant `2`, GGJ `3`, CrossPlatform `4`.

The complete current asset `5187` was re-read as a concrete account/DLC configuration example. Additional complete current assets explicitly setting `VisibleWhenLocked` were retained in the local research output. These configuration records do not establish which runtime consumer uses that flag. In particular, the initializer below **does not read `+0x1A`**. Equating the flag with automatic insertion of state `1` would exceed the evidence.

The effective table stores DWORD GUID at node `+0x10` and signed DWORD state at node `+0x14`. It is an exception table, not a Boolean cache:

| Stored representation | Raw visible `0xFFF7C0` | Raw unlocked `0xFFEF70` | Audited producer/effect |
| --- | --- | --- | --- |
| No node | true | true | Ordinary unlocked default; erase transition |
| `0` | false | false | Default-locked seed; relock |
| `1` | true | false | Explicit unhide of a lower existing state |
| `2` | true | true | Default-unlocked unpackable seed; existing unlock writer can retain unpackable state |

These are observed producer values and signed comparison thresholds, not a claim that arbitrary negative or larger values are valid gameplay states. Higher-level unlocked/visible queries still apply scope/context policy; the raw table predicate alone is not the final availability decision.

## Default seeding and per-asset reset callbacks

`0xFFF9C0` receives table `RCX`, resolved Locked configuration `RDX` and GUID `R8D`. Its complete control flow is:

1. If configuration byte `+0x10` is nonzero, find or insert the GUID using `0x7DA720`, then write state `0` at `0xFFFA05`.
2. Otherwise, if byte `+0x11` is nonzero, find or insert and write state `2` at `0xFFF9E7`.
3. Otherwise return without inserting or erasing anything.

Thus default-locked wins when both flags are set. Re-running this helper can overwrite an existing node with `0` or `2`. Its ordinary unlocked branch merely leaves the table unchanged: an external reset/clear is needed before it can mean an empty table. This distinction matters when reconstructing initialization versus asset-data changes.

`0x9AF040` takes meta-manager `RCX` and GUID `EDX`, resolves the asset and Locked property via `0x20169E0`, checks scope `1`, and calls `0xFFF9C0` on owner `+0x30`. Null asset/property and other scopes skip it. The paired complete registration/removal routines `0x9AE4B0` / `0x9AE7F0` install/remove that exact callback pointer; the manager constructor `0x9AE370` supplies their owning vtable. This closes the callback's local producer path, without naming an unproved global all-assets initialization phase.

`0x331A20` has the analogous scope `3` guard. `0x331980` performs the same three-way seed rule inline on FirstParty owner's `+0x30`, accepting scope `0` or `4` through `test word [config+0x18],0xFFFB`. The closure callback `0x9F35B0` also implements the seed rule, using captured GUID/configuration and a supplied destination table. Its registration/dispatch lifetime is not reconstructed. Scope acceptance by these seeders must not be copied blindly to every mutation router.

## Unhide, visibility and unpack

The manually reviewed leaf `0xFFF720` receives table `RCX`, GUID `EDX`. It hashes the GUID, checks the full key and rejects absent/sentinel/null results. If the existing signed state is below `1`, it writes `1`; otherwise it returns unchanged. It neither creates a missing entry nor emits a tracking event. This closes the explicit locked-to-visible transition separately from unlocking.

The companion raw visibility leaf `0xFFF7C0` returns Boolean `AL`: absence is true; a found node is true exactly when signed state is at least `1`. The previously audited unlocked reader `0xFFEF70` instead requires signed state greater than `1`, with absence also true. A state `1` entry is therefore a concrete case where visible and unlocked differ.

The native unhide router `0x780430` resolves the asset and Locked property and selects scope/context routes. Its corresponding visibility router `0x7805C0` returns true for missing asset/property, but can reject unsupported scope or context. Account/GGJ, meta and participant branches are distinct; CrossPlatform is not handled by this particular branch chain. Resolved selector callbacks `0x7EE110` and `0x7EE080` obtain a table through `0x75A460`, then call unhide or visibility respectively. The query callback writes `AL` to its captured result pointer. This is static callback dataflow, not proof of scheduler lifetime or exported Lua access.

The unpack entry `0xFFF860` is a jump thunk into protected body `0x6D06ED0`, rather than the following linear bytes. The target receives table `RCX`, GUID `EDX`, force flag `R8B`. It finds the exact GUID and returns if absent. Without force it returns when signed state is below `2`; otherwise it erases the node through `0x402480`. With force it erases any found state. Subsequent raw visibility and unlocked queries return true because the entry is absent. This is a state-removal operation, not a direct write of an invented state `3`.

FirstParty wrapper `0x331A70` resolves Locked and passes force `1`. Higher router `0x780780` preserves incoming `R8B`, but its account/global branch can tail-call the relock helper `0xFFF010` with `R8D=-1`, while its meta branch tail-calls unpack `0xFFF860`. These materially different routes prevent treating the low-level force argument as a universal high-level behavior. Scope selector callbacks and entitlement effects beyond the audited leaf remain qualified.

## Typed restoration and table reset

The FirstParty serialization wrapper `0x31B740` receives owner `RCX` and serializer `RDX`, and uses owner table `+0x30`. Serializer byte `+0x40` selects direction: nonzero clears through `0x22F350` and tail-calls reader `0x102ADD0`; zero tail-calls writer `0x102B710`. Generic wrapper `0xA1FEC0` applies the same clear/read versus write contract to a supplied table.

`0x22F350` frees map nodes, restores sentinel links, zeros the size and reinitializes bucket contents. The read wrapper therefore restores into an emptied table rather than layering incoming entries onto old exceptions. This clear is distinct from the ordinary unlocked-default seeder's no-op branch.

The complete reader and writer both bind `LockState`. Writer `0x102B710` traverses existing nodes, serializes the DWORD GUID from `+0x10`, and passes node state `+0x14` to named scalar helper `0x1032D40` at `0x102BFEE`. Reader `0x102ADD0` reads each GUID, finds/inserts it through `0x7DA720` at `0x102B699`, then passes that node's `+0x14` to the same scalar helper at `0x102B6A8`. The helper calls integer primitive `0x1036480`; in read mode this primitive writes the decoded integer through the supplied pointer (for example `0x103674F`). The state is restored as a typed integer, rather than recomputed from `DefaultLockedState` for every record.

This establishes a serializer-level round trip for GUID/state exceptions and the clear-before-read phase. It does not certify the whole on-disk save format, malformed-save behavior, version migration, multiplayer serialization or the complete outer component schedule. A separate `UnlockData`-named routine at `0x9BD800` was examined but has different local dataflow; its name alone was not used to attach it to this map codec.

## TrackingManager owns the changed-GUID vectors

TrackingManager constructor `0x776980` references the literal `TrackingManager`, registers its `this+8` subobject in global slot RVA `0x62D0908`, and zeroes the relevant vectors. The prior unlock writer loads that registered subobject and subtracts `8` before calling `0x779A70`. Together these establish the concrete owner of that helper's `RCX`.

The append helper retains its earlier bounded behavior: GUID `EDX`, selector `R8B` (`0` unlock, nonzero relock), temporary clear/restore of TLS byte `0x1570`, and context guard. Its vector layout is:

| TrackingManager offset | Meaning |
| --- | --- |
| `+0x168`, `+0x170`, `+0x178` | Unlock GUID DWORD vector begin, used end, capacity end |
| `+0x180`, `+0x188`, `+0x190` | Relock GUID DWORD vector begin, used end, capacity end |
| `+0x120`, `+0x128`, `+0x130` | Later tracking-event record vector begin, used end, capacity end |

Complete drain `0x77A2D0` reads both GUID vectors, formats GUID lists, constructs attribute key `guids`, and submits event names `CUnlockData_Unlock` and `CUnlockData_Relock` through `0x778980`. Its batching threshold compares a character count excluding UTF-8 continuation bytes against `1000`. This is a formatted-text limit, not a limit of 1000 GUIDs. Exhausting a vector resets its used end to begin. A cut-off batch erases the consumed prefix and retains the remainder for later processing.

`0x778980` resolves an event configuration via `0x1CAE90`, builds event-name/payload strings and appends a 64-byte tracking-event record to the `+0x120` queue. It has manager/context guards, including a Boolean bypass argument which this drain passes true. This closes native enqueue, not eventual transmission or service acceptance. Observed callers of the drain include `0x777B30` at `0x777C46` and `0x778E00` at `0x778F26`; their existence is not a fixed-frequency or exactly-once delivery guarantee.

The historical `unlock-state.md` statement that downstream changed-GUID consumers were open is now refined by this owned chapter. The old receipt remains valid for its original append assertions. No UI invalidation, notification subscriber or gameplay success acknowledgement is established by these telemetry events.

## Working rules and next frontiers

New analysis should keep four layers separate: XML defaults, the effective exception table, scope/entitlement query policy, and observed save/multiplayer behavior. A raw true result does not prove a DLC is owned, a Net command is delivered, an account is persisted or a UI subscriber has refreshed.

The most useful remaining bounded audits are the actual `VisibleWhenLocked +0x1A` consumer; complete all-assets/participant bootstrap and reset ownership; entitlement helpers `0x31C9C0` / `0x31C560`; outer save-component binding; selector/job lifetime; and actual UI availability consumers. The telemetry frontier is closed through its local event queue only. These open boundaries should be retained when turning this documentation into a mod implementation or a future runtime experiment.
