# Unlock state: arguments, scope and native storage

This static audit extends the earlier [Lua message-path audit](lua-multiplayer-audit.md). It follows an asset GUID from the Lua/TextSource interface through direct or queued dispatch, scope selection, an initialized global lock table, mutation and the matching reader. It also resolves two scoped callback targets. It does not reconstruct every game consumer of unlocking, the whole entitlement provider or save persistence.

The inspected `Anno1800.exe` has SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, matching the earlier recorded PC build `18.4.1412158.165275`. All addresses below are RVAs. Names are analyst descriptions, not recovered source symbols. Evidence was collected on 2026-12-13 with pefile, Capstone, the populated native index, Rizin 0.8.1 and its Ghidra/Sleigh decompiler. [The receipt](baseline/evidence/unlock-state-20261213.json) retains 45 instruction assertions and source hashes.

## Audited boundary and remaining frontiers

The bounded chain is closed for the argument conversions and branch selection described here, the observed global-table state transitions, the raw lookup predicate and the two resolved mutation callbacks. Full instruction spans of the principal dispatchers/writers/readers were inspected, including missing assets, missing properties, duplicate state, null manager and invalid conversion paths. Direct calls were compared with Capstone and targeted `pdr`/`pdg` output. This supports a static explanation, not a native patch or a completed all-scope compatibility audit.

The entitlement/policy helpers `0x31C9C0` and `0x31C560`, default-state seeding, participant-manager creation, thread-job scheduling, persistence and downstream UI/event subscribers remain frontiers. Their calls and local effects are recorded without inventing their full contracts. No game, debugger attachment, hook, save-load or new multiplayer test was run.

## XML definitions and effective defaults

The complete `Locked` property schema declares these fields:

| Field | Declared type / default | Native configuration storage |
| --- | --- | --- |
| `DefaultLockedState` | Boolean; exported property default `1` | byte `+0x10` |
| `Unpackable` | Boolean; schema describes additional player interaction | byte `+0x11` |
| `DLCDependency` | Asset requiring `UplayProduct`; default `0` | 32-bit value `+0x14` |
| `Scope` | Choice, dataset `LockScope`; default `Participant` | signed 16-bit enum `+0x18` |
| `VisibleWhenLocked` | Boolean | byte `+0x1A` |

The named serializer at `0x22A42C0` binds these offsets using the actual field strings. Its scope conversion compares the selected string against a five-entry runtime name table and stores its index. The current dataset gives `Account=0`, `MetaGame=1`, `Participant=2`, `GGJ=3`, `CrossPlatform=4`. This association was checked rather than inferred from the numeric size of the enum.

Defaults are property/template/asset dependent. The `OrnamentalBuilding` template includes `Locked`; the complete inspected asset `5187`, CDLC09 TowerSquare Big, explicitly sets `DLCDependency=24965` and `Scope=Account`, and has no `BaseAssetGUID`. The related `5191`, `5194` and `5199` records provide the same account-scope example in the inspected source group. These are configuration examples, not evidence that executing an unlock bypasses a DLC entitlement or changes every client's persistent account.

`ActionUnlockAsset` distinguishes `UnlockAssets`, `UnhideAssets`, `UnlockGroups` and `UnhideGroups`. Its asset vectors name an `Asset` reference and declare `NeededProperty=Locked;AssetPool`. `ActionLockAsset` has a `LockAssets` vector. `ConditionUnlocked` references `UnlockNeeded`; `ConditionUnlockList` has a vector plus `RangeOperator`. Their templates, owning property definitions and defaults were read. This audit does not trace those XML actions' whole group/pool expansion path and does not flatten unhide into unlock. The schema distinction alone does not establish the entire runtime state enum.

## Lua argument and TextSource dispatch

The Lua `SetUnlockNet` wrapper at `0x11F4CF0` computes argument count from the Lua stack and requires exactly one argument. At `0x11F4D30` it requires exact Lua integer tag `0x13`, then reads the low 32-bit integer at `0x11F4D35`. Invalid arity/type takes the overload/error path through `0x40871A0` and `0x4087F90`. The analogous `SetRelockNet` wrapper at `0x11F4DF0` follows the same shape. An accepted wrapper returns zero Lua values; this is not confirmation that a later mutation completed.

The wrapper constructs an expression through generated helper code, the shared TextSource front end and resolver. The actual operation dispatcher starts at `0x11F4ED0`. It checks a case-sensitive alias CRC, one expression argument, argument evaluation and conversion success before choosing a branch:

