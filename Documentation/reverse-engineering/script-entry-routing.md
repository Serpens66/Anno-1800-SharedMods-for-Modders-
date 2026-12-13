# Script files, XML actions and language routing

This continues the [runtime bootstrap audit](script-runtime-bridges.md) and [binding extension audit](script-binding-extension.md). Identity: PC build 18.4.1412158.165275, full executable SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Addresses below are RVAs. [Portable evidence](baseline/evidence/script-entry-routing-20261213.json) pins current native bytes and current extracted XML sources. Static routing is established; no Python file was executed in the game.

## Two independent language selectors

`SetEnablePython` controls the text-input path through script-manager byte `+0x59`; it does not initialize Python, translate Lua code, or add bindings. The current native file dispatcher `0x75FB20` instead extracts the filename extension with `0xBD9E0`, compares it against the UTF-16 literal `.lua` at `0x50C5960` using `0xC0780`, and takes these branches:

| Comparison | Backend | File reader | Later executor |
| --- | --- | --- | --- |
| Equal to `.lua` | script manager `+0x78` | `0x15F1DD0` | `0x15F0CB0`, fourth argument byte zero |
| Non-equal | script manager `+0x68` | `0x15EF1D0` | `0x15EEE70`, the already audited Python text runner |

The entire dispatcher reads neither `+0x59` nor the console text selector. A lower-case `.py` filename therefore statically reaches Python even without changing that selector. The non-Lua branch is a fallback, not an explicit `.py` whitelist: unrelated/empty extensions also select it, without establishing valid files or successful execution. Upper-case extension comparison and filesystem/package policy remain unqualified; do not assume case folding.

## XML to file execution

The complete current `ActionExecuteScript` schema defines only `ScriptFileName`, datatype `FileName`, described as the script file to execute. The template owns `Action` and `ActionExecuteScript`; the current defaults contain an empty `ActionExecuteScript`. It is not a new function asset with a language field.

A streaming full main-assets scan found one direct `ActionExecuteScript/ScriptFileName`: owning asset GUID `100128`, template `TriggerQuest`, with `data/dlc11/scenario03/sessions/maps/scenario_03_colony_01/scenario_03_start.lua`. No direct Python example occurred in that scan. This establishes current shipped use for Lua and native reachability for Python separately. Inherited/generated assets, other databases and runtime mod results are outside this count.

Native config binder `0x204D0C0` binds the `ScriptFileName` named field to configuration `+0x10`. Runtime action serializer `0xA9C840` binds `ScriptFileName` to action `+0x40` and delegates the parent codec; a legacy read branch also aliases that storage. `0xA9C8C0` is located by its `CActionExecuteScript::OnExecute` diagnostic, obtains the path through the native object interface, constructs a wide filename and calls `0x75FB20` at `0xA9CD35`. It passes `R8B=1`. An earlier optional branch tests action byte `+0x35`, but both paths join the file dispatch; its public semantic name is not assigned here.

The minimum property fragment for a later isolated test is:

    <ActionExecuteScript>
      <ScriptFileName>data/your_unique_mod/scripts/probe.py</ScriptFileName>
    </ActionExecuteScript>

This is a property fragment, not a complete trigger or ready-to-install mod. The owning action/trigger, resource packaging, execution timing and Python initialization must be checked for the concrete task. No new GUID allocation is needed to describe this route. Do not copy the path literally into another mod.

## File-reader contracts and failures

| Function | Inputs established at this boundary | Outcome and limits |
| --- | --- | --- |
| `0x75FB20` | RCX script manager; RDX native wide filename object; R8B option forwarded only to Python | Preserves backend boolean result in AL; caller ABI not a public script API |
| `0x15EF1D0` | RCX Python backend; RDX wide filename; R8B option | Read source, call `0x15EEE70`, return its boolean; open failure logs and returns false |
| `0x15F1DD0` | RCX Lua backend; RDX wide filename | Read source, construct diagnostic/chunk text, call `0x15F0CB0` with R9B zero; return AL; open failure returns false |

Both readers zero their result before testing unsigned `(file_size - 1) <= 0xFFFFE`: only **1 through 1,048,575 bytes** reach the selected source executor in this path. Zero-length or larger files skip execution and return false. This is a bounded native file-reader limit, not a general language/compiler limit. Reads use the existing virtual/native file abstraction; arbitrary host disk access is not proved by these addresses.

Python reuses the already audited runner and thus the shared `__main__` namespace and GIL-scoped CPython execution. File selection does not imply isolated modules, automatic `__file__` assignment, hot reload or a fresh interpreter. The extra option gates a post-read path-helper operation at `0x15EF393`; its user-facing meaning is unresolved. Do not label it execute-once, caching, deletion or a synchronization flag.

The Lua runner is a larger native routine with additional context/error paths. This continuation establishes its file call site, source/name arguments and zero fourth option only; it does not claim a complete audit of every branch in that runner. Neither path establishes save restoration or multiplayer command authority.

## Use when extending scripting

Keep file dispatch, interpreter lifecycle and API registration distinct. A custom API can be installed into an existing initialized runtime without replacing the file selector. A custom host can also expose the same verified game operations to both languages. Existing event/type conversion and ownership rules must still be implemented; language syntax alone cannot make arbitrary engine memory safe to call. See [the concrete extension seams and proposed architecture](script-binding-extension.md) and [the function delta](python-function-surface.md).

Remaining work: live packaged `.py` acceptance and error logging, repeated execution/global reuse, save/session restart, option semantics, exact path policy, uppercase extensions and peer/authority behavior. Nothing here authorizes a live hook or game installation change.
