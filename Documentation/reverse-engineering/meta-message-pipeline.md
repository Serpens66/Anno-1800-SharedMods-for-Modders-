# Native message frames, routing context and local consumption

Static audit on 2026-12-13 of `Anno1800.exe`, SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Addresses are RVAs. Analyst names describe bounded roles, not original symbols. The [instruction receipt](baseline/evidence/meta-message-pipeline-20261213.json) retains exact checked bytes. Capstone and targeted Rizin/Ghidra observations were compared; no game process was launched or modified.

## Audited boundary

The audit follows one concrete producer's frame construction, the shared routing-metadata writer, the single-player staging path, the sixteen-slot consumer, frame iteration and selected type-dispatch branches. Full instruction spans of `0x9AADF0`, `0x9AAF10`, `0x2A54B0`, `0x2A55B0`, `0x77FD80`, byte-vector insert/resize helpers `0x95320`/`0x92240`, and the relevant manager-constructor regions were read. The full instruction listing of `0x2A76C0` was inspected for its two-ID dispatch pattern and terminal results; this is not a semantic audit of every receiver it names.

The existing [Lua message-path audit](lua-multiplayer-audit.md) supplies the broader command associations. This audit adds framing, ownership and consumption details. It does not reconstruct the network transport, packet authentication, every manager lifecycle caller, save serialization, all UI subscribers or arbitrary command effects. Indirect scheduler entries and optional diagnostic callbacks remain explicit boundaries. These findings do not establish that an arbitrary command is permitted or succeeds.

## Three objects that must not share an offset map

| Object or view | Relevant fields | Established relationship |
| --- | --- | --- |
| Native meta-message manager | `+0x38` outgoing collector; `+0x40` slot-vector begin | Constructor `0x9AA890` creates collectors and sixteen 16-byte slot records. A slot's collector pointer is at record `+8`. |
| Collector / byte-vector prefix | `+0` begin, `+8` used end, `+0x10` capacity end; `+0x20` target buffer pointer; `+0x28` current frame offset; `+0x2C/+0x2D/+0x2E` routing flags | The inspected constructor points `+0x20` to the collector's own byte-vector prefix. The producer uses that pointer rather than assuming it always aliases the enclosing object. |
| Routing-writer subview | Passed as collector `+0x18`; `+8` buffer pointer; `+0x14/+0x15/+0x16` flags | `0x77FDD4` constructs this view before calling `0x2A55B0`. Its `+0x14` is collector `+0x2C`, not manager `+0x14`. |
| Reader state | `+0` current frame base, `+8` signed 32-bit read offset, `+0x10` end bound, `+0x18/+0x19/+0x1A` routing flags | The iterator builds it locally. Dispatcher and receivers receive a pointer to a pointer to this state. |

These are partial storage contracts on this hash. They are not complete class layouts or permission to access a live pointer. The vector helpers show byte-sized elements: their lengths, insertion ranges and cursor movement are measured in bytes.

## Frame producer and data layout

The concrete unlock request producer `0x77FD80` preserves its incoming `EDX` as a 32-bit GUID payload. It obtains the outgoing collector through the manager global, calculates the current used byte offset, grows the buffer by twelve bytes and writes the two type IDs. It then writes routing metadata, appends the GUID and fills in the total length at the saved frame offset. Buffer growth can relocate the allocation, so it reloads the begin pointer before the final length store.

| Offset from frame base | Width | Meaning in this producer |
| --- | --- | --- |
| `+0` | 32 bits | Total frame size in bytes, including header, enabled routing fields and payload. Written after payload append. |
| `+4` | 32 bits | Family ID `0x031D094C`. |
| `+8` | 32 bits | Operation ID `0xEE68BD54`. |
| `+0xC` onward | Conditional | Routing fields selected by collector flags, then operation-specific payload. |

`0x2A55B0` writes the optional routing fields in this order:

1. If writer `+0x14` is set: two bytes from thread-local storage offset `0x1574`, the participant execution context used by the inspected consumers.
2. If writer `+0x15` is set: four bytes from the current context's virtual ID query, or zero when that context is absent. The native call passes `DL=1`; an inferred decompiler prototype showing a full integer such as `0x1501` is not an argument-type proof.
3. If writer `+0x16` is set: two bytes from current session-context object `+8`, or zero when absent, obtained through TLS offset `0x15A8`.

These flags belong to the collector/reader configuration. They are not an independently discovered three-byte flag header embedded in every frame. In the inspected ordinary outgoing and slot collectors, construction sets all three flags. Under that configuration the concrete unlock frame is 12 + 2 + 4 + 2 + 4 = 24 bytes. This arithmetic describes that producer/configuration; a different collector or operation can have different routing flags or payload length.

The matching unlock receiver reads the same conditional 2/4/2 routing fields before consuming the GUID. It temporarily installs participant/context/session state and applies its own restoration rules. The payload GUID does not itself encode the participant or session. See the [unlock-state audit](unlock-state.md) for scope selection and mutation rather than treating dispatch as completion.

## Local staging is a guarded single-player route

