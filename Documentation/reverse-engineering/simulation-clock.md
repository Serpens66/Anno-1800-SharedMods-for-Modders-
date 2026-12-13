# Pause requests, speed votes and clock settings

This audit follows the native **CPauseManager request-to-clock-setting boundary**: exact Lua/TextSource operation, typed request, mode guards, requester map, pending state, later application and final clock-setting writes. It extends the earlier [Lua message-path audit](lua-multiplayer-audit.md). It does not reconstruct the complete physical clock, every simulation tick, save format, every direct clock setter or every multiplayer transport.

## Identity, methods and scope

All locations are RVAs in PC `Anno1800.exe`, SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, independently rehashed on 2026-12-13. The earlier startup audit records build `18.4.1412158.165275`. The preferred image base is `0x140000000`; actual process addresses require the loaded base under ASLR.

The investigation used PE exception ranges and Capstone 5.0.7 instruction decoding, the existing raw call/reference index, and targeted Rizin 0.8.1 with the matching Ghidra/Sleigh decompiler. Pseudocode was compared with instructions and specific callers. Native diagnostics identify `rdgs::CPauseManager::RequestGameSpeed`, `UpdateSpeedRequestMap` and `UpdateGameSpeed`; remaining names below are analyst descriptions. The [instruction receipt](baseline/evidence/simulation-clock-20261213.json) preserves exact checks and current source hashes. No native game call, patch, debugger attachment, new game/save or multiplayer test was executed.

The closed static boundary includes the named pause-manager commands and the immediate manager/clock setters they reach. Full clock advancement/smoothing, every replay/cheat alternative entry, participant-name lifetime and save persistence are explicitly open. A confirmed local dataflow is not a complete safe callable ABI.

## The complete handoff within this boundary

| Stage | Native location | What crosses the boundary |
| --- | --- | --- |
| Lua check | `0x18490A0` for `SetPaused` and corresponding wrappers | Zero explicit Lua arguments; bad count follows the overload-error path. Lua return count zero is not operation success. |
| Expression dispatch | `0x18492D0` | Exact case-sensitive operation CRC32, token bounds, and zero arguments for the selected operation. |
| Named request helper | `0x752F80` through `0x753220` | Requester string, internal state, request-override byte and allow-multiplayer byte. |
| Sender | first instruction at `0xB77DF0` -> `0x6A40B80` | Typed frame family `4BA2745B`, operation `3EEE7B14`, followed by string, 32-bit state and two bytes. |
| Receiver | `0x1509930` | Decodes the same payload and forwards it under restored message context; absent pause-manager global skips the operation. |
| Request processing | `0x752A30` | Applies multiplayer guard/normalization; builds a candidate request map and conditionally writes pending state. |
| Map policy | `0x7538F0` | Single-player request or multiplayer requester-name votes, with explicit reset behavior when crossing a pause boundary. |
| Later commit | `0x753340` | Compares pending and current state, updates remembered nonpause state, commits current and invokes clock-setting consumer. |
| Clock setting | `0x7540F0` | Sets factor and pause-related fields; state-dependent subsidiary effects remain distinct. |

A successful Lua dispatch therefore does not establish that the receiver ran, that its guard accepted the request, that the vote map selected a pending state, or that a later update applied that state.

The sender lies in the executable's protected code. Its linear reconstruction includes opaque/dead-looking bytes after some serializer calls. The exact entry thunk, header stores and receiver's field reads support the typed association; they do not prove every line of protected pseudocode or authorize invoking its inferred prototype. The independent receiver is essential evidence for payload order.

## Internal states and named requests

The state values below are derived from helper immediates, dispatcher branches and the final clock-setting switch. They are **internal native values**, not ToolOne dataset IDs, factors or duration arguments.

| State | Role within this audit | Final setting when applied |
| --- | --- | --- |
| `0` | Played / normal | Normal factor global, whose inspected file value is `1.0`. |
| `1` | Paused | Manager pause marker plus a subordinate pause path; distinct from the second pause state's clock switch. |
| `2` | Second native pause state, with clock-pause semantics | Clock `+0x100` pause byte and pause-timestamp bookkeeping. The named menu helper actually requests state 1 with a different allow-multiplayer flag; the label does not prove that helper emits state 2. |
| `3` | FastForward | Fast factor global, inspected file value `2.0`. |
| `4` | TripleFastForward | Fastest factor global, inspected file value `5.0`; its name does not mean a multiplier of three. |
| `5` | Slowdown | Mutable slowdown factor initialized from the feature asset; inspected asset supplies `0.5`. |

The generic factor setter clamps the selected float to `[0.1, 5.0]`. This is independent of the authoring schema's `[0, 1]` restriction for `SlowdownSpeed`. The observed globals are not all immutable constants: the slowdown global has a verified runtime writer.

