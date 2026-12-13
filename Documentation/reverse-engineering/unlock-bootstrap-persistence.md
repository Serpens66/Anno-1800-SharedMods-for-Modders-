# Unlock bootstrap and persistence: owners, visibility consumers and component codecs

This continues [Unlock lifecycle](unlock-lifecycle.md) and its two partial chains without replacing historical evidence. It resolves the participant default-seed callback, concrete `VisibleWhenLocked` consumers, and the participant component's outer `UnlockData` binding to the previously audited GUID/state codec. Whole-world bootstrap order, disk/version compatibility and an observed save/load round trip remain open.

The independently rehashed installed image is SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, matching the previously recorded PC build `18.4.1412158.165275`. Locations are RVAs. [The receipt](baseline/evidence/unlock-bootstrap-persistence-20261213.json) pins exact bytes, current XML hashes and the selected Rizin/Ghidra outputs. Names below are analyst descriptions; complete callable ABI and runtime lifetime are not certified.

## Audit scope and current XML

The complete relevant `Locked` schema/defaults, `LockScope` dataset and action/ornamental templates were extracted again from the configured current Vanilla files. Full assets 5187, 1000129 and 102480 were re-read. Their complete source files were hashed, including assets.xml. Current `DefaultLockedState` exported default is 1, Scope defaults to Participant, and `VisibleWhenLocked` is an independent Boolean. The two Hannah portrait records explicitly set both DefaultLockedState=1 and VisibleWhenLocked=1. These records demonstrate coexisting configuration, not automatic state 1 seeding or a particular screen's behavior. Archive build correspondence to the executable remains unproven.

The selected native routines were read as complete unwind instruction spans, except the explicitly bounded construction branches inside the large factory `0x2A1A90`. Actual targeted `pdr`/`pdg` exports were compared with Capstone. Larger serializer outputs contain inferred/uninitialized locals and missing argument propagation; instruction registers and concrete callsites determine the parameter claims below. No game, debugger attachment, hook, patch, save write or multiplayer experiment was performed.

## Concrete owners and initialized storage

Meta constructor `0x9AE370` registers secondary interface `this+8` in global slot RVA `0x62D08D8`, stores name `MetaUnlockManager`, installs primary vtable `0x50EF9C8`, initializes table `this+0x30` through `0x22F2D0`, clears table-relative `+0x40`, and sets owner byte `+0x70` to 1. Its serializer slot `+0xA8` contains `0x31B740`. This is a data-backed virtual target, not a direct call edge.

FirstParty constructor `0x31A6B0` similarly initializes owner table `+0x30`, names `FirstPartyUnlockManager` (with a separate `UplayUnlockManager` string), installs primary vtable `0x50BEE48`, and zeros vector `+0x78/+0x80/+0x88`. Its primary slot `+0xA8` also contains `0x31B740`. Shared serializer code therefore has more than one concrete owner; the historical descriptive label FirstParty does not make the implementation exclusive to that class.

The selected `0x2A1A90` factory branch allocates 0x118 bytes for `ParticipantUnlockManager`, registers its secondary interface at global `0x62D1B00`, and installs primary vtable `0x50EF238`. Owner `+0x30` is a nested selector container, whose vector at owner `+0x38/+0x40/+0x48` initially has null begin/end/capacity. Each record is 0x50 bytes: signed WORD selector at `+0`, lock map at `+8`. This is not a map at the same origin as the Meta/FirstParty owner `+0x30`.

Only those factory branches and names were used; the entire factory's unrelated cases are not claimed audited. Constructor completion alone does not establish that asset callbacks have already run or saved exceptions have already been restored.

## Participant default seeding and scoped callback lifetime

Participant registration routine `0x9BD0B0` registers exact callback `0x9BE090` and its matching removal routine `0x9BD4B0` removes that target. The registration also ends in generic selector-container initialization `0x9D7F00` on owner `+0x30`. That helper enumerates existing selector records from another registered manager, applies its predicate callback, creates an empty lock map for each accepted selector and inserts a 0x50-byte record; an optional callback at container `+0xA0` receives selector and record map. It establishes local container creation, not the complete world or all-assets load schedule.

`0x9BE090` receives participant owner in RCX and changed asset GUID in EDX. It resolves the asset and Locked configuration, and returns for missing asset/property or Scope !=2. For each existing owner `+0x38..+0x40` record it:

1. Saves TLS WORD `+0x1574`, installs that record's selector, and constructs the audited closure.
2. Calls closure vtable `0x50EB7A8`, slot `+0x10`, whose actual target is `0x9F35B0`, passing the record's map at `record+8` in R8.
3. Restores the previous selector unless it was sentinel 0xA9, then advances the record pointer by 0x50.

Closure `0x9F35B0` captures pointers to GUID and resolved Locked configuration. DefaultLockedState nonzero finds/inserts the GUID and writes signed state 0; otherwise Unpackable nonzero writes state 2; otherwise it makes no map change. It does not read VisibleWhenLocked. The closure is stack-owned and synchronously consumed inside this walker; this local proof does not grant arbitrary asynchronous reuse of its capture pointers.

This closes the missing participant per-asset producer-to-table path alongside the earlier meta/account/GGJ seeders. The remaining bootstrap question is exact global sequencing: registration, selector creation, all-asset initial dispatch, subsequent asset change dispatch and saved-table restoration. The selected registration and local callback bodies do not prove that every initial asset has been delivered exactly once before a consumer runs.

## VisibleWhenLocked is a list-consumer allowance

