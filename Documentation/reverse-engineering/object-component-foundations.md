# Object and component foundations: identity, lookup, lifetime and restoration

This is a broad navigation layer with selected deep native audits for mod and bridge authors. It joins [object-provider behavior](object-use-parent-condition-objects.md), [Lua identifier/lifetime observations](../lua/api-and-timing.md), [component codecs](unlock-bootstrap-persistence.md) and [condition graph ownership](trigger-runtime-lifecycle.md). It does not reconstruct every object class, factory branch, destructor or save version.

Native identity: SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, independently rehashed on 2026-12-13. RVAs below belong only to that image. [The receipt](baseline/evidence/object-component-foundations-20261213.json) pins current code/data anchors, Vanilla files and ten accepted Rizin/Ghidra exports. Names are analyst labels unless an actual binding or serialized name is quoted. A bounded parameter contract does not certify external native invocation, lifetime or thread safety.

## Broad map and evidence depth

The rows below are an organizing map, not a universal engine phase order. Each family needs its own concrete owner, branch and lifetime proof.

| Area | Reusable current knowledge | Mod value and next boundary |
| --- | --- | --- |
| Definition and property composition | Standard/GUID identifies an asset definition; templates/defaults/base references compose its configuration. Warehouse and Trigger can both have Standard while only the former sampled template supplies physical Object/Building components. | High value, relatively low investigation cost. A property number, asset GUID and runtime object identity are distinct namespaces. Arbitrarily combining properties is not a constructor contract. |
| Component creation/registration | The selected ParticipantUnlockManager branch in factory 0x2A1A90 and Meta/FirstParty constructors have concrete allocations, owner fields, globals and primary/secondary vtables. [Owner audit](unlock-bootstrap-persistence.md). | High reuse as examples, but medium/high cost for each new component family. The large factory is not a complete list of safe script constructors. |
| Runtime identity and lookup | New deep audit below follows packed OID -> context/registry -> full-key lookup -> flags filter; cached reference validation separately compares the target's complete OID. | Very high value for a read bridge, safe diagnostics and object-event adapters. Remaining constraints are current-thread/context availability and borrowed lifetime, not missing integer width. |
| Component/facade access | Lua TextSource Object/GetObjectAnyState produces request/path records; this is separate from direct native object lookup. Existing providers use RTTI and interface callbacks, not a universal property-field cast. | Very high value: existing public paths can be reused before writing an adapter. Full final getter/evaluator behavior must still be audited per member. |
| References and ownership | Trigger graph strong/weak pairs, parent links and separate indices are concrete examples. The Session binding below owns an OID wrapper, not the underlying game object. | High value. Retaining a proxy/control block does not establish a retained simulation object. Universal deletion/reuse notification is still open. |
| Update/removal/destruction | Per-system callbacks and removal routes are known for unlock/trigger/storage; remove-from-index, destructor execution and object deletion are different milestones. | High value and medium/high investigation cost. Follow an actual object deletion/replacement path before exposing durable native pointers or a universal on-destroy event. |
| Serialization/restoration | Concrete component +0xA8 slots reach typed codecs; per-map reset differs from enclosing vector reset. Conditions serialize flags, identity fields, action lists and child keys. | High value. These are native component contracts, not an arbitrary script-state save service or permission to add unknown component records. Outer dispatch/version envelopes remain partial. |

## Audited input distinction: configuration versus live identity

Current owning Standard/Object/Nameable/Locked property records, relevant defaults, Warehouse/Trigger templates and complete assets 1010371 and 130221 were structurally extracted and read for this boundary. Both sampled assets have no BaseAssetGUID. Standard.GUID is an Integer definition identifier; its schema has no runtime OID field. Warehouse has Object/Building-related properties, while Trigger has Standard/Trigger/TriggerSetup. The live identity used below is read from native object +0x28 and hashed as eight bytes; it is not derived by substituting either sampled asset GUID.

