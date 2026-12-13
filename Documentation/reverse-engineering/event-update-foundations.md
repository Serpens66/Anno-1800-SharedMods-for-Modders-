# Events, updates and callbacks: existing script routes and native dispatch

This audit follows the Stronghold-derived producer -> registration -> callback -> consumer method on the installed Anno 1800 image SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. RVAs are build-specific. [The receipt](baseline/evidence/event-update-foundations-20261213.json) pins current native instructions/data, extracted inputs and targeted Rizin/Ghidra exports. Names are descriptive analyst labels unless an actual registered property or source spelling is stated. No game, script callback, hook or native function was executed.

## Overview: four event surfaces with different contracts

| Surface | Existing access | What it establishes | Boundary |
| --- | --- | --- | --- |
| XML `ConditionEvent` | A condition watches a `SimpleEventType` and configured context/count; a trigger can run `ActionExecuteScript`. | Current schema/templates and existing trigger examples; native condition lifecycle is described separately. | XML event names do not automatically become Lua tables or Python event selectors. Delivery scope, remembered condition state and reset matter. |
| Lua `event.On...` tables | Shipped scripts call `table.insert(event.OnSessionLoad, fn)`, OnSessionEnter, OnSessionLoaded and OnCameraSequenceEnd; OnLeaveUIState is separately used by scenario scripts in the existing audit. | There are real native-to-Lua dispatch adapters and public-source registration examples. | Different callbacks have different arguments. Table presence in one state is not universal readiness, synchronization or lifetime. |
| Python `Anno6.GameEvents.on...` | Current native registration creates event-list attributes; shipped Python benchmark scripts use `.append`. | A current executable path to a substantially broader set of named internal event lists, with selected lazy native subscriptions actually traced below. | Current runtime acceptance remains untested. Attribute lookup has side effects. Other event payload classes, global teardown and MP semantics need separate audits. |
| Native typed callbacks / queued game events | Engine-owned callback descriptors and manager update phases. | Immediate callback records, deferred registration branches, typed event payloads, and distinct swap/dispatch phases exist. | This is not a single general-purpose public EventBus API or a callable ABI for arbitrary pointers. |

The current [`ConditionEvent` definition](../gameplay/trigger-condition-reference.md) has Choice `ConditionEvent` from SimpleEventType, String ContextData, Asset ContextAsset/ContextAssetInfolayer and Integer EventCount. Its template supplies EventCount=1 and ContextAssetInfolayer=2001386; property defaults select SessionLoad and zero context GUIDs. The current dataset has 129 entries. It assigns SessionLoad=8, SessionLoaded=9, SessionEnter=13, ObjectBuilt=30, ObjectDestroyed=31, GUIDUnlocked=33 and CameraSequenceEnd=36. These numbers **differ** from the Python wrapper selectors below. Dataset membership is source inventory, not proof of all delivery paths.

Current complete owning definitions/templates/defaults, SimpleEventType, full source asset 100128 (TriggerQuest, no BaseAssetGUID), and four complete benchmark scripts were re-read and hashed. The asset contains ActionExecuteScript in a scenario-specific action sequence; it is not a general startup or every-save-load service. Its full other gameplay effects were not promoted into this event audit. The archive build has not been independently matched to the installed executable's build.

## Existing Python route: twenty typed event-list attributes

The selected registration tail in `0x15E89C0` associates the following exact lower-case attributes with tiny getter thunks. Each listed thunk sets EDX to its selector and tail-jumps to `0x15F8CA0`; the complete ten-byte thunk spans were independently decoded. They are internal map keys, not asset GUIDs, participant IDs, or the XML dataset IDs.

