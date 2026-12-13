# Reusable engine foundations and richer scripting access

Start here for a broad foundation before investigating an individual game bug or extension. This pass covers five requested domains, then spends deeper effort on high-reuse identity lookup, existing script runtimes, event subscriptions and a representative configuration-reader chain. The [coverage/depth register](platform-coverage.json) records what each overview establishes and where detailed work stops. It is not a claim that the complete game is reconstructed.

All native findings use executable SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. [Stronghold-derived research rules](stronghold-methodology.md) separate raw discovery, audited local behavior, script exposure and actual game acceptance. Original source and validation receipts remain unchanged. The selected namespace and event paths below are native-wired/current shipped-source evidence; no new game invocation or multiplayer test was performed.

## The five-domain map

| Domain | Reusable foundation available now | Depth and remaining boundary | Read |
| --- | --- | --- | --- |
| Object/component lifecycle | Definition GUID versus full live OID; context/registry lookup and masks; cached identity validation; path/facade construction versus actual object; component owner/codec examples. | Deep selected lookup, reference and path chains. Whole factory/deletion/reuse, ownership/thread and arbitrary component creation remain open. | [Object/component foundations](../object-component-foundations.md) |
| Updates/events/callbacks | XML events, Lua tables, twenty typed Python event-list attributes plus three separate timer attributes, native callback records and update/queued phases. | Deep selected Python subscription/invocation/removal and Lua adapters. Event-specific payload fields, universal teardown, timer units and MP authority remain open. | [Event/update foundations](../event-update-foundations.md), [clock integration](../game-clock-integration.md) |
| Serialization/restoration | Concrete owner vtables -> codecs; participant selector records -> typed maps; condition flags, actions and child keys; map reset versus outer container reset. | Existing deep local codecs plus cross-system ownership map. Full file/version envelope, load ordering and script-state persistence service remain open. | [Object persistence overview](../object-component-foundations.md#serialization-recreation-and-component-access-rules), [unlock codecs](../unlock-bootstrap-persistence.md), [condition serialization](../trigger-runtime-lifecycle.md#serialization-record-is-not-a-full-save-contract) |
| Properties/effects/modifiers | Forty-property schema field index; authored/inherited config versus target application/effective cached result; native AdditionalOutput reader/binder; existing Warehouse contribution/rebuild example. | Deep representative configured-value reader and reused capacity chain. Arbitrary live stacking, application/removal, refresh and production-cycle math remain open. | [Modifier/effect foundations](../modifier-effect-foundations.md), [schema index](property-families.json) |
| Commands/multiplayer context | Wrapper/alias -> producer/frame -> staging/receiver -> participant/session context -> actual mutation; direct writes, queries and local presentation remain distinct. | Reuse existing message framing and command-specific native audits rather than infer a second universal protocol. Network transport, all command authority and new MP acceptance remain open. | [Command/context overview below](#commands-context-and-multiplayer), [message pipeline](../meta-message-pipeline.md), [command audit](../lua-multiplayer-audit.md) |

A component/property ID is not a GUID; an object OID is not a pointer; a callback notification is not a mutation command. A queued/recognized command is not completed gameplay. These domain boundaries matter as much as the entry RVA.

## Existing Python is a concrete access route

The installed game contains Python 3.5.2 file evidence and real PyInit exports. The constructor-bound ScriptManager lifecycle calls a CPython bootstrap, imports/publishes game modules and separately initializes Lua. The text-input selector changes the backend used by later input; it is not the interpreter initializer and is not proved to redirect every XML script-file action. See [the complete runtime audit](../script-runtime-bridges.md).

Concrete publication includes `Anno6.GameEvents`/`gameevents`, `Anno6.Game`/`game`, `Anno6.Session`/`session`, `Anno6.Console`/`console` and `TextSources.TextSourceRoots`. Current shipped Python benchmark scripts use the event-list and TextSource routes. Individual overloads, result conversions, member availability, phase/lifetime and multiplayer behavior remain separate contracts. A Python backend therefore offers an existing path to investigate richer access, not automatic access to every native function.

For example, the current compiled registration exposes:

- `Anno6.GameEvents.onObjectBuilt`, `onObjectDestroyed`, `onObjectGUIDChanged` and `onObjectSelected`.
- `onQuestStarted`, `onQuestResolved`, `onQuestObjectCollected` and `onGUIDUnlocked`.
- Session/data events and separate render/GUI/game timer attributes documented in the event table.

The selected object-built bridge is followed beyond names: native event getter -> lazy subscription -> engine-owned list wrapper -> GIL acquisition -> typed payload conversion -> one-argument Python callable invocation. The complete payload field map and live firing are not certified. Twenty typed list attributes do not mean twenty fully audited payload APIs.

```mermaid
flowchart LR
    E[Native event producer] --> W[Typed Python event wrapper]
    W --> H[Python handler list]
    H --> P[Existing Python game bindings]
    L[Existing Lua bindings] --> T[Selected receiver dispatch]
    P --> T
    T --> Q[Typed message and scoped receiver]
    T --> D[Direct query or mutation]
```

This shows selected proved route families, not a universal call graph. Python handlers are invoked directly by their callback adapter; they do not have to pass through the console input runner. Both languages can reach bindings with different mutation/authority contracts.

## Discover names without activating event getters

The metadata helper [dump_python_bindings.py](../../tools/dump_python_bindings.py) is written in Python-3.5-compatible syntax. Loading it only defines functions. An explicit call inventories already loaded modules through raw module/class/type dictionaries; it never imports Anno6, evaluates properties or invokes enumerated methods. Private/inherited members, inaccessible modules, aliases, depth and record limits are reported explicitly. Values and native pointers are not dumped.

This distinction is operationally useful: the native event getter can itself activate a subscription. A broad inventory must not call every getter just to discover names. Focused offline tests use a property and a proxy whose attribute access raises, verifying that discovery leaves both untouched. Syntax compatibility and synthetic tests are not execution in the game's Python runtime.

After a separate, controlled validation has established Python input and a return path, the following is a **proposed diagnostic use**, not a game test performed here. Replace both path strings with accessible local files and an ignored research output location:

```python
inventory_ns = {"__name__": "anno_re_inventory"}
source_path = "PATH_TO_DOCUMENTATION/tools/dump_python_bindings.py"
with open(source_path, "r", encoding="utf-8-sig") as source_file:
    exec(compile(source_file.read(), source_path, "exec"), inventory_ns)
dump_bindings = inventory_ns["dump_loaded_bindings"]
dump_bindings("PATH_TO_OUTPUT/anno-python-bindings.json")
```

The private namespace avoids replacing game globals with the helper's imports. Missing modules are reported rather than imported or initialized. Raw dictionary presence still does not establish a callable signature, ready game state or synchronization.

The exact captured Lua selector member is `registry.CScriptManagerTextSource*MT.SetEnablePython`, with one Boolean and no Lua return values. Its public receiver/root and reliable live switch/restore sequence remain acceptance work. Do not copy a guessed root expression or assume a Lua command can be entered unchanged after selecting Python input. Historical external-loader start_script.py startup is not established for the current integrated loader.

## Subscription and adapter contracts

The current shipped Python pattern uses `Anno6.GameEvents.<event>.append(handler)`. A selected event invokes one converted Python payload object. Treat its fields and lifetime as unknown until that event's wrapper/converter and actual observation establish them; do not substitute a guessed GUID or retain a native event pointer.

The event audit establishes a lazy lifetime detail: retrieving a list can bind the native event; an empty list can detach at a later emission. Retaining an old list alias and appending after detachment need not re-arm it. Read the selected getter again when the audited re-arm path requires it. Callback iteration uses an initial count and native error paths; mutation during dispatch, escaping exceptions, reentrancy and teardown require explicit per-route review. A generic `.append` example is not permission to assume these cases are safe.

A future curated adapter should specify operation identity, script namespace, parameter/result conversion, owner/context and authoritative scope, borrowed/owned lifetime, subscribe/unsubscribe token, teardown, error behavior, save policy and runtime acceptance. Keep native pointers internal and expose copied IDs/value data. A language extension by itself cannot supply missing game contracts.

## Commands, context and multiplayer

The native bridge boundary is per operation. Existing [command classifications](../lua-multiplayer-audit.md) distinguish read_only, direct_state_write, sync_message_path and unknown. A Net name, an event callback or the existence of Python does not certify replication or authority.

A representative message chain is producer -> length/family/operation frame -> optional participant/context/session routing -> collector/staging -> receiver -> gameplay guards and later consumers. The [message audit](../meta-message-pipeline.md) proves conditional 2/4/2 routing widths and sixteen-slot local consumption, while explicitly separating the guarded single-player staging routine from the unclosed MP transport. Sixteen slots do not mean sixteen human players.

Retain operation-specific target scope and duplicate submission policy. Multiple coop peers executing the same script can submit the same mutation repeatedly. A callback receiving a synchronized notification does not make an arbitrary command issued from it synchronized. Client-local selection/current session, borrowed receivers and mutable path state also affect the selected target.

For a bridge, distinguish script invocation, command submitted, recognized receiver, accepted/applied state, serialized state and visible result. A successful Python runner result or a Lua wrapper with zero returns does not collapse those milestones. Existing unlock, economy and pause audits supply examples with different scopes and guards; their rules should be reused before broadening access.

## Effort/value decisions

| Investment | Decision for this pass | Why / next evidence |
| --- | --- | --- |
| Existing Python/module/event routes | Deep audit now. | Very high value: engine-owned conversion/subscription/execution already exists. Next: focused live switch/restore and passive event/argument acceptance. |
| Object identity/context/borrowed lookup | Deep selected audit now. | Shared prerequisite for object events and methods. Next: deletion/replacement and valid thread/reentrancy boundaries. |
| Configured modifier reader and schema families | Broad inventory plus one deep reader. | Low/moderate cost and useful diagnostics; avoids mistaking tooltip configuration for live effective values. Next: one high-value apply/remove/refresh chain. |
| Serialization and commands | Reuse and connect existing bounded audits. | A second full codec/transport reconstruction offers less immediate benefit than exposing known ownership/reset/authority distinctions. Next: a concrete outer component-load or command transport frontier. |
| New native host / unrelated language | Specify prerequisites; no unverified general invocation surface. | Justified for valuable missing operations after assessing existing Python/Lua paths. Full ABI, ownership, scheduling and teardown are still operation-specific. |

The curated catalogue now provides `native_contracts.py access TEXT` alongside function, field, edge and chain queries. Exposure categories such as observed-lua, static-wired and native-only-candidate deliberately describe evidence, not ready-to-call guarantees. The current [coverage/depth register](platform-coverage.json) makes the stopping choices and useful next proof explicit for other chats.

A corrected shared invariant is that the inspected context table spans 64 pointer slots, not the earlier stated 32. The [object audit](../object-component-foundations.md#correction-the-inspected-session-pointer-table-has-64-slots) supplies independent range arithmetic and a bounded indexed getter. The historical storage chapter/receipt stays immutable; current chain history and function follow-ups preserve the correction.

## Python continuation: what changes and how to extend it

Read the [current function comparison](../python-function-surface.md), [payload details](../python-event-payloads.md), [script-file routing](../script-entry-routing.md) and [binding extension architecture](../script-binding-extension.md) together. The native file dispatcher selects a Python fallback for non-`.lua` extensions independently of the console selector. A registered event property still needs a successful payload converter: camera has a copied scalar payload with named fields, whereas object-event converter/member coverage remains incomplete. The current [surface register](python-lua-surface.json) distinguishes shared names, dynamic-Lua-unresolved names and genuinely unclosed comparisons.

For a stronger scripting interface, reuse audited game services with separate argument/result adapters and a host-owned typed event broker. The extension chapter follows actual Lua tagged-value publication and Python typed descriptors, reference/error handling and a shared TextSource backend. It separates these Vanilla facts from proposed operation declarations, subscriptions and teardown. New interpretation does not change the historical runtime evidence or certify all registered callbacks.
