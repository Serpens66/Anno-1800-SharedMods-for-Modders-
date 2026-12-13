# Economy storage: AddAmount from Lua to native records

This audit follows the area and meta-economy `AddAmount` commands through overload conversion, four message variants, receiver context, the storage interface and bounded add/remove mutations. It extends the earlier [native Lua multiplayer classification](lua-multiplayer-audit.md); that classification identified message routes, while this chapter examines the arguments and storage consumers. The [baseline](baseline/README.md) provides queries and evidence rules.

## Identity and audit boundary

The installed PC executable was independently hashed on 2026-12-13: SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Every address below is an RVA. The preferred image base is `0x140000000`; live ASLR addresses need the actual loaded base. Descriptive function names are analyst labels, except where game diagnostic strings support a class/member name.

The selected static boundary includes both overloads, rejection paths, area/meta lookup failures, message payload order, provider dispatch, ordinary area/meta storage tables, generic capacity clipping, negative removal and the direct special-product counter branch. The final state of that special counter, every storage initializer, AI-specific overrides, UI refresh, serialization and live multiplayer execution are **not closed by this audit**. No gameplay fix or safe native invocation ABI is proposed.

Capstone instructions and targeted Rizin/Ghidra disassembly/pseudocode were inspected. [The byte receipt](baseline/evidence/economy-storage-20261213.json) retains current fingerprints, selected instruction assertions and limitations. A decompiler's inferred signature is not the native contract: these routines include secondary interfaces, hidden result storage and stack arguments.

## Two overloads mean two different operations

The shared Lua C wrapper at `0xFA6C50` accepts one or two integer-tagged Lua values. It computes the explicit argument count after the receiver, checks integer tag `0x13`, and reaches the `no matching overload found` error otherwise. Numeric floats and strings are not accepted by those inspected wrapper branches merely because they might be convertible elsewhere.

| Lua shape | Wrapper forwarding | Meaning at the storage consumer |
| --- | --- | --- |
| `AddAmount(productGUID, amount)` | `0xFA99F0`; first value becomes `ECX`, second value is passed in `RDX` and stored through `EDX` | Change one existing product entry, subject to eligibility and storage rules. |
| `AddAmount(amount)` | `0xFA9E30`; value becomes `ECX` | Apply that amount separately to existing entries enumerated by this storage interface. |

Both bridge routines build the named `AddAmount` operation and its decimal argument strings, then use the shared TextSource resolver. The integers are narrowed to their low 32 bits before formatting. The two-argument wrapper loads the first argument through a 32-bit register; the bridge stores the second argument with a DWORD write. This is not a discovered range check or a promise that oversized Lua integers are meaningful.

At area dispatcher `0xFA7B40`, comparison `0xFA8483` selects alias CRC32 `0x3C77118A`. The matching branch at `0xFA879E` accepts exactly one or two expression arguments. Meta dispatcher `0x17307C0` makes the same choice at `0x1730887`. Each argument is evaluated as text and parsed base 10 using `0x43E5D60`. The inspected success checks require consumed characters and no parser error; they do not require the entire text to be consumed. A parse or arity failure reaches the dispatcher's failure/cleanup path without submitting the matching AddAmount message.

There is **no amount scaling instruction** between the parsed 32-bit integers, these message payloads and the inspected storage integer mutation. This distinguishes the traced operation from arbitrary fixed-point economy values elsewhere. It does not define the unit of every economy API.

The Lua wrapper returns `EAX=0` after bridging: that is the count of Lua results, not an actual amount added, a rejected amount or a success flag. Later native code produces an actual-change output, which this command route does not return to Lua.

## Four message variants and their payloads

The first ID selects the receiver family; the second selects the overload. Payload fields below follow the shared routing metadata, which is handled by the [native message audit](lua-multiplayer-audit.md). These are field widths/order, not an assertion that the whole packet has a fixed size in every context.