| TextSource alias | CRC32 | Helper entry | State argument | Fourth flag | Fifth flag |
| --- | --- | --- | --- | --- | --- |
| `Paused` | `411D4BAD` | `0x752F80` | `1` | `1` | `1` |
| `PausedInMenu` | `1A6E7A47` | `0x752FF0` | `1` | `1` | `0` |
| `Continued` | `0C53E400` | `0x753060` | Manager `+0x3C` | `1` | `1` |
| `Played` | `6B61CA02` | `0x7530D0` | `0` | `0` | `1` |
| `FastForward` | `3F2BA410` | `0x753140` | `3` | `0` | `1` |
| `TripleFastForward` | `06013009` | `0x7531B0` | `4` | `0` | `1` |
| `Slowdown` | `7D76C3AA` | `0x753220` | `5` | `0` | `1` |

These aliases omit the Lua accessor prefix, for example `SetPaused` -> `Paused`. Dispatcher `Toggle` examines current state: current 1 or 2 chooses Continued; otherwise it chooses Paused. `GetIsPaused` derives its result from the **current state** 1 or 2, rather than treating an arbitrary nonzero speed or manager byte as paused.

`IncreaseGameSpeed` enters `0x7529F0`, which returns immediately in multiplayer. Its inspected single-player transitions are slow 5 -> normal 0 -> fast 3 -> fastest 4, with no transition from fastest or paused states. `DecreaseGameSpeed` chooses the inverse branches for normal/fast/fastest in this dispatcher; it does not mean decrementing the integer enum. Command names and numeric order are different contracts.

## Request parameters and their transformations

At `RequestGameSpeed` entry `0x752A30`, the observed Windows x64 locations are:

| Input | Location at entry | Interpretation and use |
| --- | --- | --- |
| Manager | `RCX` | Pause-manager origin for the offsets below. |
| Requester | `RDX` | Narrow-string object used as the name key; it is not an asset GUID, participant index or pointer to a serialized message. |
| Requested state | `R8D` | 32-bit internal state. Multiplayer can replace 3/4/5 with zero before the map consumer. |
| Override | `R9B` | Nonzero permits pending-state update despite a map that is empty or not unanimous for the requested value. This descriptive name records the branch, not an original symbol. |
| Allow multiplayer | `[entry RSP + 0x28]` | A false byte causes early return when native GameSetup multiplayer byte `+0x62` is set. |

The fifth location is an **entry** stack offset. Inside the large prologue it appears at `[RBP+0x220]`; using that offset at a caller would be wrong. The wire receiver stores its second decoded flag at outgoing `[RSP+0x20]` before the call, which becomes the fifth entry argument.

The allow-multiplayer guard runs before speed normalization and map work. This explains a concrete distinction: the menu helper's fifth byte is false while the normal pause helper's is true. Both can reach the same typed transport, yet one is rejected under the ordinary multiplayer mode test. A static synchronized-message classification alone does not establish the command's effect.

When multiplayer is active, requested fast, fastest and slow states 3/4/5 are normalized to normal 0. Other states are not certified arbitrary inputs: they can reach default native branches without providing a meaningful supported operation. No live multiplayer result is inferred from this static policy.

## Request map and consensus

`UpdateSpeedRequestMap` at `0x7538F0` receives manager in RCX, requester in RDX, output map in R8 and normalized state in R9D. In single-player it inserts or updates the request directly. In multiplayer it reads setup entries in a vector whose element stride is `0xB0`, resolves their names, and carries prior map values into the output. The name-resolution and membership lifecycle remain a separate audit frontier; a name key is not proof of one request per participant or one entry per Coop corporation.

The map update has two policies:

- When the currently applied state is 1 or 2 and the new requested state is not 1, it writes the new state to every output entry.
- When the current state is outside 1/2 and the new request is state 1, it likewise writes every output entry.
- Other cases update only the matching requester entry. A missing requester can leave no matching update.

Back in `RequestGameSpeed`, a cumulative comparison checks a nonempty map for every value equal to the normalized request. Manager pending state `+0x34` changes if that check succeeds **or** the fourth flag is nonzero. The output map is then copied into manager map `+0x40`.

This is not a majority vote, min/max selection or a claim that the first entry wins. State changes can update all map values, and the explicit override flag can bypass unanimity. Do not model this as a generic multiplayer voting API without the state/flag context.

`0x753290` looks up the locally obtained requester string in the manager map and returns zero when absent. A zero result is therefore ambiguous between a stored normal vote and no matching entry.

## Pending, current and remembered state