| Alias | CRC32 | Eligible branch |
| --- | --- | --- |
| `UnlockNet` | `A94ACE92` | `0x11F4FFD` calls message writer `0x77FD80` |
| `RelockNet` | `9041BF0D` | inline writer starting at `0x11F5058` |
| `Unlock` | `6D48B5D9` | `0x11F5179` calls `0x77FAF0` with `R8D=0` |
| `Relock` | `079DB470` | `0x11F5201` calls `0x780250` |
| `IsUnlocked` | `D5541824` | `0x11F4F95` calls `0x77FE20` with `R8B=0`, `R9B=0` |

The TextSource conversion is a separate interface contract from the exact Lua integer-tag check. A parallel metadata signature does not establish identical accepted inputs. Failed dispatch/conversion clears the result status; a successful setter branch advances expression evaluation, not a public state-completion result.

The native GUID domain is a 32-bit asset identifier. It is not a live object ID, participant number, session number or an offset into the native table.

## Direct mutation and queued mutation

`0x77FD80` writes header pair `031D094C / EE68BD54`, then serializes a four-byte GUID. The RelockNet inline writer uses `031D094C / 262F73BB` and the same GUID-width payload. Both append to the meta-message collector; neither directly updates the lock table at that point.

The matching receivers are `0x152EEF0` and `0x152F150`. After their context setup, each advances the payload cursor by four bytes and reads the GUID into `EDX`. Unlock calls `0x77FAF0` with `R8D=0` at `0x152F09E`; relock calls `0x780250` at `0x152F2FB`. The message context supplies the target scope. There is no second participant argument in these command payloads.

Direct and Net variants therefore converge on the same mutation routing, at different times and entry contexts. Message framing/submission is not proof of acceptance or visible effect for every target. Existing multiplayer observations remain qualified in the earlier audit; this pass did not repeat them.

The direct routing functions also have a thread-owner guard before their ordinary state work. When the inspected guard is active and the owner-thread identifier differs from the current thread, unlock copies the GUID and its incoming auxiliary `R8D` to job helper `0x7CDEC0`; relock copies the GUID to `0x7CE140`. These are local ownership handoffs. Their existence is not the multiplayer broadcast provided by the explicit Net message path. Job execution, cancellation and queue lifetime were not reconstructed here.

## Scope routing and callbacks

The router resolves the target asset and its `Locked` configuration; missing asset or property returns without the ordinary mutation. It reads `Scope` using sign extension from `+0x18`.

| Scope | Unlock route in `0x77FAF0` | Relock route in `0x780250` |
| --- | --- | --- |
| Account `0` | Uses current-context selector when available; otherwise account/global table path | Same broad context/global split |
| MetaGame `1` | Global manager's table at owner `+0x30` | Same table family |
| Participant `2` | Participant-object lookup and callback helper `0x9BE2C0` | Participant callback counterpart through the same helper |
| GGJ `3` | Shares the Account-style branch | Shares the Account-style branch |
| CrossPlatform `4` | Calls extra helper `0x2FB600`, then continues into the Account-style branch | Not selected by this function's scope switch |

The high-level query's scope switch likewise has no `4` case after its preceding policy gates. This asymmetry is a fact about these three inspected entry points. It does not establish a defect or that CrossPlatform state has no other native API.

The scope/context selector read from TLS offset `0x1574` is 16-bit, with `0xFFFF` as the no-context sentinel used here. Its semantic domain is not established by its size or by the dataset's scope values; do not substitute a participant or session number without inspecting the caller/context contract. Manager globals are often stored as secondary-interface pointers, and these paths subtract eight before reaching the owner. The owner's `+0x30` table is a different origin from a table node's own offsets.

Two callback targets were resolved from the actual vtable data and independently disassembled:

| Closure vtable / slot | Target | Captured / forwarded values |
| --- | --- | --- |
| `0x50CE488`, slot `+0x10` | `0x7EE290` | GUID at closure `+8`; 16-bit selector read through `R8`; manager resolved through `0x75A460`; calls `0xFFE400` |
| `0x50CE418`, slot `+0x10` | `0x7EE180` | Corresponding GUID/selector mapping; calls `0xFFF010` |

Both callbacks return `AL=1` even if manager lookup was null and no writer ran. Their Boolean controls callback continuation rather than certifying an unlock/relock effect. The participant callback helper separately checks asset/property, a non-sentinel context selector, and participant-object availability before invoking its callback. The complete context walker and all query callbacks remain outside this audit.

## Global lock-map representation and terminal state