The full five main XML files and native `data/script/automation/visitallmarkets.lua` were hashed. That shipped script calls `session.getObjectGroupByProperty(735)`, receives a group, selects an element and schedules repeated work with `system.start`. It does not prove that the historical numeric property 735 is current or that group elements remain valid after yields. It supplies existing API-usage evidence, not the complete OID lookup ABI. Build correspondence of the extraction to the executable remains unproven beyond the independent fingerprints.

## Identity and field bases

| Base/domain | Storage observed here | Meaning and limit |
| --- | --- | --- |
| Asset GUID | DWORD in relevant native configuration paths | Definition identity. It is not a packed live OID. |
| Packed live OID | Full qword; lower DWORD plus middle WORD at +4 and upper WORD at +6 | All eight bytes participate in equality/hash. The middle WORD's low six bits select a session lookup. The remaining bit names are not certified here. |
| Object reference R | OID qword +0; cached object pointer +8; total inspected prefix 16 bytes | This prefix does not carry a proven strong ownership control block. |
| Runtime object O | OID qword +0x28; state/eligibility mask DWORD +0x58 | A mask intersection selects lookup acceptance. Individual flag names and complete object extent remain unknown. |
| Current context C | TLS +0x1580; selected manager pointer C+0x2E8 | Borrowed context-specific state, gated by C virtual +0x18 and a separate predicate. |
| Session-facing TLS object | TLS +0x15A8; lookup component pointer +0xE8 | Different from C, the global manager and a TextSource facade. |
| Lookup component L | Seven registry prefixes from L+0x40 through exclusive L+0x548, stride 0xB8 | These are internal registry blocks, not seven players or seven public object classes. |
| Registry B | Primary tables/pointers +0x20/+0x30/+0x48; alternate +0x60/+0x70/+0x88; guard bytes +0xB0..+0xB2 | Actual full-OID hash lookup, with a guarded alternate-table path. Flag meanings and registry mutation policy remain unassigned. |

## Direct native lookup: context, full key and state mask

Current-context helper **0x8819F0** reads TLS +0x1580. Null returns null. A selected context virtual +0x18 result requires a further predicate (0xD22B0 with its local discriminator 13); rejection returns null. The permitted path returns context+0x2E8. This does not make every nonnull TLS context a valid object-lookup owner.

**0x886C20** receives manager RCX, packed OID RDX and requested flag mask R8D. It returns null for zero OID. It obtains a context/session discriminator through manager+0x30 virtual +0x10 and compares its WORD result with `(OID >> 32) & 0x3F`. Mismatch returns null. It scopes context using 0x25CA40, resolves the session-facing object's +0xE8 lookup component from TLS +0x15A8, and calls **0x7B5290**. Missing scoped object/component yields null. It restores the prior context using the native sentinel/type-7 normalization rules, rather than inventing a globally interchangeable manager.

`0x7B5290` walks seven 0xB8 registry blocks. It calls **0xC21C50** with the complete qword key until a nonnull object is found. If found, `(object.flags_at_0x58 & requestedMask) != 0` is required; otherwise return null. The inspected code does not continue searching another registry after a found object fails the mask.

`0xC21C50` returns null immediately when registry byte +0xB0 is nonzero. Otherwise it hashes all eight bytes, looks up the primary buckets, reconstructs the candidate key from node DWORD +0x10 and WORDs +0x14/+0x16, and compares the full qword. A matching node returns pointer +0x18. Primary failure can enter the alternate table when either +0xB1 or +0xB2 permits it. Alternate misses return null. These flags are not renamed as creation/deletion states without their writers.

This closes a useful local lookup relation. It does not establish a thread-safe external registry API, a strong reference, a universal alive predicate or a cross-session global search. Native callers are responsible for valid owners/context and lifetime.

## Cached reference validation is not ownership

The existing resolver **0xADE000** now has a deeper follow-up. RCX points to the 16-byte reference R. With a null cache and nonzero OID, it scopes context from the middle WORD and obtains a current manager. If that manager is unavailable, the inspected branch resets both OID and pointer to the zero invalid value and returns AL=0. Otherwise it calls 0x886C20 with mask **0x7F**, storing the returned borrowed pointer in R+8.