| Attribute under `Anno6.GameEvents` | Getter RVA | Internal selector |
| --- | --- | --- |
| onSessionEnter | 0x15E8750 | 11 |
| onAssetCreated | 0x15E8760 | 15 |
| onAssetRemoved | 0x15E8770 | 16 |
| onAssetWatcherDone | 0x15E8780 | 17 |
| onSessionLoad | 0x15E8790 | 6 |
| onSessionLoaded | 0x15E87A0 | 7 |
| onSessionUnloaded | 0x15E87B0 | 9 |
| onQuestStarted | 0x15E87C0 | 19 |
| onQuestResolved | 0x15E87D0 | 20 |
| onSessionLeave | 0x15E87E0 | 12 |
| onQuestObjectCollected | 0x15E87F0 | 23 |
| onObjectSelected | 0x15E8800 | 26 |
| onObjectBuilt | 0x15E8810 | 27 |
| onObjectDestroyed | 0x15E8820 | 28 |
| onObjectGUIDChanged | 0x15E8830 | 29 |
| onGUIDUnlocked | 0x15E8840 | 30 |
| onCameraSequenceEnd | 0x15E8850 | 31 |
| onDataUnload | 0x15E8860 | 4 |
| onDataReload | 0x15E8870 | 5 |
| onChangeSelection | 0x15E8880 | 32 |

The same registration tail names onRenderTimer/onGUITimer/onGameTimer. Those use separate getter/storage routes, not these selector thunks; their time units and callback guarantees remain candidates. The three dedicated Python list fields in the registry are not permission to label every native timer as simulation time.

[The script-runtime audit](script-runtime-bridges.md) owns the proof that bootstrap publishes the actual object as `Anno6.GameEvents` and lower-case `gameevents` in the main Python namespace. This chapter owns its event maps, list allocation and selected subscribe/dispatch behavior. Merely switching the console interpreter is not evidence that every registered event is operational in every game state.

Shipped `benchmark.py` contains `Anno6.GameEvents.onSessionLoad.append(benchmark.OnSessionLoad)`, onSessionEnter.append and onCameraSequenceEnd.append; `bench.py` contains onSessionLoaded.append. These establish existing registration syntax without constructing an invented native host. The scripts contain scenario/rendering operations and must not be executed as harmless inventory scripts. Their callback parameter styles also differ: benchmark.py accesses cameraSequenceID while bench.py treats its camera argument as a scalar. The current native callback converts an event payload object; the two source examples do not certify interchangeable argument types.

## Registry, list and lazy subscription ownership

During publication, `0x15EE240` allocates the 0x28-byte registry object and stores a map created by `0x15F80A0` at registry+8. It also creates three dedicated list objects at +0x10/+0x18/+0x20. The script-runtime chapter owns that publication function's full parameter record.

Map constructor `0x15F80A0` allocates 0x30-byte tree nodes. A node's selector is WORD +0x20 and event-wrapper pointer is +0x28. Its event wrappers are 0x18-byte objects. Common wrapper constructor `0x15F7D80` calls original import slot `0x4EC7208`, whose hint/name record identifies **PyList_New**, with ECX=0; it stores the returned Python object at wrapper+8 and initializes byte wrapper+0x10 to 0. Failure calls the native Python error helper rather than returning an invented empty object.

Resolver `0x15F8CA0` takes registry RCX and selector DX. It finds the corresponding map node, loads its wrapper and, when wrapper+0x10 is zero, calls wrapper virtual +8. It returns the address wrapper+8. Thus **reading an event property can activate a native subscription**. The map find-or-insert path initially gives a new node a null wrapper pointer and has no subsequent null-wrapper guard before dereference. The observed initialized selectors are the supported discovery boundary; this function is not a safe arbitrary numeric event lookup.

The passive [Python binding inventory](../tools/dump_python_bindings.py) reads metadata dictionaries without evaluating descriptors. That restriction matters here: blindly calling getattr on every event property changes subscription state. The helper is an explicit research tool, not a game-tested startup or event registration service.

## Selected native subscribe -> callback -> unsubscribe chain

For onObjectBuilt selector 27, map construction installs vtable `0x517D010`; its slots are deleting destructor `0x1607810`, register `0x1605010` at +8, and unregister `0x1604FA0` at +0x10. The register routine sets wrapper+0x10=1, constructs an engine callback descriptor and installs it through the typed event registry. An immediate branch appends a 32-byte callback record; a separate branch queues registration using the registry's deferred machinery and TLS-dependent metadata. Access does not therefore imply that every context has already processed its deferred subscription.

