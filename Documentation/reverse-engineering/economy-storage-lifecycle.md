# Economy storage lifecycle: configuration, initialization and capacity rebuild

Evidence status: **confirmed bounded static dataflow**, 2026-12-13. This extends [economy storage](economy-storage.md), preserving that earlier audit and its receipt. Executable SHA-256: `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Names below are descriptive analyst labels unless an actual configuration string is quoted. The [new byte/data receipt](baseline/evidence/economy-storage-lifecycle-20261213.json) pins current code, configuration inputs and raw Rizin/Ghidra exports. The method follows the Stronghold-style producer → field → mutation → consumer chain; a count of references is not semantic coverage.

## Scope and result

Two earlier frontiers are now closed within explicit local boundaries: Product/CanBeNegative reaches the runtime product record and its serializer; Warehouse capacity configuration reaches the ordinary area's capacity rebuild and final current-amount clamp. Initialization and callbacks are read from native code, with current extracted owning schema/default/template/asset definitions checked. This does not certify every storage implementation, every callback trigger, live gameplay, save/reload or multiplayer behavior. The special-product auxiliary map's later reader remains open despite additional targeted searches.

## Bases and field contracts

`E` denotes the complete economy object, `S=E+0x18` its storage interface, `N` a product hash node, and `R=N+0x18` its value record. Do not mix these origins. The product map header is `E+0x20`; its linked-list sentinel is referenced at `E+0x28`. A warehouse provider component is a different object, denoted `W`, with its owner at `W+0x08`.

| Base | Offset | Meaning proved on the traced path |
| --- | --- | --- |
| Product configuration | `+0x14` | signed 16-bit StorageLevel; dataset Meta=0, Area=1, Building=2 |
| Product configuration | `+0x16` / `+0x1C` / `+0x28` | DeltaOnly / IsAbstract / CanBeNegative Boolean bytes |
| R | `+0x00` / `+0x04` / `+0x08` / `+0x50` | ProductGUID / capacity / current amount / negative-balance gate |
| E | `+0x61..+0x63` | three storage-mode bytes indexed by Product StorageLevel; equivalently S+0x49+index |
| Warehouse configuration | `+0x10` / `+0x14` | WarehouseStorage/StorageMax int32 / StorageType int16 |
| WarehouseUpgrade configuration | `+0x10` | StorageCapacityModifier int32 |
| W | `+0x20` / `+0x68` | last contributed capacity / recomputed sum of upgrade modifiers |
| S | `+0xE8` | auxiliary special-product map; same address as E+0x100, not R or the session object |

These are partial field maps, not complete native structures. Capacity and current amount use integer arithmetic on this path. No conversion to UI tonnes, overflow-safe numerical domain or arbitrary Lua integer contract is inferred.

## CanBeNegative: schema to initializer to later consumer

The current Product schema declares CanBeNegative as Boolean. Product template includes Product without an override. The exported Product defaults specify StorageLevel=Meta but omit CanBeNegative; absence alone is not proof of a byte value. Native Product binder `0x2334B10` supplies the missing implementation link: at `0x2334D3C` it passes `config+0x28`, the literal CanBeNegative at `0x2334D43`, and zero in R9D to Boolean reader `0x77D90`. The same binder pins DeltaOnly at +0x16 and IsAbstract at +0x1C. Money GUID 1010017 and Influence GUID 1010190 explicitly set CanBeNegative=1 in complete owning Product assets, with no BaseAssetGUID. Influence remains rejected by the earlier public AddAmount path; a property value does not remove that independent guard.

Generic product-node find-or-insert `0xD6C440` receives map RCX, output pair RDX and pointer to a GUID in R8. It hashes the four key bytes; an existing key returns its existing node. A missing key allocates a 0x70-byte node, initializes the runtime value record to zero (including capacity +0x04, current +0x08 and Boolean +0x50), initializes its nested containers and links the node. This does not initialize capacity to a positive warehouse value.

Shared initializer `0x10E46D0` takes **E**, not S. It obtains a temporary GUID list through S virtual slot +0x28, then examines each GUID:

1. If its product node already exists, preserve the entire record. This path does not refresh its gate from current configuration.
2. For a missing key, query S virtual slot +0x38 with the GUID. Result AL=2 skips record creation.
3. Otherwise look up the product asset and its Product configuration (`0x2027EE0`), find/insert the node using map E+0x20, and assign its ProductGUID.
4. Read config+0x28 if available; otherwise use zero. Write that byte to R+0x50 at `0x10E487A`.

Mode query `0x10E4D60` returns the byte at S+0x49+Product.StorageLevel; a missing Product yields zero. Common constructor `0x10E28F0` sets E+0x61/+0x62/+0x63 to 1; the ordinary area constructor `0x10DB1E0` changes E+0x61 to 2. Thus the area's Meta products take the initializer's mode-2 skip. This is native mode dispatch, not a meaning inferred solely from the XML enum's numbering.

Observed initializer callers include area constructor `0x10DB1E0` at `0x10DB307`, interface lifecycle helper `0x10E4BF0` at `0x10E4C20`, and meta serialization/lifecycle `0x10F1C20` at `0x10F1CE1` for discriminator 7. The interface helper returns when its map count is nonzero and avoids the shared initialization when the owning asset has Warehouse property `0x31D`. Those guards prevent claiming that every invocation refreshes every existing record. Full lifecycle scheduling and alternate storage subclasses remain outside this contract.

The downstream arithmetic consumers remain the earlier generic add/remove implementations `0x10E5F60` / `0x10E6C00`: they consume R+0x50 while applying their signed-amount/capacity branches. Record serializer `0x11560D0` independently binds R+0 to ProductGUID, R+8 to CurrentAmount, R+4 to MaxAmount, and R+0x50 to **CanBeNegative** (tail jump to Boolean serializer `0x99A40`). It also serializes two internal vectors at +0x10/+0x30. This closes the serializer field binding, not a tested complete save format or a guaranteed reconfiguration policy on load.

## Capacity: Warehouse configuration to rebuild to clamp

Warehouse binder `0x2124490` first obtains inherited/default capacity, enters WarehouseStorage, and passes config+0x10 to integer reader `0x90840` with literal StorageMax (`0x21244F0..0x21244FE`). It also reads StorageType into config+0x14. Its inheritance helper `0x2124780` resolves parent configurations through accessor `0x20285E0`, whose native property discriminator is **0x31D**. Native fallback `0x21241E0` initializes its default integer to zero; default reader `0x21242D0` reads the nested WarehouseStorage/StorageMax. This is Warehouse, not a separate XML property called Storage, and +0x14 is StorageType, not StorageScope.

WarehouseUpgrade binder `0x2124970` reads StorageCapacityModifier into config+0x10. The associated configuration table links its inheritance helper `0x21248E0`, which uses accessor `0x202BAE0` (native property **0x352**) and copies inherited +0x10 or zero. The schema independently declares WarehouseUpgrade/StorageCapacityModifier as Integer. The runtime modifier sum below is therefore additive on this traced path; the word Modifier alone does not establish a percentage.

Ordinary area's complete-object virtual slot +0x28 points to rebuild `0x10DC490`. Its state chain is:

1. Missing area pointer E+0xF8, missing active session context or missing session dispatcher can skip work. The function still returns AL=1; this return is not proof that recalculation ran.
2. Enter the area's session context through `0x25CA40`; preserve the prior context for restoration.
3. Walk the ordinary product map and clear every N+0x1C (R+0x04) capacity at `0x10DC505`.
4. Invoke session component enumeration helper `0x7B6AF0`, discriminator 0x31D, flag 1, with callback vtable `0x51477A8`.
5. After enumeration, walk the same nodes and assign current = signed min(current, capacity), at `0x10DC586..0x10DC594`. This can discard an amount above newly rebuilt capacity. No negative-gate exception appears in this final clamp; lower bounds are not introduced here.
6. Restore prior context and return AL=1.

The callback at table +0x10 is `0x1119080`. It dynamically casts the candidate object through `0x4993774`. On a matching component it resets W+0x20 to zero and calls recompute `0xDDE0C0`; nonmatching candidates are ignored. It returns AL=1 to continue enumeration. The RTTI names are obfuscated (`OES`, `ULD`), so the descriptive provider name comes from this dataflow/configuration connection, not an invented recovered class symbol.

Provider recompute `0xDDE0C0` takes W in RCX:

- Require owner W+8 with flag bit 0 set at owner+0x58, and a valid owner asset/Warehouse configuration; early guards return without the contribution update.
- Optionally query owner component 0x15B. Predicate `0xDDEDA0` consumes its flags DWORD at component+0x10. Suppress capacity when `(flags & 0x28040) != 0`, or when bit 5 is set and Warehouse.StorageType is not 2. StorageType 2 is Warehouse in the current dataset. Individual flag names are unproved.
- Clear W+0x68. Enumerate owner component 0x34E's asset pointer vector; for each asset with property 0x352, add its signed +0x10 StorageCapacityModifier into W+0x68.
- Compute newContribution = 0 if suppressed, otherwise Warehouse.StorageMax + W+0x68. Compute delta = newContribution - W+0x20. A zero delta returns without downstream mutation.
- Enumerate provider storage interface W+0x18 slot +0x28's product GUIDs. For each, obtain owner component 0x30A and call its secondary storage interface slot **+0xB8** with EDX=GUID, R8D=delta.
- After dispatch, write newContribution to W+0x20 at `0xDDE2FA`. The earlier old-zero branch performs additional owner notification; W+0x38 can trigger another message. Full notification receiver behavior is not needed to establish the capacity sum and remains unclaimed.

For the ordinary area receiver, slot +0xB8 resolves to `0x10DC250`. It checks the global special-product list and excludes its members, then calls generic capacity mutation `0x10E94E0`. The route temporarily establishes the participant context derived from its area's associated object and restores the previous context. Generic mutation receives S in RCX, product GUID EDX, signed delta R8D. GUID zero returns; a found node adds delta to N+0x1C, conditionally replaces a negative signed result with zero, and stores the result at `0x10E95BD`. It does not directly clamp current. The enclosing area's final pass supplies that later consumer. Missing-node forwarding and alternate receivers require their own contracts; no overflow-safe saturation is inferred from the machine add/cmovs.

The rebuild's reset of W+0x20 is essential: it turns each provider's later delta into its full current contribution while all product capacities have just been zeroed. Outside that callback, recomputation instead contributes the difference from the stored previous contribution. This is why the provider state, delta writer and final area clamp must be considered together.

## Actual extracted configuration checked

Sources are the current main `data/config/export/main/asset/{assets.xml,templates.xml,properties-toolone.xml,properties.xml,datasets.xml}`, resolved through local.json and hashed in the receipt. Complete owning Product and Warehouse property definitions, WarehouseUpgrade definition, Product and Warehouse templates, Product/Warehouse defaults and StorageLevel/StorageType datasets were read. Both Product assets 1010017/1010190 and Warehouse assets 1010371/100516/100517 were inspected in full; all have no BaseAssetGUID. The Warehouse template supplies WarehouseStorage/StorageMax=100 and StorageType=Warehouse; each sampled Warehouse asset explicitly overrides StorageMax to 0. Property-level default StorageType=Kontor therefore does not override the template's Warehouse value. This demonstrates why configuration layers must be resolved rather than predicting runtime capacity from one schema/default node. No claim is made that these three samples represent every harbour, depot or scenario variant. Archive/native build correspondence remains unestablished beyond the independently recorded hashes.

## Special products: membership closed, later auxiliary consumer open

Meta constructor `0x10F18C0` initializes global list `0x6417080` only when it is null. It enumerates Product property 0x316 assets; a valid Standard configuration and Product configuration are required. It retains StorageLevel=0 (Meta), DeltaOnly=false and IsAbstract=false, then copies Standard.GUID into a process-owned GUID vector. Subsequent constructor calls reuse the existing list. No automatic reindex after asset mutation is proved.

The earlier ordinary-area add/remove functions `0x10DB9C0` / `0x10DBD70` use that membership test to update the separate special-product counter map at S+0xE8 = E+0x100. This audit confirms allocation/teardown around that map and excludes it from the ordinary capacity-delta route. It does **not** close who later reads, flushes or forwards those counters.

In particular, ordinary area update entry `0x10DC610` is a five-byte jump to protected-text RVA `0x6D3BDF0`. Inspection of the actual first reachable body through its return at `0x6D3BF36` shows common update `0x10E32F0` followed by conditional reset of key-zero entries in a different E+0x140 vector of 0x28-byte records. No read of E+0x100 was established there. Common update itself traverses separate action/source state and virtual callbacks. This is a bounded inspected region, not a complete reconstruction of protected text. Nearby apparent +0x100 users `0x10DF290/0x10DF380/0x10DF470` use a session-object base, so they cannot be promoted to readers of this map merely because the displacement matches.

Next useful evidence is an actual reader rooted in the area's +0x100 allocation, including callback/alias and virtual receiver resolution, with a demonstrated later write/flush target. Until found, neither the ordinary current map nor a direct meta-storage transfer may be substituted for that missing edge.

## Reproduction and limits

Capstone/pefile supplied instruction boundaries, exact byte/data assertions and PE unwind ranges; the existing SQLite native index supplied discovery leads only. Targeted `tools/decompile_native.py` Rizin 0.8.1/Ghidra exports were compared with instructions for initialization, insertion, serialization, configuration binding and capacity rebuilding. Raw manifest hashes and target hashes are retained in the receipt; stderr string-recovery warnings do not invalidate observed code but are not silently treated as a clean semantic proof. The protected update's inspected end is an explicit manual span, not the unrelated preceding unwind record.

No executable calls, patches, save writes, live-state probes or game launches were performed. Remaining frontiers: auxiliary-map final consumer; complete producer/trigger scheduling; every storage subclass and missing-node forwarding; names for state flag bits; complete callback/notification semantics; arithmetic extremes; and empirical save/reload/multiplayer behavior. The byte receipt verifies selected anchors, not every semantic statement automatically.
