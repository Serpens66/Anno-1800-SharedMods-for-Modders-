# Python event payload contracts

This is a bounded follow-up to [event/update foundations](event-update-foundations.md), for the same executable SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Existing raw camera-prefix observations remain historical evidence; the public-member interpretation below adds a narrower, signed contract. No game execution or live callback test was performed.

## The useful closed contract: camera sequence end

`Anno6.GameEvents.onCameraSequenceEnd` dispatches one Python object, not two scalar callback arguments. Invoker `0x1608A00` supplies RTTI `0x5F65FF0` to converter lookup `0x209F70`. The Anno6 registration at `0x15ECC91` creates `CameraSequenceEventIdentifier` with the same RTTI through `0x161C6E0`, then binds two properties through `0x161C7C0` and `0x161C940`.

| Python member | Native payload offset | Actual storage and read | Binding |
|---|---:|---|---|
| `cameraSequenceID` | `+0x4` | signed 32-bit integer; getter loads DWORD then signed conversion | getter `0x1635E20`, setter `0x1635EF0`; metadata offset 4 |
| `islandID` | `+0x0` | signed 16-bit integer; getter uses `MOVSX` from WORD | getter `0x1636010`, setter `0x16360E0`; metadata offset 0 |

Both properties advertise Python `int` getter and `(int) -> None` setter signatures. This does not make `islandID` a 32-bit ID: its setter stores a WORD. The name does not prove a global island GUID, an OID, or a session GUID; the signed 16-bit event identifier is the closed domain. Range/error behavior of the integer extractor is not newly established. `cameraSequenceID` is the camera sequence identifier passed by the event, not an arbitrary asset GUID.

The previously observed native float at payload `+0x8` is outside the 8-byte registered class and copy below. No Python property for that float is registered here. Do not invent a duration/progress attribute from the adjacent producer stack slot.

The selected conversion also closes part of the lifetime chain. Invoker `0x1608A00` supplies mode 3 and copy callback `0x13A5790` to `0x209B80`. Jump-table entry 3 (`0x209F58`) selects `0x209E4B`, which calls the supplied copier and marks the result owned. The copier allocates eight bytes and copies the source qword. This is a copied scalar event snapshot before handler dispatch, not a retained engine object. The handlers in this dispatch receive the converted object; writing either property edits that Python-side event copy. No setter path back into the camera manager was found in these property setters. Interpreter teardown and live retention have not been tested; retaining the two integer values is the conservative handoff.

The shipped `benchmark.py` reads `sequenceInfo.cameraSequenceID`, matching this current native contract. The older `bench.py` treats its camera argument as a scalar. Its existence does not override the object conversion in the current executable.

Proposed example, supported by shipped registration syntax and the native property registrations, but **not runtime-tested**:

    import Anno6
    camera_events = []

    def remember_camera_end(info):
        camera_events.append((info.islandID, info.cameraSequenceID))

    Anno6.GameEvents.onCameraSequenceEnd.append(remember_camera_end)
    # At teardown, remove exactly remember_camera_end from the current list.

Attribute lookup may subscribe the native wrapper; consult the existing lazy-list lifecycle audit before caching a list or removing a callback. This example does not validate MP context, callback thread, handler error containment or mutation of the handler list during dispatch.

## Two registered session context types with a narrower public surface

Anno6 registration calls `0x161C520` for `SessionLoadedContext` (RTTI `0x5F65EE8`) and `0x161C600` for `SessionEnteredContext` (RTTI `0x5F65EB0`) at `0x15ECC64` and `0x15ECC7C`. The same RTTI values occur in typed event invokers `0x160A070` and `0x160A930`, respectively. Class metadata includes native sizes 12 and 8 bytes. The class constructor/representation internals are not a public field schema.

Crucially, these registrations return and immediately release their temporary Python class references. There is no intervening property-binding chain like the two camera-property calls. No public `sessionGUID`, `sessionID`, `participantID`, or other member is established for either class by this registration. The shipped Python session callbacks do not demonstrate reading those fields. Lua's shipped `levelLoadedInfo.sessionGUID` therefore must not be copied into Python examples without a separate converter/member proof. Exact selector-to-invoker mapping for these two context classes remains a follow-up; their descriptive class names alone are not that mapping.

## Object and quest events: do not confuse registration with usable payloads

The following inventory accounts for all 20 known selector-backed attributes. “Open” means parameter count/type/member names are not newly certified for that event; it does not mean a zero-argument callback. Selectors are internal registry keys, not XML SimpleEventType values.

