# How the existing script bindings can support extensions

Evidence status: **bounded current native wiring, with a separate proposed extension contract**, 2026-12-13. This chapter complements [runtime ownership and publication](script-runtime-bridges.md), [Python API comparison](python-function-surface.md), [events](event-update-foundations.md) and [object/context foundations](object-component-foundations.md). The executable SHA-256 is `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`; RVAs below belong to that image. [The receipt](baseline/evidence/script-binding-extension-20261213.json) pins current source hashes, independently decoded instructions, original import-name cells and actual Rizin/Ghidra outputs. No game, interpreter, native function or event was executed.

The useful reuse boundary is the **game service and its context**, with a separate adapter for each language. Python and Lua already reach common TextSource backends, but have different argument validation, publication, object ownership and callback conversion. Embedding another interpreter, or changing the existing text-input selector, does not create these adapters.

## Audit scope and reading boundaries

The complete current ActionExecuteScript schema, owning template and exported default were re-read: one `ScriptFileName` property, Action+ActionExecuteScript template composition, empty exported filename and no language-selector field. Complete `system/__init__.py`, `benchmark/bench.py` and `benchmark/bench.lua` were also read. The Python benchmark imports Anno6, appends handlers, uses TextSources and publishes benchmark/session operations; the Lua benchmark expresses the same workflow through `game`, `session` and `event`. These files establish real intended usage, including event payload field spellings; they must not be executed merely to enumerate an API because they alter benchmark/session state and can quit the game. The extracted archive's build has not been independently matched to the installed native image.

Source field spellings are not proof that every historical callback signature is still accepted. In particular, the scalar camera callback in legacy `bench.py` conflicts with the object-based current `benchmark.py`/native payload route examined in the [payload chapter](python-event-payloads.md). Use that current producer/converter audit for callback parameter contracts.

The native audit here follows the complete selected registration helper, its callable descriptor, one actual typed invocation and the Lua value/field helpers. Existing runtime and event dossiers supply their already bounded lifecycle facts. This does not certify every generated signature, the whole Boost.Python implementation, unrestricted module injection, or a deployable plugin SDK. Function names here are descriptive analyst labels, unless an actual registered name is quoted.

## Three independent layers

| Layer | Current evidence | Consequence for an extension |
| --- | --- | --- |
| Entry and execution | ScriptManager owns both backends. Its selected console/text route reads EnablePython; Python bootstrap and Lua initialization have distinct lifecycle stages. Script-file routing is a separate entry path. | Determine which state and entry path runs the mod before choosing its registration stage. A selector write does not register new functions or events. |
| Language adapter | Lua publishes tagged values, native functions and metatables. Python creates typed native-call descriptors and Python objects, then assigns attributes. | The same engine feature needs two adapters if both languages should expose it. Their result and error representations must be designed explicitly. |
| Game operation | Existing wrappers can build TextSource receiver/member/argument paths, compile them and dispatch into native managers. Other APIs invoke dedicated game services. | Reuse the proven receiver and command route. Interpreter execution and GIL ownership confer no simulation authority or multiplayer synchronization. |

Read [the runtime chapter](script-runtime-bridges.md) for the exact manager/backend offsets, CPython initialization, saved thread state, GIL scope and retained `__main__` namespace. The native ActionExecuteScript file dispatcher must be considered separately from the input selector; an extension should not assume EnablePython determines a filename's language.

## Lua registration: a tagged-value API, not just a function pointer

The selected backend initializer `0x15F0560` obtains a new Lua state through `0x408A300`, stores it at backend `+0x60` at `0x15F061B`, and constructs an owned `0x28` reference bundle at backend `+0x68`. The bundle contains the state and two registry-reference wrappers, initially using index `-2`. It initializes library entries through `0x4086790` and removes the returned stack value at `0x15F0875`. The selected initialization contains the actual library names `base`, `package`, `coroutine`, `string`, `table`, `math`, `io`, `os`, `debug` and `utf8`; subsequent stages publish `rdsdk` logging entries `log`, `logInfo` and `logError` and load `json.lua`. This is native initialization evidence, not proof of unrestricted file/network/import access in a live mod state. In particular, filesystem access cannot be called a Python-only advantage merely because Lua is a smaller language.