If a cached pointer exists, the function obtains the session selected by the middle WORD's low six bits through manager helper 0x363940, enters its context, and compares the complete OID at cachedObject+0x28 with R's qword. The global session manager must already be initialized: helper 0x363940 does not guard a null manager before its slot load. A missing selected session, missing scoped current object manager or unequal identity returns AL=0; matching identity returns AL=1. A failure does not universally erase an already nonnull cache. Relevant context-restoration branches normalize null/type-7 contexts rather than restoring them bit-for-bit.

**AL=1 is not an audited IsAlive contract.** This caller's mask 0x7F differs from the parallel Session binding's mask 1. No names for object+0x58 bits were established. Moreover, validation dereferences the supplied cached pointer: it does not make an arbitrary untrusted address safe. A future adapter should accept copied scalar identity, construct/resolve its own reference inside a valid callback context and keep raw pointers callback-scoped until deletion/reuse/thread contracts are proved.

## Correction: the inspected session pointer table has 64 slots

A new independent read of **0x363940** bounds its signed-WORD input with unsigned comparison against 0x3F and returns `[completeManager + index*8 + 0x48]` for accepted indices. The cached-reference resolver supplies only the low six bits, hence 0..63. This getter requires a valid initialized manager; it is not null-safe and does not acquire object ownership.

This also corrects the earlier [auxiliary storage chapter](economy-auxiliary-consumer.md): its synchronous traversal 0x707130 spans `[manager+0x48, manager+0x248)` in eight-byte increments. That is `(0x248-0x48)/8 = 64` pointer slots, not the previously stated 32. The source bytes and synchronous control-flow conclusion are unchanged. The earlier receipt is preserved; the current follow-up corrects the count using both the traversal bounds and the independent indexed getter. Slots are potential native context positions, not 64 active players, sessions or peers.

## Existing Lua Object access is a path builder

The previously captured runtime exposes `registry.CGameObjectManagerTextSource*MT.GetObject` and `GetObjectAnyState`; their wrappers are **0x16B3F00** and **0x16B3FA0**. This capture proves the scoped metatable entries in that run, not every Lua state or every alias path. Both wrappers require exactly one integer-tagged explicit argument (tag 0x13) and consume all 64 bits. Wrong count/tag reaches the binding error path.

Their helpers **0x16B4CB0** and **0x16B4E90** build records with tokens `Object` and `ObjectAnyState`, respectively. They convert the qword argument to unsigned decimal text through 0x532B0 -> 0x4DBE0, copy an argument string into the record and append a **0x38-byte request/path record** to the process global vector referenced by RVA 0x62B7218. They do not call the native object lookup above.

Their fixed result token is the code address **0xF8FBD0**. That tiny leaf executes `lea rax,[rip-7]; ret`, returning its own address. It is not a pointer to a retained simulation object. The Lua wrapper ignores that helper return and uses separate binding helpers to produce its Lua result. Complete proxy construction and final member dispatch remain separate boundaries.

This supplies concrete static path-construction evidence beside Serp's existing observations about mutable facades. It does not prove a specific historical wrong-read cause, an asynchronous gameplay queue, or a worker-thread dispatch. `GetObjectAnyState` selects a distinct token; its final state-acceptance semantics are not inferred solely from its name.

### Common path compilation

**0x7339B0** receives the path-vector header in RCX and caller output in RDX. It constructs wide text beginning `[`, traverses 0x38-byte records, appends names separated by a space, and emits each record's 0x20-byte argument strings inside `(`, `, ` and `)`, ending with `]`. It then invokes parser construction/parse at 0x40218B0/0x4021A10 and stores the resulting compiled handle at output+0x20 alongside the wide text. Selected wrapper nodes are unwrapped through inspected tag tests; parser internals and every error recovery path are not reconstructed here.

The inspected body does not clear the input path vector and does not directly execute a gameplay mutation. Other members can call later expression/result helpers after this compilation step. Access-path construction, expression compilation, receiver dispatch, state change and eventual user-visible effect remain distinct milestones.

