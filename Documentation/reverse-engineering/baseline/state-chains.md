# Native parameter and state chains

This register joins the [game-system dossiers](game-systems.md) to explicit producer, transformation, consumer and state boundaries. Machine-readable phases, RVAs, resolved details and open frontiers live in [contracts.json](contracts.json), queryable with `python tools/native_contracts.py chain TEXT`. Read the full linked chapter before using a contract.

`closed-static` means that the named local control/data relation was traced in the pinned binary. Excluded lifecycle, alternate classes and runtime effects remain excluded even when a row is closed. `partial-static` retains an unresolved stage within the wider named chain. Neither status certifies callable ABI safety or live-memory mutation.

| Chain | Local result | Remaining boundary | Source |
| --- | --- | --- | --- |
| Timer to frame delta | Counter/frequency -> seconds -> milliseconds -> two float32 factors or fixed divisor -> signed64 candidate -> accepted boundary clamp. | Other writers, failure handling and history averaging. | [Clock](../game-clock-integration.md) |
| Fixed step to time query | Decision code -> guarded 100 ms commit; context time or next global boundary. | Full scheduler/world effects and context time initialization. | [Clock](../game-clock-integration.md) |
| Direct speed level | Expression -> level 0..5 -> factor table/clamp -> write and classifier. | Network authority and alternate writers; distinct PauseManager enum. | [Clock](../game-clock-integration.md) |
| Negative storage gate | Product field -> config +0x28 -> new record +0x50 -> mutation/serializer. | Existing records preserved; full lifecycle/save orchestration. | [Storage](../economy-storage-lifecycle.md) |
| Capacity rebuild | Warehouse/upgrade config -> provider contribution -> capacity delta -> final current clamp. | Alternate receivers and whole object lifetime. | [Storage](../economy-storage-lifecycle.md) |
| Special auxiliary storage | Pending delta -> synchronous scoped traversal -> aggregate -> destructive clear -> meta add with reason 47. | Outer cadence, alternate implementations and runtime acceptance; selected reader/flush/forward chain is closed-static. | [Auxiliary consumer](../economy-auxiliary-consumer.md) |
| Default unlock seed | Concrete owners/selector creation -> scoped per-asset callback -> seed; actual VisibleWhenLocked list consumers identified. | Complete initial event/world ordering remains partial. | [Unlock bootstrap](../unlock-bootstrap-persistence.md) |
| Unhide and unpack | Existing state <1 ->1; visibility >=1 versus unlocked >1; guarded erase to absence. | High-level policy and cross-scope behavior. | [Unlock](../unlock-lifecycle.md) |
| Typed lock restoration | Concrete Meta/FirstParty tables and participant UnlockData/Data selector records -> selected map -> typed codec. | Outer component/disk/version envelope, selector-vector reset and empirical reload remain partial. | [Unlock persistence](../unlock-bootstrap-persistence.md) |
| Telemetry drain | TrackingManager vectors -> formatted GUID events -> enqueue -> used-end clear. | Scheduler, transport delivery and UI effects. | [Unlock](../unlock-lifecycle.md) |
| Fresh trigger registration | Exact keys and creator indices -> selected concrete update/evaluator -> snapshot/action gates; common serialization. | Other creators/subclasses, full scheduler/action effects, active XML restart and graph/save restoration remain partial. | [Trigger runtime](../trigger-runtime-lifecycle.md) |

Historical function conclusions remain readable. Later `followups` carry their own pinned chapter and reason; for example, the unlock change-list producer now has an explicit telemetry owner/consumer correction. Verification rejects missing phase dossiers, unbounded completion labels and unpinned follow-up sources. Integrity tests verify evidence identity, not game behavior.

The [frontier continuation receipt](validation-frontiers-20261213.json) records the further audit of the four formerly partial chains. The catalogue now holds **235 functions, 164 fields and 182 typed relationships**, with **8 closed-static and 3 partial-static chains**. A local closure does not certify its excluded scheduler or runtime lifetime.

Each refined chain retains its prior status, boundary, phases and frontiers under `history`, tied to the previous catalogue fingerprint and pinned original chapter. Current conclusions point to the newer audit. Function follow-ups correct the inferred trigger ordinal without erasing its earlier evidence.

## Platform continuation and context-count correction

The [new platform map](platform-overview.md) covers the broader engine/scripting foundation. Current catalogue totals are 323 functions, 211 fields and 251 relationships, with the same 8 closed-static/3 partial-static chains and 36 separately qualified access entries. The object audit independently bounds context index to 0..63: the inspected traversal covers **64 pointer slots**, not the earlier stated 32. The storage chain's current phase wording/source and history retain this correction without changing its synchronous/flush conclusion or rewriting the old receipt. Read [the precise correction](../object-component-foundations.md#correction-the-inspected-session-pointer-table-has-64-slots).