`0x9AADF0` accepts the manager in `RCX`. It checks a separate global at `0x62D08C8` and its adjusted base, then the GameSetup object reached through global `0x62D08B0`. The latter's byte `+0x62` is the multiplayer discriminator corroborated in the [scenario audit](season-and-ecosystem-sandbox.md#scenario-hot-load-gate). A nonzero value returns from this local staging function. This is not a global rejection of native messages in multiplayer; other transport/staging paths are outside this bounded audit.

For the accepted path it reads the signed 16-bit slot index at GameSetup `+0x200`, selects record `slotVectorBegin + index * 16`, loads that record's collector at `+8`, and inserts the outgoing `[begin,end)` bytes at its used end through `0x95320`. After the insertion returns, it resets the outgoing used end to begin. The slot index is an engine-internal index, not an arbitrary participant GUID, and this function supplies no independent bounds check for an externally invented value.

`0x95320` handles zero-length insertion, existing-capacity movement and allocation/growth. Its machine inputs are `RCX` byte-vector object, `RDX` insertion position, `R8` source begin and `R9` source end. The concrete staging call supplies the existing used end as insertion position. Allocation overflow follows a native error path. This storage operation establishes byte transfer; it does not establish a network broadcast or a completed command.

## Slot consumption and participant context

`0x9AAF10` receives the manager in `RCX` and scans slot indices 0 through 15 in ascending order. For each nonempty slot collector:

1. Obtain the slot-to-context mapping through `0x22ED80`. The inspected access selects inline versus indirect mapping storage using its count/capacity discriminator and reads a 16-bit entry for the slot. The complete mapping object's creation and ownership remain outside this audit.
2. Save the current 16-bit participant context from TLS `0x1574`, install the mapped context, and call frame iterator `0x2A54B0` on the slot collector.
3. Resize that collector to zero used bytes through `0x92240`; this clears its used length while retaining storage capacity on the shrink path.
4. Restore the saved participant context **unless it equals `0xA9`**. The sentinel branch deliberately does not perform unconditional restoration. Its broader lifecycle meaning has not been established here.

Sixteen storage slots are not evidence of sixteen active human players. A physical slot index, its mapped participant context and an operation's eventual gameplay target are distinct values. The native routines are often entered indirectly; an empty direct-callers query for the stage/consumer does not prove they are unused.

The separate consumer `0x9AAE70` increments manager counter `+0x68`, selects one of the two collectors at `+0x58/+0x60` using `counter & 1`, iterates and clears it, then continues through `0x2A7220` with a context-dependent input. That double-buffer path is additional manager behavior, not an alias for the sixteen-slot drain. Its downstream semantic payload and scheduling remain unresolved; the catalogue keeps that frontier visible.

## Iteration and recognition are separate from command success

`0x2A54B0` returns immediately for an empty byte-vector. Otherwise it initializes reader offset to twelve and copies the three collector routing flags into reader-state flags. For each frame it can call an optional observer through collector `+0x68`, then invokes dispatcher `0x2A76C0`. After the dispatcher returns it advances from the frame base by the first 32-bit length and resets the reader offset to twelve for the next frame.

The iterator does **not** branch on the dispatcher's `AL` result. The dispatcher loads family at frame `+4`, selects operation at `+8` and calls the matching receiver. A matched branch sets `AL=1`; an unmatched family/operation reaches `0x2A9E30`, clears `AL` and returns. Recognition therefore does not report mutation success, permissions, a nonempty target set or final UI state. Unknown frames are still advanced using their recorded length by this iterator.

The inspected iterator is a consumer of engine-produced frames, not a validated general parser for arbitrary user input. This audit does not establish upstream malformed-frame checks or authorize zero/oversized frame lengths. The optional observer constructs a diagnostic view through `0x2A9E50` and calls its virtual callback; full observer implementations and side effects were not audited.

## Connections to gameplay systems

| Layer | What to preserve when following a command |
| --- | --- |
| Lua overload/alias | Exact receiver, count/type conversion and chosen command branch. |
| Producer | Family/operation IDs, routing flags, field order/width and payload values after conversion. |
| Staging/transport | Which manager/collector and route owns the bytes; local staging is not the multiplayer transport. |
| Context installation | Participant, world/context and session values used by the receiver, including fallback and restoration. |
| Gameplay mutation | Asset scope, selected storage/manager, guards, state write and later consumer. |
| Observation | Requested, recognized, applied, serialized and visible are separate milestones. |

The [unlock](unlock-state.md), [simulation-clock](simulation-clock.md) and [economy-storage](economy-storage.md) audits apply this model to distinct consumers. They retain their own unknowns and evidence scope. Message infrastructure does not supply missing gameplay contracts.

## Provenance and remaining work

The exact executable identity was checked before inspection. Four targeted Rizin/Ghidra exports cover `0x2A54B0`, `0x2A55B0`, `0x9AADF0` and `0x9AAF10`; their raw outputs/manifests remain under ignored outputPath. The instruction receipt pins the independently checked machine anchors. Existing data-level context comes from the earlier Lua and scenario audits; this framing path has no authorable XML setting being inferred from a similarly named schema field.

Still open: actual transport scheduling and cross-client delivery, the slot map's full lifecycle, complete context lookup/restoration consequences, observer callbacks, malformed-input handling before this iterator, downstream effects of the double-buffer path, save/reload and multiplayer observations. No safe native-call signature or patch site is certified by this chapter.