| Helper RVA | Observed inputs | Bounded behavior |
| --- | --- | --- |
| `0x4087290` | RCX state, RDX native function pointer, R8D upvalue count | Count zero writes function pointer and tag `0x16` into a 16-byte stack value, then advances top. Nonzero creates a GC-managed closure, stores count at closure `+0xA`, function at `+0x18`, copies the top values into captures and pushes closure tag `0x66`. |
| `0x4087680` | RCX state, **RDX pointer to a target TValue**, R8 narrow field name | Interns the name; table-tag `0x45` fast path finds an existing slot, runs the selected GC barrier when required and assigns the popped value. Otherwise it prepares name/value operands and delegates general assignment to `0x409FB10`. |
| `0x4086790` | RCX state, RDX name, R8 native library opener | Looks up the loaded-module entry; if nil/false, calls the opener with name through the VM and requests one result, caches it and publishes the named global. The caller still accounts for the result on its stack. |
| `0x4084FD0` | RCX state, RDX registry/metatable name | Keeps an existing truthy named registry value and returns zero; otherwise creates and names a table, stores it in the registry and returns one. This alone does not install all `__index`/`__gc` policies for a native object class. |
| `0x40871A0` | RCX state, RDX string or null | Interns and pushes the string, or pushes nil for null; advances top by 16 and may take a GC step. Nonnull return points at the interned string data. |
| `0x4087F90` | RCX selected state | Calls `0x409F3B0`; an `int3` follows if it returns. This error-transfer shim has no ordinary successful-return path in the inspected body. Full protected-call/long-jump and cross-language unwinding contracts remain unestablished. |

These are observed register/dataflow contracts, not safe public prototypes. The extractor's internal discovery label `LUA_SET_FIELD` for `0x4087680` must not be read as proof of the public `lua_setfield(lua_State*, int index, const char*)` ABI: its second argument here is a **value address**, not an integer stack index. Copying an assumed stock Lua C API declaration onto this RVA would pass the wrong representation. The same caution applies to allocator, registry references, error transfer and a host's compiler/runtime boundary.

The nonzero-upvalue path is an important evidence trap. PE unwind metadata splits this one logical routine at `0x40872D2` and again before the final copy loop. The complete reviewed reachable span is `0x4087290..0x408736D` exclusive, containing both returns. Reading only the first unwind fragment would falsely suggest that the function has no closure-capture implementation. Invalid/negative/excessive count behavior and maximum capture limits were not established and must not be inferred from signed register width.

## Python registration: a typed callable and conversion pipeline

An actual current registration at `0x1224926..0x1224961` binds `GetAdditionalOutputAmount`. It stores target `0x170E3B0`, passes a pointer to that target in R8, the exact name in RDX, the owner wrapper in RCX and a pointer to byte `3` in R9, then calls `0x12925E0`. This is stronger evidence than an unused method-name string.

For this **one-int32-argument, int32-result** generated binding:

1. `0x12925E0` receives the owner wrapper, literal name, pointer to target and pointer to a policy byte. It obtains existing owner/name-related metadata and calls descriptor factory `0x1322D60`. The binder is signature-specific; these observations do not make it the universal registration entry for arbitrary overloads.
2. The factory stores native target at descriptor `+0x38`, typed invoker **`0x13317F0`** at `+0x30`, copied name at `+0`, policy byte at `+0x58`, owner object at `+0x68` and an additional object reference at `+0x70`. It hands the descriptor to existing helper `0xF1AF0`, with signature-related metadata, and returns a Python wrapper. That helper's whole internal converter/overload implementation is not promoted into a callable SDK here.
3. The binder handles Python object/reference conversion, increments retained references, decrements temporaries and calls the type's deallocator through `object->type+0x30` when a reference reaches zero. It publishes the callable at `0x1292795` through original import cell **`0x4EC7490` -> `PyObject_SetAttr`**, using an attribute-name object. It is not the `PyObject_SetAttrString` path used by some earlier namespace publications.
4. Nonzero publication status or failed wrapper conversion branches to the existing Python exception/error-translation path (`0xED210`, then `0x43D48F4`). Successful return yields the original owner wrapper after reference cleanup. A registration call is not a blanket Boolean-success API.