The native initializer `0x22A41F0` copies Locked fields from an available ancestor asset configuration, including byte `+0x1A`; its no-ancestor fallback clears these internal fields. This is an inheritance-initialization stage, not a replacement for the exported property default DefaultLockedState=1. The existing named binder `0x22A42C0` remains the field-identity evidence.

Two concrete consumers now close the previously unknown reader boundary:

| Consumer | Actual dataflow and condition | Exclusions |
| --- | --- | --- |
| `0x2169B0` | Builds a DWORD GUID output vector from a configured list. After resolving Locked, it queries raw unlocked status through `0xFFEF70`; a GUID reaches insertion if raw unlocked OR Locked.VisibleWhenLocked nonzero OR the separate `0x75AAA0` predicate returns true. Missing assets/properties skip; missing prerequisite managers yields an empty vector. | The extra predicate is not named an entitlement or debug override here. The function also has a separately requested selected-GUID inclusion branch. |
| `0xAAEFB0` | Builds a GUID vector from a resolved source configuration's list, after prior policy calls `0x31C9C0` / `0x31C560`. A candidate is retained if `0x780140` returns true OR incoming R8B is nonzero AND Locked.VisibleWhenLocked is nonzero. Missing assets/properties and rejected policy skip. | R8B is an explicit include-visible-locked option for this route, not a global property meaning. Actual UI widget naming and the policy helpers' complete semantics remain open. |

Both consumers compare the actual pointer returned by Locked accessor `0x20169E0`; this is not a same-offset coincidence in another class. They append GUIDs to an output vector. They do not insert state 1, mutate the exception map or unlock the asset. A locked portrait may therefore be eligible for a particular list while the raw map still returns locked. Conversely, flag 1 does not force all UI or selection consumers to include it, because the second route has caller and policy guards.

The routed availability helper `0x780140` has separate account/context behavior and a fallback to `0x77FE20`; it is not substituted with the raw map predicate. Complete entitlement and screen-level behavior remain separate frontiers.

## Outer component binding reaches the typed lock-map codec

The previously inspected `0x9BD800` could not be attached to lock-map serialization from its `UnlockData` string alone. The following concrete call and storage chain now supplies that missing proof:

    Participant primary vtable 0x50EF238 +0xA8 -> 0x9BD800
      owner+0x38 selector vector; serializer byte+0x40 chooses direction
        read  -> 0xA1A990 -> selected record+8 -> 0xA1CFF0
        write -> 0xA1AF90 -> selected record+8 -> 0xA1CFF0
          -> existing 0xA1FEC0 / 0x102ADD0 reader or 0x102B710 writer
            -> named LockState GUID/state entries

At `0x9BD800`, RCX is the participant owner and RDX is the serializer. The function enters named `UnlockData` through the serializer's string/ID table on reading or emits that name through `0x98F20` on writing. Read direction is serializer `+0x40 !=0`; missing named data/failed node entry returns without decoding it. Both branches pass `owner+0x38` in R8 to the vector codec, and unwind their serializer node/depth bookkeeping on exit.

`0xA1A990` binds nested `Data`, derives the record count from serializer metadata, reads a WORD selector through `0x2467C0`, finds its sorted vector position and inserts a default record when absent. At `0xA1AF2F`, it passes that record's map `record+8` in R8 and serializer in RCX to `0xA1CFF0`. Writer `0xA1AF90` emits the same selector record structure, reads selector WORD at record+0 and calls `0xA1CFF0` at `0xA1B7F4`, advancing by 0x50. A selector WORD is not the LockScope enum or a product/GUID.

Anonymous map wrapper `0xA1CFF0` enters a local unnamed serializer node. In read mode, if that node exists, it calls direction wrapper `0xA1FEC0`; that clears the selected map and invokes `0x102ADD0`. The corresponding direct write/read branches also reach `0x102B710` / `0x102ADD0`. The already proved named `LockState` GUID/signed-state codec therefore belongs to each participant selector record. The previously audited Meta and FirstParty owner table codec remains selected by their own primary vtable `+0xA8 ->0x31B740`.

An important reset limit remains: the vector reader finds/inserts selectors; this local path does not prove a whole-vector clear before reading. Each selected map is cleared by its map codec, but that is not proof that old selector records absent from incoming data are removed. A missing `UnlockData` node likewise does not establish an empty table. These distinctions must be preserved in any future save repair or migration analysis.

## Closed local boundaries and exact next frontiers

The default chain now has concrete owner construction, participant selector-record creation, per-asset scoped callback dataflow and two real VisibleWhenLocked readers. It remains partial for complete world/asset bootstrap ordering. Useful next endpoints are participant primary `+0x08 ->0x9BD0B0`, generic container `0x9D7F00` predicate/creation callbacks, and the asset-event registry replay/dispatch reached by registration. Their registration does not establish initial dispatch timing.

The restoration chain now has concrete Meta/FirstParty/participant component vtable bindings and participant `UnlockData -> Data -> selector -> record map -> LockState` correspondence. It remains partial for enclosing component dispatch, save file/version envelopes, whole selector-container reset policy and live save/load acceptance. Primary slot `+0xA8` is a proved target for these owners, but not every call of a same-numbered slot elsewhere belongs to this serializer. Generic serializer helper `0x736310` was inspected as a discovery lead; its caller `0x722ED0` obtains a context object and delegates virtually, without a proved link of that particular object to these concrete unlock managers. That edge is deliberately not promoted.

No change to the original chain boundary is hidden by a closed label. Static local conclusions, scheduler/lifetime questions and empirical game/save/multiplayer observations remain distinct, following the [Stronghold-derived method](baseline/stronghold-methodology.md).
