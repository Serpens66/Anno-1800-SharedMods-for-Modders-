# Script runtimes and existing Python bridges

Evidence status: **bounded static wiring and current shipped-source usage**, 2026-12-13. This extends [Lua access](../lua/api-and-timing.md) and [the binding catalogue](lua-binding-catalogue.md); their historical observations remain intact. Executable SHA-256: `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. RVAs are build-specific. [The receipt](baseline/evidence/script-runtime-bridges-20261213.json) pins current code/data, selected extracted scripts and actual Rizin/Ghidra outputs. No game process, interpreter switch, native call or script was executed.

## Result and value for mod authors

Python is more than historical names in this image. The installed game directory contains `python35.dll` (file/product version **3.5.2**, SHA-256 `77f7c39786ac5112d553afb3f31551cfc1a1c26e4b0425fff1c8c951e96ea82a`). The executable imports that library and exports real `PyInit_Anno6`, `PyInit_TextSources`, `PyInit_anno7`, `PyInit_rdmath`, `PyInit_scriptengine` and `PyInit_uiscenes` entries. A constructor-bound ScriptManager lifecycle target initializes CPython and publishes game objects. A separate input selector chooses an already constructed Python or Lua backend. The `anno7` module name is observed in this Anno 1800 image; it is not evidence about another game or Anno 117 support. DLL presence/version is file evidence, not proof which DLL is loaded by a live process.

For potential mods, the highest-value next acceptance work is the existing Python route and its already wired event lists. It can reuse engine-owned object conversion, context and callback dispatch. This does not automatically expose every native function, equalize Python and Lua overloads, or prove multiplayer authority. Adding an unrelated language would still need an adapter into these contracts; merely embedding another interpreter supplies none of the game bindings. See [events and update foundations](event-update-foundations.md) for the concrete Python event-list/native-callback connection.

| Access route | Established now | Remaining acceptance boundary | Relative benefit/cost |
| --- | --- | --- | --- |
| Existing Lua ScriptManager `SetEnablePython` registration | Captured Lua registry member plus exact one-Boolean wrapper and native input flag writer. | Live receiver/root lookup, switching and reliable return-to-Lua path. | High value, small focused runtime validation; no new interpreter needed. |
| CPython `Anno6.GameEvents` and `gameevents` | Actual module and global publication; shipped Python `.append` examples; native event audit separately resolves selected getters and callbacks. | Per-event payload/phase/lifetime/error handling and actual firing in the intended state. | High value for object/session observations and mod lifecycle. |
| `TextSources.TextSourceRoots` | Compiled module registration and publication into Python `__main__`; shipped benchmark uses it. | Individual receiver/member conversions, result types and state/MP scope. | High value for reusing existing features, moderate per-family audit. |
| Direct native backend or new native API binding | Exact current execution/ownership entry points identified. | Complete callable ABI, thread/context validity, cleanup and stable host ownership. | Higher effort; justified for valuable missing features after existing routes are assessed. |

## Feature audit and source boundaries

The complete relevant current `ActionExecuteScript` schema, template and exported default were read: the property has only `ScriptFileName`, the template composes Action and ActionExecuteScript, and the exported default is empty. There is no language-selector field in that inspected definition. This does **not** prove which interpreter every XML action uses. This audit follows the text-input selector; it does not claim the flag reroutes all XML/script-file entry points.

Complete current `data/script/system/__init__.py`, `stdoutcatcher.py`, `flow/__init__.py`, `flow/trigger.py` and `benchmark/bench.py` were read and fingerprinted. System imports Anno6 enums and installs a stdout object whose `write` calls `Anno6.Console.print`. The benchmark registers `Anno6.GameEvents.onSessionLoaded.append(...)` and `onCameraSequenceEnd.append(...)`, uses `TextSources.TextSourceRoots`, `game` and `session`. Flow is a separate Python helper with its own polling/action queue and sleep behavior; its existence is not proof that XML triggers execute through that helper. Bundled predefinitions/bytecode/library files are discovery evidence rather than a complete current API audit. Extracted archive/native build correspondence remains unestablished beyond their hashes.

The historical external loader's `start_script.py` interception is a different component. Nothing in this pass establishes that the integrated loader collects it or supplies modern mod startup. See [the historical boundary](../reference/loader-history-and-tests.md#historical-python-startup-versus-development-python).

## Owners, lifecycle and the input selector

Constructor `0x75E310` publishes the manager's `this+8` interface through a global and installs primary vtable **0x50D63B8**. Its slot `+8` points to **0x75E830**. The latter calls Python bootstrap **0x15EDCF0** with the Python backend from manager `+0x68`, then initializes Lua through `0x15F0560` using manager `+0x78`. The inspected lifecycle body does not gate the Python initialization call on EnablePython. Invocation/order of this component by every outer game/bootstrap phase remains outside this selected boundary.

| Origin | Offset | Bounded meaning |
| --- | --- | --- |
| ScriptManager | `+0x59` | Select Python for the inspected text-input route when nonzero. Constructor writes WORD `1` at `+0x58`, thereby initializing this high byte to zero. The low byte at +0x58 is distinct. |
| ScriptManager | `+0x68/+0x70` | Python backend object/control pair. |
| ScriptManager | `+0x78/+0x80` | Lua backend object/control pair. |
| Python backend | `+0x50` | Pointer to the 16-byte Python namespace wrapper. |
| Python backend | `+0x58` | Pointer to storage holding the saved CPython thread state. |
| Python backend | `+0x60` | Owned adapter supplied to bootstrap; its virtual methods participate in path/bootstrap integration. Complete interface ABI is unestablished. |
| Python backend | `+0x68` | Persistent wide path buffer passed to Py_SetPath; formatting call has bound 0x104. |
| Namespace wrapper | `+0/+8` | Retained `__main__` module and its `__dict__` object, respectively. |

These are partial storage maps, not declarations for arbitrary memory access. Teardown `0x75E670` clears the backend object/control pairs and releases shared ownership. That does not prove a global Py_Finalize policy or that one particular release destroys the last backend. No Py_Finalize import was found in the inspected current PE imports; dynamic/alternate shutdown remains open.

Input callback **0x75FDC0** reads manager +0x59. Nonzero tail-dispatches to **0x15EEE70** with backend +0x68; zero calls Lua execution `0x15F0CB0` with backend +0x78. The input string object is passed from RDX. A Python selector is not a request to initialize or replace the interpreter at that call.

The exposed Lua C wrapper **0x1589540** requires exactly one explicit argument with the inspected Boolean tag and returns zero Lua values. It calls setter **0x15895D0** with Boolean in CL. The setter builds the `EnablePython` expression; dispatcher **0x15899F0** requires token CRC `0xD177B746`, exactly one argument, nonempty converted text and a valid Boolean parse before writing manager +0x59 at `0x1589AA4`. Invalid token/count/conversion takes the non-success status path. This flag change has no native registration-success return to Lua.

The captured live Lua TSV establishes `registry.CScriptManagerTextSource*MT.SetEnablePython`, and `game.<metatable>.ScriptManager` is a captured receiver lead. A registry member does not on its own prove every guessed root expression, so this chapter does not prescribe an untested console switch/restore sequence.

## CPython bootstrap and actual module publication

**0x15EDCF0** takes backend RCX and an owned adapter pointer in RDX. It moves the adapter into backend +0x60 and performs the selected sequence:

1. Append built-in module initializers for `Anno6`, `rdmath`, `scriptengine` and `anno7` through the named import slot, and call **0xF8F600** to append `TextSources` with actual initializer `0x120A4E0`.
2. Ask the adapter's virtual +8 stage to run; set the module path through **0x15ED8F0**. That helper uses a configured-prefix/modules branch or fallback, appends `;./data/script/lib/site-packages`, writes the bounded wide buffer and calls Py_SetPath. This is not a promise that an arbitrary loose external `.py` path is importable through the archive loader.
3. Set Py_NoSiteFlag to 1, set the compiled frozen-module table, call Py_Initialize at `0x15EDDBA`, then PyEval_InitThreads at `0x15EDDC0`.
4. Store the PyEval_SaveThread result through backend +0x58, reacquire the GIL, and construct the namespace wrapper via **0x15ED6F0**. The latter imports `__main__`, obtains its `__dict__` and retains both.
5. Import `gameimporter`, `Anno6`, `anno7`, `rdmath` and `system`; publish selected objects/modules into the namespace. Named module-import and attribute errors have explicit exception paths; successful construction is not unconditional.
6. Call **0xF8F620** under a scoped TLS byte change to publish TextSources into the Python namespace, call the adapter virtual +0x10 stage, restore the byte and release the GIL.

The real exported **PyInit_Anno6 at 0x15E8890** calls Py_GetVersion, checks the `3.5` prefix and the following non-digit condition, creates a module named `Anno6` through PyModule_Create2, then invokes registration body `0x15E89C0`. Failure produces a version error or internal module-allocation error. Neither a string match nor the export name alone is used as the publication proof.

Publisher **0x15EE240** receives backend RCX and a pointer to the imported Anno6 module in RDX. It builds native-backed objects and calls PyObject_SetAttrString. The selected associations are:

| Anno6 module attribute | Python `__main__` name | Scope established |
| --- | --- | --- |
| Console | console | Instance publication and retained Python reference operations. |
| Game | game | Instance publication, not all Game method contracts. |
| GameEvents | gameevents | Same native-backed event-registry family; event-specific wiring is in the event audit. |
| Session | session | Session facade publication, not stable cross-session object lifetime. |
| Logger / Render / Utils / Debug | logger / render / utils / debug | Selected publication names; complete member and side-effect audit remains open. |

At `0x15EE5FF`, RCX is the actual Anno6 module, RDX the `GameEvents` literal and R8 the converted native-backed object. At `0x15EE6BC` the lower-case object is assigned to `__main__`. This closes a real namespace access route. Helpers and native methods still require their own parameter/context contracts.

**0x126AF00**, reached under GIL helper 0xF8F620, imports `TextSources`, attaches the converted `TextSourceRoots` instance to that module and publishes the module into `__main__`. The old TextSource metadata describes that engine binding family; a matching member spelling does not establish Python/Lua argument equivalence or availability on every receiver.

## Executing a line: arguments, results and error boundaries

Python input **0x15EEE70** receives backend RCX and a narrow native string object in RDX. It acquires the GIL, establishes scoped engine context/participant helpers, creates Python Unicode from the input, retains the namespace dictionary and passes that dictionary as **both globals and locals** to **0x160D0E0**. This gives successive lines a shared namespace on the inspected route; it is not evidence that the namespace persists over save/game teardown.

Runner 0x160D0E0 receives result storage RCX, source Python-object wrapper RDX, globals wrapper R8 and locals wrapper R9. It converts the source to a narrow string and calls PyRun_StringFlags with start value **0x101**, globals, locals and null compiler flags. CPython's [v3.5.2 compile.h](https://raw.githubusercontent.com/python/cpython/v3.5.2/Include/compile.h) identifies 257 as Py_file_input. This is statement/file-input grammar, not a Lua expression evaluator. A null result enters the exception-helper path; a normal result is retained in the output wrapper.

The outer function handles reference-count cleanup, GIL release, context restoration and a selected exception cleanup path returning AL=0; the normal return is AL=1. These Boolean returns describe this execution routine, not whether a delayed gameplay command completed or all peers accepted it. Engine context restoration preserves the existing sentinel/type rules; it is not a guarantee of harmless invocation from an arbitrary external thread. The GIL protects interpreter execution, not every game object's thread or multiplayer contract.

## Bridge priorities and remaining evidence

A useful next live acceptance sequence is to identify the actual console receiver and reversible interpreter selection, inspect `__main__`/module members, then observe one already shipped session event and one candidate object event with arguments recorded. Those are validation requirements, not tests performed here. Returning to Lua needs a demonstrated path; Lua syntax cannot simply be assumed to work after the input route has selected Python.

For broader access, prefer the existing registered namespace and event families where their contracts suffice. A native adapter is warranted when a valuable feature has no suitable existing binding or when an existing binding's conversions/lifetime are insufficient. Such an adapter needs hash-bound targets, validated owner/context, correct conversion and result ownership, callback removal, teardown and a command-specific synchronization policy. Adding an interpreter alone does not close those contracts.

Still open: live console switching/restoration; all backend initialization/teardown ordering and finalization; archive importer restrictions; all Python method overloads/conversion rules; event-specific payload/lifetime/error behavior; complete save/load namespace policy; multiplayer authority; and safe direct calls from another host. These are explicit next frontiers. The old external Python loader and a successful offline development Python run are not current game-side acceptance evidence.