The typed invoker closes the argument/result side of this example:

| Stage in `0x13317F0` | Actual flow | Limit |
| --- | --- | --- |
| Convert argument | It passes an int32 output slot, the argument object and policy bit `0` to helper `0x13A5C70`. | The full accepted Python types, overflow behavior and meaning of other policy bits remain open. Byte `3` is not named as a permissive/strict setting without that audit. |
| Reject conversion | False skips the native target and writes wrapper value `1`. | This is an internal sentinel, **not** a proved Python-visible integer return or final exception class. Its outer consumer determines overload/error handling. |
| Invoke native target | It loads descriptor `+0x38`, places the converted int32 in ECX and calls it indirectly at `0x133184D`. | Calling this target outside its established TextSource/context path is not authorized by knowing its machine signature. |
| Convert result | It sign-extends returned EAX into RCX and calls original import cell **`0x4EC7388` -> `PyLong_FromSsize_t`**. | The result is a signed int32 widened for Python; the method does not thereby gain arbitrary-precision engine quantities. |

The original import cells are pinned with their file hint/name entries. The current PE also has rebuilt import structures; this chapter makes no claim that an original file cell already contains a usable live pointer before loader fixups.

GIL handling is outside this small signature adapter. Existing execution and native-to-Python event adapters explicitly acquire/release it, as documented in the runtime/event chapters. Finding no GIL call inside a generated callable is not evidence that native code may invoke it from any thread. GIL ownership also does not select a game session, retain a GameObject or enter a synchronized simulation command phase.

## A concrete shared backend with different frontends

The Lua registration near `0x1704BB1` places native wrapper **`0x17081B0`** on the stack, tags it `0x16`, points RDX at the target value and calls `0x4087680` with `GetAdditionalOutputAmount`. That wrapper checks one explicit integer argument, narrows it to the native width and calls **`0x170E3B0`**. The Python registration described above ultimately calls that same **`0x170E3B0`**, through its typed descriptor/invoker. See [modifier/effect foundations](modifier-effect-foundations.md) for the actual product query and [object/context foundations](object-component-foundations.md) for receiver/path compilation.

This establishes `two language adapters -> one native query builder`, not two different engine features. `0x170E3B0` builds an existing TextSource query, including the selected receiver/path state and argument conversion. Existing compiler `0x7339B0` consumes those path records; it is not itself a universal job queue, asynchronous scheduler or authorization service. Python and Lua may differ in conversion acceptance and exception presentation while querying the same game result. To add a feature, first identify whether an existing backend already performs the required operation. Its missing language binding can then be smaller than a new game implementation.

## Events: reuse the typed producer, preserve lifetime rules

The existing event route is already more than a name-to-callback dictionary. Python named getters acquire/create an event wrapper, lazily register the correctly typed native closure and return a retained Python list. A selected native invoker takes the GIL, converts its event payload and calls handlers. Lua's existing `event.On...` route uses event-specific native adapters and may deliver different argument representations. See [the full event audit](event-update-foundations.md) and the [payload comparison](python-event-payloads.md) for selector IDs, fields and current frontiers.

Adding a new native event to a richer scripting API therefore requires all of: actual producer and phase, typed registry/key, wrapper registration and unregister path, payload conversion, language publication and lifetime ownership. An XML `SimpleEventType` value or a newly invented Lua table/Python list does not connect a producer by itself. Existing Python internal selector IDs also differ from the XML dataset IDs.

Two current facts are especially relevant for an extension design. First, the inspected native emitter can copy 32-byte callback descriptors before dispatch; that is a shallow copy and does not retain captured receiver objects. Second, the selected Python invoker iterates a list using an initial count rather than a demonstrated immutable handler snapshot. Empty-list emission can detach the native wrapper; a later append to a cached alias is not guaranteed to re-arm it until its accessor is reached again. The selected deleting destructor does not independently prove a complete unregister-before-destroy global ordering. Do not model these existing lists as permanent subscription tokens or derive arbitrary unload/reload safety from them.

## Proposed extension contract, separate from Vanilla facts

The following is a design for future implementation work, **not existing API names, a completed host or a verified binary patch plan**. The current audit supports its division of responsibilities; implementation still needs a focused audit for each exposed operation and the chosen installation/unload phase.