| Scope and overload | Header IDs | Operation payload | Sender and receiver |
| --- | --- | --- | --- |
| Area, one product | `312E43C2 / 68904125` | area ID WORD, product GUID DWORD, signed amount DWORD | `0x10DC910` -> `0x14D8DA0` |
| Area, existing entries | `312E43C2 / CB65A814` | area ID WORD, signed amount DWORD | `0x10DCB70` -> `0x14D9040` |
| Meta, one product | `45FD1DA6 / 68904125` | product GUID DWORD, signed amount DWORD | inline `0x17309C2` -> `0x14F4020` |
| Meta, existing entries | `45FD1DA6 / CB65A814` | signed amount DWORD | inline `0x1730B7A` -> `0x14F4290` |

The area senders obtain their context through TextSource virtual methods. They use the context's low six bits for a context lookup, establish the sender's session scope, read the area WORD from the context returned by virtual slot `+0xB0` at offset `+0x4A`, and append it before product/amount. They restore their prior thread-local context afterward. Do not equate that compact WORD area identity with an asset GUID, object OID or complete packed AreaID.

The meta sender includes no explicit participant argument in these operation payloads. Participant/session/world selection belongs to the message execution context. The caller cannot select an arbitrary participant by adding an extra AddAmount argument.

## Receiver context is part of the target

All four receivers first process optional participant/context/session routing metadata and restore the previous context on exit. The body then resolves a target rather than trusting a pointer supplied by the script.

### Area

`0x14D8DA0` reads the payload's area WORD and looks it up in the current world through `0xE9320` and `0xAFA5B0`. The latter performs a keyed lookup and returns null for area ID zero or a missing key. The receiver then reads the area's economy owner at `+0x178`. Missing area/economy skips the storage call.

For the two-argument operation, it reads product and amount in that order, uses `economy + 0x18` as the storage-interface pointer, and calls virtual slot `+0xC0` at `0x14D8F8D`. The one-argument receiver `0x14D9040` passes only amount to slot `+0xC8` at `0x14D9217`.

The inspected ordinary-area initializer `0xB0CF60` constructs the economy through `0x10DB1E0` and assigns its pointer to the area's `+0x178` field. The constructor writes secondary storage vtable `0x5148A88` at whole-object `+0x18`. The same initializer also has a different derived branch with another table; this audit does not generalize the ordinary class's overrides to every area type.

### Meta

`0x14F4020` obtains the economy-manager interface from its module global and calls `0x99AE00`. That leaf helper reads the current participant WORD from TLS `+0x1574`, rejects `0xFFFF`, searches a sorted 16-byte-record vector, and returns the matching record's pointer at `+8`, or null. The receiver then uses returned-object `+0x18` and virtual slot `+0xC0`. `0x14F4290` performs the corresponding slot-`+0xC8` call for one amount.

The meta constructor `0x10F18C0` stores its participant WORD at whole-object `+0x1D4` and installs storage vtable `0x51483F8` at `+0x18`. The table's add/remove overrides forward into the generic storage mutation while retaining the same selected product, amount and reason values.

These are resolved invocation contexts and scalar fields, not complete class layouts or a grant to read them in an arbitrary thread. Missing context and object lifetime remain relevant to any future observation.

## Resolve the virtual boundary before naming its effect

The vtable evidence includes constructor writes, slot contents and MSVC complete-object-locator subobject offset `0x18`; it does not rely on a guessed decompiler class type.

| Storage table | Slot `+0xC0` | Slot `+0xC8` | Slot `+0x90` / `+0x98` |
| --- | --- | --- | --- |
| Ordinary area `0x5148A88` | thunk `0x10DCB60` -> `0x10E9A10` | thunk `0x10DCD90` -> `0x10E9B40` | `0x10DB9C0` / `0x10DBD70` |
| Meta `0x51483F8` | same shared-entry thunk | same shared-entry thunk | `0x10F33E0` / `0x10F3460` -> generic `0x10E5F60` / `0x10E6C00` |