| Manager offset | Verified role | Important distinction |
| --- | --- | --- |
| `+0x30` | Byte written as part of the state-1/state-2 pause-setting paths | Not the predicate used by the inspected `GetIsPaused`; its full reset lifecycle is not established here. |
| `+0x34` | Requested/pending internal state | A request can change this before any current-state or clock-setting change. |
| `+0x38` | Currently applied internal state | Used by pause query, stepper, map policy and commit comparison. |
| `+0x3C` | Remembered nonpause speed | Continued uses this value; no universal initial value is inferred. |
| `+0x40` | Native map header, requester name -> state | Partial layout only; a node's state at `+0x40` is relative to that node, not to the manager. |

`UpdateGameSpeed` at `0x753340` returns without transition work when pending and current match. On a change, it preserves the new nonpause state in `+0x3C`, or the old nonpause state when entering pause. It then writes the selected state into `+0x38` and calls `0x7540F0` with the state in EDX.

The current Ghidra pseudocode illustrates a signature-recovery limit: the commit routine prints its call to the final setter with only the manager argument, while instructions preserve the selected state in EDX at `0x75362C` and call at `0x753632`. The setter immediately saves EDX. The machine contract therefore has both inputs even where the pseudocode call omits one.

The raw index identifies a caller in the outer update region `0xE39C0`. This establishes a separate update consumer rather than an immediate call from `RequestGameSpeed`; complete scheduler cadence, every conditional main-loop path and cross-thread ownership have not been independently closed. Immediate Lua read-after-write must therefore not be treated as proof of the applied clock state.

Reset routine `0x753660` clears pending/current to zero and clears the request map before its inlined clock-setting reset. It is not proof that every save/session transition invokes that reset, and it does not justify inventing a default for remembered state `+0x3C`.

## Clock-setting consumers and XML provenance

`ApplyGameSpeed` at `0x7540F0` first clears a previously active clock pause byte and updates related timestamps/counters. It sets the default scalar factor, then handles the new internal state. Clock global `0x62B6F68` is initialized by constructor `0x720B00`. Within that clock object:

- `+0x88` is the float scalar written for normal/fast/fastest/slow settings.
- `+0x100` is the clock pause switch used by the inspected state-2 path, with timestamp storage at `+0xF0/+0xF8`.
- State 1 takes a distinct subordinate-pause consumer path; a factor of zero is not how both pauses are represented.

The constructor's feature lookup is explicit GUID 140416 (`0x22480`). The asset is `GameSpeedFeature`, has no BaseAssetGUID, and uses the template combining Standard and GameSpeedFeature. The complete property schema defines seven Asset-typed icon/infotip references plus Float `SlowdownSpeed`, Min 0, Max 1. Exported defaults supply the seven zero icon/text references and no explicit slowdown value; the actual asset explicitly supplies `SlowdownSpeed=0.5`. No implicit float default is invented.

The native property binder at `0x763ADF0` associates the exact string `SlowdownSpeed` with config `+0x2C` and float reader `0x90960`. Clock constructor `0x720B00` resolves the feature, reads config `+0x2C` and stores it in mutable module global `0x5E5FED8`. The slow state later reads that global and clamps it before writing clock `+0x88`. This is a startup-cached configuration value, not evidence that editing the XML while a clock exists updates every live factor.

The inspected file values at the neighboring factor globals are normal `0x5E5FEDC=1.0`, fast `0x5E5FEE0=2.0`, fastest `0x5E5FEE4=5.0`. Slow global `0x5E5FED8` starts at 0.5 in the file and also has the verified configuration writer above. The source receipt pins assets, schema, templates, defaults and datasets. The archive/executable release pairing has not independently been proved.

Other paths can write clock `+0x88`, including the GameClock TextSource region `0xF9CCD0` at `0xF9D52D`. Reset is another writer. This audit therefore does not equate every clock-factor change with a PauseManager state transition. Physical timer integration, smoothing and direct clock-setter semantics remain open.

## What the evidence permits and what remains open

This audit supports the named request arguments, enum-to-setting mapping, mode guards, map policy and pending/current/remembered-state distinctions. It provides concrete producers, transformations and consumers for those fields, with alternative/error paths inside the stated boundary.

The following are not established: safe in-process invocation signatures, all protected sender instruction behavior, a complete manager/clock structure or read/write permission, every requester/Coop identity case, replay/cheat alternative message producers, physical tick integration, save reload and multiplayer acceptance. Known alternate native callers of RequestGameSpeed include `0x34C880`, `0x14F1B20` and a separate receiver `0x1509C00`; the latter decodes requester/two flags and sources state from the manager's remembered `+0x3C`. Their caller-specific eligibility and full lifecycle remain explicit frontiers.

For a future diagnosis, record the operation and requester, raw and normalized state, both flags, current/pending/remembered values, relevant map contents, mode byte, commit event and final clock fields. Distinguish frame submission from manager acceptance and clock application. Preserve unknown requester values rather than filtering them through a guessed participant-ID range. No hook or implementation change follows from this static documentation alone.