| Component | Proposed responsibility | Existing pattern to reuse |
| --- | --- | --- |
| Shared game service | Resolve a validated receiver/session, invoke one audited query or command route, return an owned result or explicit failure. | Shared TextSource query builder and command/context foundations. |
| Language adapters | Convert arguments with documented widths/namespaces; check lifecycle; call the shared service; convert result and failure for that language. | Lua checked C wrappers and Python typed callable/converter descriptors. |
| Additive publication | Publish a mod namespace/table/module after the corresponding VM and required game roots exist. Keep initialization separately repeatable per VM generation. | Lua state/registry initialization and Python module/namespace publication are distinct. |
| Event broker | Own one correctly typed native subscription, copy the necessary payload into owned data and dispatch separately into registered language handlers. | Typed producer/registry/wrapper bridge, without assuming all payloads have identical layout. |
| Subscription ownership | Issue a mod-owned token; remove only that owner's handlers; detach native closure before target destruction; make release idempotent. | Existing unregister path, supplemented by an explicit host lifecycle contract. |
| Teardown and reload | Stop admission, detach subscriptions, drain/cancel permitted deferred work, release Python references/Lua registry refs in valid interpreter scope, invalidate generation-bound handles. | Existing backend/shared ownership and the documented incomplete global teardown frontier. |

A shared operation declaration should contain a stable name, query/command distinction, receiver kind, session/participant scope, parameter types/widths/namespaces, return representation, error cases, valid game phase, synchronization contract and lifetime. For object parameters prefer a validated ID/handle over handing a script a raw borrowed native pointer. A request accepted for later execution needs a copied request/result contract; retaining a temporary TextSource path vector or event-stack pointer is not such a contract.

For events, define the callback's payload fields and ID namespaces, occurrence phase, whether delivery is immediate or queued, reentrancy/mutation behavior, handler ordering, error isolation and subscription teardown. A proposed host should choose handler snapshot/deferred mutation deliberately and retain target ownership through delivery. The current shallow descriptor snapshot and mutable Python list do not supply those guarantees automatically.

Keep the engine service independent of interpreter-specific wrappers. Then Lua and Python can expose the same new engine operation with useful language-specific syntax, and a future third language can use that service without duplicating engine reverse engineering. For example, an operation declaration could generate documentation plus both argument adapters; its implementation would still need the exact receiver/command audit. A schema generator cannot discover missing session or simulation authority from parameter types alone.

There are two materially different Python-host routes: integrating with the game's existing typed registration infrastructure, or building a separately owned adapter that publishes its own Python objects through a compatible host interface. The first can reuse converters but inherits undocumented descriptor layouts/compiler/exception contracts; the second needs its own conversion and lifetime code. This chapter does not choose a working injection technique or assert that one stock DLL export provides an install/uninstall lifecycle. Likewise, a Lua host must use verified APIs for this exact VM and own its references; knowing the internal named-field setter's RVA is insufficient.

## Narrow next audits that make implementation reviewable

1. Finish one read-only operation end to end in both adapters: receiver validity, int conversion/overflow, false/missing receiver behavior and result comparison in the same game state. `GetAdditionalOutputAmount` is an existing shared-path example, not a proposal to duplicate it.
2. Audit the selected Python int converter `0x13A5C70` and outer descriptor-invoker/error consumer before promising coercion or exception semantics. Audit other signature-specific binders independently for strings, vectors, objects and void returns.
3. Establish an actual additive registration phase for each VM and a complete unregister/teardown phase. Existing initialization is evidence for sequencing; no universal mod startup/unload hook was certified here.
4. For one useful missing event, trace producer -> typed registry -> native ownership -> payload -> both frontends. Test callback removal/reentrancy and session unload separately from initial subscription.
5. Before exposing a mutator, prove its simulation phase, command receiver and multiplayer execution/replication route. Interpreter choice and GIL behavior cannot replace that proof.

These steps preserve a broad reusable baseline while making each future bug fix or extension a smaller feature-specific investigation. The receipt and dossier fragment record what is closed statically; all acceptance/runtime and host-lifecycle frontiers remain explicit.