The selected callback record contains a typed invoker `0x1609200`, captured wrapper pointer at +0x10 and generic thunk `0x1FCDC0` at +0x18. That ten-byte thunk loads the captured receiver from record+0x10 and jumps through record+0; event payload RDX continues into the invoker. This is a closure/receiver contract, not an ordinary callback taking only one raw function pointer.

Invoker `0x1609200` takes wrapper RCX and native event payload RDX:

1. Acquire the Python GIL through original slot 0x4EC7230 (PyGILState_Ensure).
2. If the subscription flag is clear, call the register virtual again.
3. Query the backing object through slot 0x4EC7330 (**PyObject_Size**, not PyList_Size). A negative result reaches an error helper. An empty list calls virtual +0x10 to unregister.
4. For a nonempty list, convert the typed native payload to a Python wrapper and iterate indices up to the captured initial length. Helper `0x15F7EC0` obtains the same list reference and can re-arm a cleared subscription. `0x161F5C0` reaches `0x136200`, whose original slot 0x4EC7520 identifies PyList_GetItem; it retains/caches the indexed callable. Helper `0x1624B30` uses PyTuple_New(1) and stores the converted event object as element zero. Helper `0x142D80` reaches original slot 0x4EC7558, PyObject_CallObject. The selected handler therefore receives one typed event object. Null item/call results take native exception paths; complete outer error containment remains unproved.
5. Release temporary Python references; the normal tail releases the GIL through slot 0x4EC7238 (PyGILState_Release).

The payload RTTI is obfuscated. This proves an object payload conversion, not the public names/offsets of every onObjectBuilt argument field or safe retention after the native event returns. The implementation uses the list and an initial count rather than a demonstrated immutable handler snapshot. Mutation during a callback, exceptions and reentrancy need their own checks. Visible native cleanup/catch continuations do not establish that arbitrary escaping callback errors are harmless.

Unregister `0x1604FA0` addresses the matching typed registry/key/closure and clears wrapper+0x10 after removal. It is not equivalent to deleting all mods' handlers. Removing one's Python callable from the returned list is a separate list operation; the selected native invoker notices an empty list on a later emission and detaches the wrapper then. A retained list alias appended after this detach need not re-arm anything until its event property/accessor is reached again. Reacquire the named property at registration time; do not treat a cached list as a permanent live subscription token.

Registry destructor `0x15F8B40` destroys wrappers, tears down its tree, decrements three timer-list references and clears the registered global. The inspected object-built deleting destructor `0x1607810` resets vtables, clears the flag and decrements its list; it does not explicitly call the typed unregister routine in this body. Complete registry/manager teardown ordering therefore remains open. This is not a safe arbitrary unload/reload or retained-native-pointer contract.

The analogous selected camera wrapper vtable `0x517D170` uses register `0x1604790`, unregister `0x1604720` and typed invoker `0x1608A00`. They have the same lazy-list/GIL/count loop shape while using a different event key and payload conversion. Same mechanism does not imply the same payload representation.

## Typed native emission is distinct from a list callback

Native camera-event emitter `0x15FC4E0` receives a WORD in CX, a DWORD in EDX and float in XMM2. It includes a manager/context policy route before selected immediate dispatch. The local payload places the WORD at +0 and DWORD at +4, with the float in the adjoining native stack slot; public field names and selector meaning are not assigned from these widths alone. Its diagnostic names CameraSequenceEndEvent. It can return static status text or null on different branches, not a universal success Boolean.

On the selected immediate route it copies the typed registry's 32-byte callback records through `0xD2F00` to an inline-four/heap-overflow temporary, then invokes record+0x18 with RCX=record and RDX pointing to the local event payload. It frees that temporary afterward. This copies descriptor scalars, not their captured target objects; no independent receiver-lifetime retention is introduced by this shallow snapshot. The complete copy helper spans 0xD2F00..0xD30E1 despite the first PE-unwind fragment ending earlier. The inspected span includes the empty case, inline four records, heap growth and terminal return.

This explains how a typed native event can reach the existing Python adapter without a new detour. It does not prove that all events are emitted immediately, emitted on one fixed OS thread, synchronized across peers, or safe to trigger from a foreign thread. The emitter has real alternative manager branches; those remain separately qualified.