The global table is a GUID-keyed hash/list, not a bitset indexed by GUID. The writer and reader hash the four bytes of the GUID using the observed constants `CBF29CE484222325` and `100000001B3`, combine the hash with the map's mask at `+0x30`, and select a 16-byte bucket pair through the array at `+0x18`. The map's `+8` value is the sentinel node. Each matching node has GUID key at `+0x10` and a signed 32-bit state at `+0x14`.

The exact lookup helper at `0xFFEF70` is absent from the PE exception-range index. It was independently decoded from its entry through its two return paths ending by `0xFFF006`. It compares the full GUID, not merely the hash, and returns **AL** true when no node is found or the node's signed state is greater than one. A found state `0` or `1` returns false. The rest of `RAX` is unspecified; the decompiler's apparent `undefined8` return is not an eight-byte Boolean contract.

| Operation | Before | State mutation | Following raw-table predicate |
| --- | --- | --- | --- |
| Unlock `0xFFE400` | No entry | No mutation | true |
| Unlock | Existing signed state `>=2` | Early return, no mutation | true |
| Unlock | Existing state `<2`, `Unpackable!=0` | Writes state `2` at `0xFFEAF1` | true |
| Unlock | Existing state `<2`, ordinary asset | Erases the node through `0x402480` | true because absent |
| Relock `0xFFF010` | Existing signed state `<=0` | Early return | false |
| Relock | Missing entry or existing positive state | Finds/inserts through `0x7DA720`, then writes `0` at `0xFFF328` | false |

This explains why absence has a meaning and why writing an assumed Boolean into `node+0x14` would be incorrect. It also explains why repeated commands can skip change callbacks after their duplicate-state guards. The table does not establish every value's original enum name: in particular, state `1`'s complete visible/hidden lifecycle was not audited. Initial population from `DefaultLockedState`/`VisibleWhenLocked` and later unpack interaction remain separate research tasks.

## Later consumers and observable consequences

After a real global-table transition, the writers may call `0x779A70`. With a matching context guard and manager available, that helper appends GUID32 to one of two vectors: `R8B=0` uses the vector beginning at manager `+0x168`, `R8B!=0` uses `+0x180`. The observed call sites pass false after unlock and true after relock. It temporarily clears TLS byte `0x1570` and restores it before return. Vector growth, event consumers and later UI refresh are different from the immediate table mutation; the downstream drain is not closed here.

The unlock writer also has an optional notification path. Its asset/property and manager guards are separate from the state write, including a building-related suppression check before submission. A missing notification does not prove that the unlock failed. The complete notification matching/visibility contract is not established by this pass.

Both writers obtain a callback list, then invoke its registered callables with a payload containing GUID32 followed by the supplied 16-bit selector. These calls occur after mutation. No-entry/duplicate early-return branches do not reach the same callback path. Callback subscribers, callback ownership/lifetime and their full downstream side effects remain unresolved, so this is not a proof of persistence or a particular construction-menu refresh.

## High-level query is broader than a raw-table read

`0x77FE20` takes target GUID in `EDX` plus two byte flags in `R8B` and `R9B`. The public TextSource `IsUnlocked` branch supplies zero for both. The first flag changes current-context policy checks and is forwarded through the scoped query path; the second is passed to the participant/query callback. Their complete public names and all valid calling contexts remain unknown.

Before some scope-specific queries, the function calls the separate integer mapping at `0x31C9C0` and policy helper `0x31C560`. Missing asset/configuration still traverses this policy path rather than unconditionally returning the raw map's default true. The policy helper can call an external interface after checking its manager state. This is a material frontier: global table state alone cannot establish entitlement, purchase availability or the result returned by every `GetIsUnlocked` call.

## Provenance and reuse

The receipt fingerprints the current `assets.xml`, `templates.xml`, `properties-toolone.xml`, `properties.xml` and `datasets.xml`. Structural anchors are `//Property[Name='Locked']`, `//DataSet[Name='LockScope']`, templates `OrnamentalBuilding`, `ActionUnlockAsset`, `ActionLockAsset`, `ConditionUnlocked`, and the GUID-bearing complete asset `5187`. The extracted archive's release identity has not been independently matched to the executable.

Local raw evidence includes Capstone instruction dumps, range/query packets, extracted owning definitions, and the Rizin manifests recorded in the receipt. They stay in ignored output storage; this chapter is the reusable explanation. The initial interior discovery address `0x11F4E60` was rejected as a function entry for semantic use; the actual inspected dispatcher begins at `0x11F4ED0`. A successful decompiler export does not independently validate a selected entry.

Before using this material for a mod, close the feature's remaining context/entitlement/lifetime and downstream-consumer requirements on the actual build. The bounded contracts above explain the observed paths; they do not supply a callable C++ API, a safe memory-write permission or a multiplayer acceptance result.