| Attribute(s) | Internal key(s), in listed order | Callback parameter/member status |
|---|---|---|
| `onCameraSequenceEnd` | 31 | One copied `CameraSequenceEventIdentifier`; `islandID:int16`, `cameraSequenceID:int32` as Python int properties. |
| `onObjectBuilt` | 27 | One typed conversion attempted by inspected invoker; RTTI registration success and public members remain open. |
| `onObjectDestroyed`, `onObjectGUIDChanged`, `onObjectSelected`, `onChangeSelection` | 28, 29, 26, 32 | Open; object ID, old/new GUID, selection collection and ownership domains not assigned. |
| `onSessionLoad`, `onSessionLoaded`, `onSessionEnter`, `onSessionLeave`, `onSessionUnloaded` | 6, 7, 11, 12, 9 | Shipped Python registration/use exists for the first three. Session context classes exist as described above; exact event-to-context mapping and public members remain open. |
| `onQuestStarted`, `onQuestResolved`, `onQuestObjectCollected` | 19, 20, 23 | Open; no guessed quest GUID, object ID, participant or resolution-state fields. |
| `onGUIDUnlocked` | 30 | Open; asset identity and participant scope not inferred from name. |
| `onAssetCreated`, `onAssetRemoved`, `onAssetWatcherDone` | 15, 16, 17 | Open; these names alone do not equate asset lifecycle with world-object creation/destruction. |
| `onDataUnload`, `onDataReload` | 4, 5 | Open; payload and handler invalidation/reload-order policy not certified. |

`onRenderTimer`, `onGUITimer`, and `onGameTimer` are three **separate dedicated list attributes**, outside these 20 selectors. This payload audit does not establish their callback arity, delta-time parameter, time base, pause/speed behavior or thread. They must not inherit the camera/object one-payload contract by analogy.

The existing baseline establishes getters/selectors for object built/destroyed/GUID changed/selected, quests, unlocks and other events. It establishes one-argument conversion/dispatch for the selected object-built invoker. It does not establish a public field layout for all those arguments.

This follow-up traces the actual prerequisite: `0x209F70` looks up RTTI in the Python type registry via `0xEF0B0`. When absent, it constructs the diagnostic `Unregistered type : `, reports a Python error, and returns a zero pointer/type pair. Thus adding an event-list getter and native subscription is insufficient by itself; the payload's converter/type registration must exist and succeed too.

For object-built RTTI `0x5F65A48`, the current static direct-RIP-reference index contains only the reference in invoker `0x1609200`. In contrast, camera RTTI has class registration, member registration, extractors and invoker references. This is a **bounded negative search**, not proof that no indirect or alternative registration exists. Object-built is consequently still a wired candidate with unclosed conversion/public-member coverage; do not promote guessed `.objectID`, `.GUID`, `.participantID`, `.oldGUID` or `.newGUID` members to supported API. The same fields for object destruction, selection, GUID change, quest and unlock remain open until their own native type/converter contracts are audited. No forced event or game call was used to fill the gap.

## Extension pattern and next audit

An extension can follow the existing sequence: expose an event-list getter; own native subscription/removal; acquire the GIL on the selected dispatch path; register the exact payload RTTI/Python class; bind meaningful scalar members with explicit signedness and ID domains; copy transient native payload data before calling Python; package one argument; apply defined error/removal/teardown policies. Adding public members to the existing session contexts, or introducing scalar snapshots for object events, should follow that registration/copy pattern after each producer's field/validity contract is closed. This describes the observed architecture, not permission to call arbitrary game addresses or a completed hook implementation.

The highest-value remaining payload audit is object GUID change: prove source/old/new identities, producer order, destruction validity and converter registration together. Next are built/destroyed object IDs and quest/unlock scalar identities. A live passive type inventory can later distinguish missing converters from incomplete static registration coverage. No live acceptance is claimed here.

## Sources and evidence

- Current executable: new bounded Capstone disassembly and targeted Rizin/Ghidra exports for converter lookup/construction, camera property registration/getter, WORD getter, session class registration and eight-byte copier.
- Shipped `data/script/benchmark/benchmark.py`, `bench.py`, and `data/script/predefs/anno6.pypredef`; the complete 827-byte predefinition has no event/context declarations and is not an authoritative inventory.
- [Machine evidence receipt](baseline/evidence/python-event-payloads-20261213.json) pins byte anchors, tool/export hashes and source hashes. Local ignored `out/native-research/python-api-20261213/payload-contracts.json` is the additive catalogue fragment.

Limits: no Python activation, no native call, no game modification, no hook deployment, no safe write ABI, no deterministic multiplayer or full event producer scheduling claim.