### One product: eligibility before mutation

Shared helper `0x10E9A10` receives `RCX=storage interface`, `EDX=product GUID`, `R8D=amount`.

1. GUID `1010190` (`0xF6A0E`, Influence in the current assets) returns immediately.
2. The helper resolves the unlock manager and calls `0x77FE20` for this product under the active context. A missing manager or false query returns without mutation.
3. It builds an empty source/context record and calls storage virtual slot `+0x90`, supplying a result buffer, product GUID, amount and reason code **42** (`0x2A`).
4. It discards the actual-change result and cleans up the temporary record.

Thus a product's existence in XML, a successfully queued message and eligibility for this cheat entry are separate facts. The helper does not create an arbitrary missing product record. Influence cannot be changed through this inspected helper even though its schema permits a negative product balance.

### One amount: enumerate existing entries

Shared helper `0x10E9B40` reads the linked-map sentinel at storage-interface `+0x10`, walks its existing nodes, reads each node's product GUID at `+0x10`, and calls virtual slot `+0xC0` with the same signed amount. Consequently:

- The set is the storage's current keys, not every Product asset or an automatically generated list of all goods.
- Each product independently encounters the one-product unlock/Influence checks and the derived add/remove implementation.
- An empty map performs no product calls.
- The actual per-product results are not aggregated into a Lua return value.

## Ordinary-area override: zero, negative and special-product routes

The diagnostic-supported `CAreaEconomy::AddStorageAmount` at `0x10DB9C0` is invoked on the storage subobject, not the complete economy object's origin. Its observed native parameter sequence is storage `RCX`, actual-change output `RDX`, source/context record `R8`, product GUID `R9D`, amount at entry stack `+0x28`, and reason at `+0x30`. These locations are tied to the entry/prologue and callers; they do not establish all unrelated overrides' ABI.

| Branch | Local behavior |
| --- | --- |
| Amount zero | Writes zero actual change and clears the consumed temporary source record. |
| Amount negative | Negates the amount and calls virtual remove slot `+0x98`, preserving product and reason. |
| Positive, product absent from the runtime special list | Calls generic add `0x10E5F60`. |
| Positive, product in the runtime list behind global `0x6417080` | Finds/creates an entry in the auxiliary map at storage-interface `+0xE8`, adds the amount to its DWORD counter at node `+0x14`, and reports the requested amount as actual change. |

The last path bypasses the generic capacity calculation inspected below. Its later flush/normalization and the initializer/content of that special GUID list were not closed here. It must not be described as ordinary immediate stored stock, unlimited usable goods or proof of a UI update. The corresponding area remove override `0x10DBD70` has mirrored signed forwarding and special-list counter subtraction.

The native `neg` instructions do not by themselves make `INT_MIN` a supported amount. This audit records the instructions without certifying signed-overflow edge behavior as a usable API contract.

## Generic storage mutation and actual-change output

`0x10E5F60` and `0x10E6C00` receive the same interface/out/source/product/amount/reason shape. Meta overrides `0x10F33E0` and `0x10F3460` copy/consume the temporary source record and forward the remaining values to these functions.

Both generic routines hash all four bytes of the product GUID and find its node in the interface's product map. A missing node follows diagnostic construction and reports zero actual change. This is distinct from the area special-list map's insertion branch.

For a found node, define `record = node + 0x18`. The field relations independently observed in the add and remove code are:

| Storage | Offset from record | Observed use |
| --- | --- | --- |
| Capacity value | `+0x04` (node `+0x1C`) | Subtracted from/compared with stored amount for generic add capacity. |
| Current amount | `+0x08` (node `+0x20`) | Read and written by both generic add and remove. |
| Negative-balance gate | `+0x50` | If clear, removal clips the requested amount to current amount; if set, that clipping is bypassed. |

