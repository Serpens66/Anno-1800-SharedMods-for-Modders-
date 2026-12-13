# Special-product auxiliary counters: reader, flush and meta-storage forwarding

Evidence status: **confirmed bounded static producer/consumer chain**, 2026-12-13. This continues [economy storage lifecycle](economy-storage-lifecycle.md) and its explicitly unresolved auxiliary-map frontier, without replacing that historical receipt. Binary SHA-256: `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Every address is an RVA. The [new receipt](baseline/evidence/economy-auxiliary-consumer-20261213.json) pins current native assertions, configuration hashes and independently captured Rizin/Ghidra outputs. Analyst names describe bounded roles, not recovered public symbols or callable declarations.

## Result and bases

The missing consumer is **0x10F2A70**, reached through callback **0x11189D0**. It obtains the complete economy from `area+0x178`, traverses that economy's `+0x100` hash map, merges signed 32-bit product deltas into a temporary per-GUID tree, then clears the source hash map. Outer **0x10F2420** later forwards nonzero aggregated deltas to meta storage with reason **47**. The counters are pending deltas, rather than a second permanent current-stock map.

Use these distinct bases:

| Base | Verified relationship |
| --- | --- |
| `A` | Area object delivered by the participant area's enumeration. Its WORD `+0x4A` selects session context. |
| `E = *(A+0x178)` | Complete ordinary area economy; its storage subobject is `S=E+0x18`. |
| `H=E+0x100=S+0xE8` | Auxiliary product/delta hash map. `H+8` points to its list sentinel; `H+0x10` is count. |
| `N` | Auxiliary node: key DWORD `+0x10`, delta DWORD `+0x14`, linked-list pointer `+0`. Node size is 0x18. |
| `M` | Complete meta economy; forwarding uses its separate storage subobject `M+0x18`. |
| `T` / `TN` | Temporary aggregate tree / 0x28-byte tree node. Key at `TN+0x1C`, accumulated delta at `TN+0x20`; these offsets do not describe H nodes. |

The earlier configuration chain remains applicable: the process-owned special GUID snapshot selects Meta StorageLevel, !DeltaOnly and !IsAbstract Products. Current full Product schema, Product template/defaults, StorageLevel dataset and complete Money 1010017 / Influence 1010190 assets were read again with matching full-file hashes. Both assets have no BaseAssetGUID. The default Product StorageLevel is Meta; the sampled assets explicitly allow negative balance. This does not bypass the independently established public Influence rejection or imply that XML defines a pending-map flush interval. No new XML field or public enum is invented for native-only state.

## Producer, zero initialization and accumulation

The earlier add/remove writers are `0x10DB9C0` / `0x10DBD70`. Their special-list branch passes `S+0xE8` to **0xDF87B0**, a find-or-insert helper taking RCX map, RDX result pair and R8 pointer to DWORD GUID. Existing keys retain their node and amount. A missing key allocates a 0x18-byte node, copies the key to `N+0x10` at `0xDF88B9` and zeroes `N+0x14` at `0xDF88BC` before linking it. The writers add/subtract the signed amount at that field; no positive-capacity clamp is applied to this pending counter.

The common initializer's mode-2 skip and ordinary capacity route's exclusion of this special list therefore do not mean the requested change disappeared: the separate pending delta is consumed later. This does not make the writer's reported requested amount a guarantee of accepted meta-storage stock change.

## Participant selection and synchronous session traversal

**0x9992D0** first calls two earlier manager helpers, then walks its native vector `[manager+0x30,manager+0x38)` in 16-byte entries. It copies each entry's WORD at +0 into TLS `+0x1574`, calls **0x10F2420** with that entry's meta-economy pointer at +8, and restores the previous WORD only when it was not sentinel `0xA9`. The full population/lifetime of this vector and outer call cadence remain unestablished; a WORD selector must not be relabelled as a human-player index.

`0x10F2420` creates a temporary aggregate tree, clears a separate meta tree at `M+0x1B8`, and zeroes `M+0x1C8`. Its callback capture contains a pointer to T and the complete M pointer. Vtable `0x5147150` slot +0x10 resolves to **0x11189D0**; the thunk dereferences the delivered pointer-to-A, advances the capture by 8 bytes and tail-jumps to `0x10F2A70`. The adjacent capture copier `0x11189E0` copies the two captured pointers; it does not duplicate the aggregate tree itself.

The outer function invokes **0x9B9590** with EDX equal to the selected TLS WORD and R8 pointing to the callback container. This creates a wrapper (vtable `0x50EB5E8`, slot +0x10 -> **0x9F3850**) containing the selector and owned callback. It then invokes the complete manager's virtual slot +0x1A8 with R8B=1.

That virtual target was resolved rather than assuming asynchronous or synchronous behavior from a wrapper name. Constructor **0x35D170** publishes `completeManager+8` through global `0x62B6F80` at `0x35D1AB`. Its final complete-object vtable is `0x50B98F0`; slot +0x1A8 (and the inspected common table `0x50BA170`'s same slot) points to **0x707130**. The caller subtracts 8 from the published pointer before using that complete-object table.

`0x707130` directly loops the 32 pointer slots `[manager+0x48,manager+0x248)` and calls the wrapper immediately within the loop. It is not a job enqueue on this inspected manager path:

- Skip null contexts, type 7 and all types except 4/5.
- When the third parameter is nonzero (this caller passes 1), skip a context whose virtual +8 query with DL=1 returns **0x2BF47**. The public identity/name of that excluded session is unproved here.
- Install the selected context in TLS `+0x1580` and its `+0x18` object in TLS `+0x1568`; invoke wrapper virtual +0x10 at `0x7071E7`.
- After the loop, restore the former valid non-type-7 context and associated pointer. A former null or type-7 value is normalized to null, not restored bit-for-bit.
- A missing wrapper-owned target at +0x38 reaches failure helper `0x38F990` at `0x707250`; it is not an ordinary silent skip. The normal terminal path destroys/clears the owned wrapper target.

Consequently, callback results from this constructor-bound implementation exist before the outer tree iteration. An alternate manager implementation is not certified by the same slot number; the creation and scheduling of the manager itself remain outside this audit.

## Session/participant to area callback

Wrapper **0x9F3850** obtains the current session-facing object through `0x2AF7D0`; a missing object returns without enumeration. Otherwise it copies the owned callback and passes its saved WORD selector to **0x263190**. That helper sign-extends the WORD, resolves the participant-facing object through **0x261BD0**, requires native component discriminator **0x2DB**, and calls **0x10A81A0**. Missing participant/component produces no callback, preserving any unvisited area's pending map.

`0x10A81A0` directly enumerates the pointer vector `[component+0x28,component+0x30)` with stride 8. For each area, it derives/installs that area's session context using the area's WORD +0x4A, then invokes the supplied callback with pointer-to-A at `0x10A837D`. It restores the prior context per iteration and consumes the callback container at exit. A false callback terminates with AL=0; the auxiliary reader returns AL=1, including its missing-E case, so that case does not request early termination. Component and area container construction/destruction are not reconstructed here.

## Actual map reader, aggregation and clear timing

**0x10F2A70** receives RCX pointing to capture `{T*, M*}` and RDX=A. It reads `E=*(A+0x178)` at `0x10F2A9B`. If E is null, return AL=1 without a map access or transfer.

For a present E:

1. Form H at `0x10F2C78`, read H+8 sentinel, walk `sentinel->next` through node +0 until the sentinel. Debug logging before/inside the traversal is optional; the global logging byte does not gate the merge itself.
2. Find/insert T's node by auxiliary GUID `N+0x10`. New TN records have a zero DWORD at +0x20. The tree uses signed comparisons for its DWORD keys; that is an observed internal ordering, not a new permitted GUID namespace.
3. Read delta from `N+0x14` and add it to `TN+0x20` at `0x10F2D62..0x10F2D65`. There is no conversion or amount multiplier here. These are native 32-bit additions; no overflow-safe saturation or unbounded mathematical sum is established.
4. Once all H nodes have been merged, call **0x23E550** with H at `0x10F2F62..0x10F2F65`. This happens even for an empty H (the clear helper's count-zero path returns immediately).
5. The reader then processes the separate `E+0x1A0` vector of eight-byte key/value pairs into `M+0x1B8`, and adds E+0x1C0 into M+0x1C8. Those are different side channels, not a second read of H.

`0x23E550` frees each 0x18-byte auxiliary node, reconnects the retained sentinel's next/previous pointers to itself, writes map count=0 and resets bucket contents to the sentinel. Thus the later outer stock mutation does not consume live H-node pointers: T contains copied GUID/delta scalars. This is a destructive flush, not a read-only UI statistic query.

## Aggregated delta to actual meta-stock mutation

After synchronous enumeration returns, **0x10F2420** walks T. A zero `TN+0x20` skips the stock operation; opposing deltas can cancel while their source maps have already been cleared. For each nonzero delta the call at `0x10F2845` supplies:

| Function-entry parameter of storage slot +0x90 | Observed input |
| --- | --- |
| RCX | `M+0x18` storage subobject |
| RDX | writable actual-change output DWORD on outer stack |
| R8 | temporary source/context descriptor, initially zero |
| R9D | product GUID from TN+0x1C |
| entry RSP+0x28 | signed amount from TN+0x20 |
| entry RSP+0x30 | reason **47** (0x2F) |

Meta constructor `0x10F18C0` binds storage table **0x51483F8**; its slot +0x90 points to the previously audited **0x10F33E0**, which forwards to generic add **0x10E5F60**. Negative amounts take the earlier generic opposite-operation path. Missing product records, capacity clipping and negative-balance rules remain those actual consumers' contracts. The outer flush ignores the actual-change result and does not restore clipped/rejected amounts to H or retain them for retry. The source maps are cleared **before** these stock mutations, including when a later accepted change differs from the requested aggregate.

The outer function frees T after processing it. It also contains independent meta-income/other adjustments after the aggregate loop; these were not used to relabel reason 47 or H as a permanent balance. The caller/reader's normal completion is not a receipt of UI refresh, persistence, network delivery or successful mutation for every product.

## Closed boundary and remaining work

Closed statically for this inspected ordinary-area/meta-manager route: filtered special GUID membership -> zeroed pending record -> add/remove delta -> participant/session/area callback -> per-GUID aggregate -> destructive source clear -> nonzero signed meta add request -> existing generic arithmetic consumer. The callback and virtual targets, selected synchronous iteration, missing-owner/participant/component branches, empty/zero behavior and ignored actual-change output are explicit.

Still open: outer update cadence and every caller/manager implementation; complete participant/area container bootstrap and teardown; all alternate area storage overrides; complete numerical extremes and allocator-failure recovery; game/save/reload/MP behavior; and safe callable/lifetime contracts. These exclusions do not erase the newly established actual reader/flush/forward edge. No game launch, live-state probe, executable call, patch, save write or publication was performed.