## Native-to-Lua adapters have event-specific arguments

| Adapter | Actual selected transfer | Source/use boundary |
| --- | --- | --- |
| 0x334B20 OnSessionLoad | Preserves EDX DWORD, then helper 0x40F030 sign-extends it and pushes Lua integer tag 0x13. | Shipped benchmark.lua's callback ignores the parameter; native flow supplies one integer. Its ID namespace must be traced at producers. |
| 0x3350B0 OnSessionLoaded | Passes incoming RDX payload through a different typed conversion/call route. | Shipped bench.lua reads levelLoadedInfo.sessionGUID. This is not the previous integer argument merely because names are similar. |
| 0x3357D0 OnSessionEnter | Passes incoming RDX to 0x40F410, which reads its first qword and transfers a typed value before the Lua call helper. | benchmark.lua ignores its argument. No universal participant GUID signature is assigned. |
| 0x335C90 OnCameraSequenceEnd | Uses a separate typed helper 0x40F500. | Both shipped Lua benchmarks access sequenceInfo.cameraSequenceID. The conversion helper's full storage/lifetime contract remains open. |
| 0x3361C0 OnLeaveUIState | Preserves EDX DWORD and uses signed-integer helper 0x40F030. | This does not identify it with the XML GUIType dataset or an every-save-load event. |

These adapters return early when the script-manager global is absent. They obtain the Lua backend, named event table and its registered callables, invoke handlers through their generated Lua wrappers, and restore temporary stack/registry references. Common helper `0x4320F0` derives argument position/count from the actual Lua stack, increments a state nesting counter, calls the underlying call helper and restores bookkeeping. It does not establish a safe foreign-thread entry point. User-reported escaping native-event callback crashes remain historical evidence; a new runtime error-containment result was not obtained.

## Game update and queued-event phases

Native GameEventManager constructor `0x333C20` publishes its secondary interface at global 0x62B6F78 and initializes state fields +0x30/+0x32/+0x38/+0x40. Its event manager is not the Python registry object at global 0x62D2310 and not the asset configuration callback registry.

Selected manager diagnostics and instructions distinguish PausePersistentMetaGameTick (0x333DE0), SynchronizeAndDispatchSyncEvents (0x336670), DispatchQueuedSessionEvents (0x336BF0) and PartialSwapAndExecute (0x336FB0). The selected bodies contain separate swap/interface calls and session-scoped dispatch. This is a phase map, not a complete scheduler, queue format or multiplayer guarantee. A bridge must preserve whether a callback is local UI/render work, session simulation work or deferred metadata work. Existing [clock integration](game-clock-integration.md), [message framing/context](meta-message-pipeline.md), [storage's synchronous traversal](economy-auxiliary-consumer.md) and [trigger runtime](trigger-runtime-lifecycle.md) supply bounded cross-system examples.

## Mod value, practical next use and limits

The highest-value existing route is to validate the already published Python event lists in a controlled runtime before designing a new event hook host. Object-built/destroyed/GUID-changed, quest and asset events could remove polling and unlock Lua-inaccessible behavior; their current getter/map/selected callback wiring is now evidence, while their payload fields and live acceptance still need confirmation. Existing Lua callbacks remain useful where their narrower contracts suffice.

Low-cost next checks are passive namespace/type inventory, one harmless guarded callback, exact callable removal and a controlled state/load transition. Those are proposed acceptance steps, not tests performed here. The selected native-only typed callback descriptor is a higher-cost bridge candidate because context, deferred registration, captured-object lifetime, payload conversion and teardown need explicit adapter ownership. A wholly new scripting VM is not required merely to investigate whether the existing Python surface supplies the desired capability.

Open frontiers: all original event producers, full OS-thread and reentrancy policy, dynamic handler-list mutation/error containment, event payload ownership, complete native registry teardown, timer time bases, full queued-event phases/MP transport, other callback wrappers and current live Python/Lua state acceptance. No new callable ABI, safe memory write or runtime-installed extension is certified.