For nonnegative generic add, the mutation at `0x10E6979–0x10E699B` computes available space using the 32-bit signed sequence `max(0, capacity - current)`, limits the requested change to that space, and stores `current + accepted`. It writes the accepted change into the caller's result buffer at `0x10E6BC5–0x10E6BCC`. This description assumes ordinary representable values; it does not certify overflowing arithmetic or corrupted records.

For nonnegative generic removal, `0x10E732A–0x10E7354` clips to current stock when the gate is clear, then stores `current - accepted`. The actual amount removed is returned through its result buffer. A negative generic add/remove delegates to the opposite virtual method with a negated amount. The ordinary-area override also handles zero explicitly.

Reason codes 29, 43, 44 and 48 select additional accounting helpers (`0x10EA960` on add, `0x10EA480` on remove). AddAmount's reason **42** takes the branch that skips these calls. The reason names and every accounting helper's side effects remain unknown; do not rename the codes from numerical proximity. Generic add also has a later unlock check/update for nonzero accepted changes under its own exclusions. That path does not undo the AddAmount helper's earlier prerequisite that the requested product already pass its unlock query.

The add routine reads auxiliary per-product vectors for diagnostic/accounting context. Their full reservation semantics and capacity initialization are not derived merely from their offsets. The capacity/current fields above have direct read/write evidence; a full owner allocation, field-map read permission and persistent invariants still need separate work.

## XML data joins and what they do not prove

The current extraction's complete owning Product definitions, Product template, property schema/defaults and StorageLevel dataset were read. None of the four sampled product assets has a BaseAssetGUID.

| Source fact | Meaning for this audit |
| --- | --- |
| Product template includes Standard, Text, Locked, Product and ExpeditionAttribute | A Product GUID is an asset identity, not a row number in the runtime hash map. |
| Product/StorageLevel is Choice over dataset StorageLevel (`Meta=0`, `Area=1`, `Building=2`) | Explains declared storage scope vocabulary; it does not mean these IDs are AddAmount's parameters. |
| Exported Product default sets StorageLevel=Meta | Missing explicit storage level must be resolved through defaults, not assumed zero by XML appearance alone. |
| Influence `1010190` has Product/CanBeNegative=1 and Locked/DefaultLockedState=0 | Identifies the helper's excluded constant. The exclusion remains even though these data settings exist. |
| Timber `1010196`, Hops `1010194`, Wool `1010197` explicitly select Building storage | Concrete ordinary goods examples; this does not prove a given runtime area's map contains their keys. |

The schema's Boolean `CanBeNegative` is consistent with a native negative-balance gate, but this pass did **not** close the initializer from that property to record `+0x50`; the correspondence remains an unresolved link, not a proved field-name assignment. Likewise a Warehouse's declared StorageMax is not automatically the complete generic capacity formula or a safe way to predict an arbitrary area's current capacity.

## Validation and remaining work

The receipt provides exact selected instruction bytes, current source hashes, vtable-slot evidence and tool identities. The local raw index supplied discovery/caller/reference navigation; targeted instructions and Rizin/Ghidra output supplied the actual selected control/data-flow review. Leaf helpers `0x99AE00` and `0xAFA5B0` are outside the immediately preceding unwind entries and were inspected from their exact addresses; they must not be mislabeled as part of those preceding functions. The Lua wrapper has additional fragments after its first unwind range, which were included through the actual branches and decompiler reconstruction.

No live command, native hook, game save, reload, capacity experiment or new multiplayer session was run. Existing read-after-write and synchronization observations remain those cited in the earlier [Lua API/timing](../lua/api-and-timing.md) and [multiplayer audit](lua-multiplayer-audit.md).

Useful next audits are the product-map/capacity initializer, the schema-to-negative-gate binding, the special-list counter consumer and its persistence, alternate area-class overrides, and independently observed effect/notification timing. Any future gameplay modification needs those relevant frontiers closed for its chosen scope before an implementation decision.