## Parallel Session getObjectByID binding

Native binding registration references associate `getObjectByID` with **0x15FE870**. This is separate from the TextSource/Lua wrapper above. Its audited machine inputs are RCX result-pair storage and nullable RDX narrow text. It requires a current manager, parses base-10 text with consumed-prefix and error checks, but does not check that the entire string was consumed in this span. A valid parsed OID reaches 0x886C20 with requested mask **1**, not 0x7F. A found object's actual +0x28 identity is copied into an identity wrapper by **0x161ECC0**; failures use **0x161ED70**.

Those constructors allocate 0x18 bytes: a control-block prefix with initialized counts, plus an eight-byte OID payload at +0x10. The output pair points to that payload and its control block. The invalid constructor copies the zero qword from global 0x5109368. The control block owns an identity wrapper, not a proven strong reference to the underlying simulation object. The complete binding conversion and current Python/Lua exposure are not established by this helper's native argument layout. Do not copy its string input contract into the integer-only TextSource wrapper.

## Serialization, recreation and component-access rules

The existing [unlock persistence audit](unlock-bootstrap-persistence.md) supplies concrete owner examples: Meta/FirstParty tables use primary +0xA8 -> 0x31B740; ParticipantUnlockManager uses +0xA8 -> 0x9BD800, then UnlockData/Data selector records -> selected map -> typed GUID/state codec. A map's clear-before-read does not prove that missing outer selector records disappear.

The existing [condition serializer](trigger-runtime-lifecycle.md#serialization-record-is-not-a-full-save-contract) binds runtime identities/flags, actions and child keys. It shows why recreating only an asset GUID is not equivalent to restoring a running graph. Unique runtime ID, saved state and asset definition remain separate. The entire native disk envelope, version migration and restoration callback order remain open.

For a richer scripting bridge, the highest-value reusable object handle is therefore **copied identity plus audited context**, with native resolution at the operation boundary. Saving raw pointers, Lua userdata, mutable request-path state or C++ control-block addresses would not be justified by this baseline. A script-owned persistence service also needs explicit versioned plain data and a proven save/load event integration; existing native codecs do not automatically provide that service.

Component access should be introduced by specific receiver contracts: resolve the correct object, validate the desired property/component family, use the actual typed native method or existing registered path, and retain its failure/context/authority rules. Generic casts, arbitrary component creation and a universal +0xA8 serializer call are not supported conclusions.

## Effort/value assessment and next proofs

| Work | Value for future mods | Current result / next investment |
| --- | --- | --- |
| Packed identity, null/context branches and registry acceptance | Very high; shared by object events, inspection and commands | Deep local chain now audited. Next: deletion/replacement boundaries and actual caller thread/lifetime before a callable adapter. |
| Existing Object paths and common compilation | Very high; widens usable interface understanding with limited new infrastructure | Wrappers, conversion/path record and compiler step audited. Next: one selected member's complete receiver/result path and reentrancy isolation. |
| Generic component factory/deletion reconstruction | High but expensive across unrelated families | Keep concrete constructors/removers linked and expand when a useful event or method needs them. Full-factory enumeration offers lower immediate return. |
| Whole-game native save restoration | High but expensive and version-sensitive | Reuse concrete codecs and reset distinctions; investigate one real component dispatcher/load boundary before exposing persistence hooks. |
| Arbitrary native pointer/function access from scripts | Low value as an unaudited public surface | Keep unavailable. Curated operations with copied IDs and explicit context/failure contracts have much stronger evidence. |

No object was created, deleted or queried in the running game. No native call, hook, patch, debugger attachment, save write or publication was performed. Remaining global contracts include the owner/update thread, lock/reentrancy rules, actual deletion/reuse, registry-flag writers, universal property lookup, all save envelopes and multiplayer authority. The [Stronghold-derived method](baseline/stronghold-methodology.md) separates these missing lifetime/ABI proofs from the confirmed local dataflow.
