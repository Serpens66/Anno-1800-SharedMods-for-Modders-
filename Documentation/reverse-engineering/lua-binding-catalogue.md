# Lua binding catalogue from the installed build

The two local Vanilla copies of `textsourcelist.json` are byte-identical (458,442 bytes, SHA-256 `27804fb0873011d73e514e4200b65643595d5ae2e91f1ea8202e243b94e47dec`, extraction file timestamps 2021-08-24). The community guide describes it as old and records a separate in-game metatable dump. That dump does not expose native C-function argument types. [Community dump and method](https://anno-mods.github.io/modding-guide/Scripting/ENUMs.html)

## Extract registrations from the executable

From the Documentation folder, with `pefile` installed in the selected Python environment, run:

    python -B tools/extract_lua_bindings.py

The tool reads `gamePath` and writes `lua/lua-bindings-static.json` below the configured output directory. Use `--exe` to select an explicit executable. The extraction is specific to the SHA-256 recorded in the [native logging example](native-call-logging.md#verify-the-target). The tool checks the hash before applying the analyzed Lua C API addresses and instruction patterns.

| Entry kind | Machine-code evidence |
| --- | --- |
| `direct-c-function` | The registration writes a native code pointer and Lua function tag `0x16` before assigning the named field. |
| `c-closure-field` | The registration pushes a C closure and immediately stores it under the named field. |
| `field-followed-by-c-closure` | The field is assigned and the registration immediately pushes a C closure. This pattern occurs in property setup. The wrapper address is an adjacent registration lead. |
| `field-assignment` | A Lua field is assigned by name. Its value kind is unknown. This includes aliases, fields, and function registrations that use different instructions. |

Each entry records the name reference and registration function as RVAs. Where the same registration function sets up a named metatable matching the observed instruction pattern, its name is reported as a candidate. Uniqueness of a candidate within that function does not establish a public call path. The file preserves repeated names at different registration sites. It contains evidence for `RegisterTriggerForCurrentParticipant` as a direct C function, `PlayerHasLostTargetShip` in the closure pattern, and field assignments for `GetCurrentParticipantID` and `setDebugTextSource`.

The current extraction found 3,210 direct C-function registration sites plus 376 named C-closure registrations. For an example absent as a quoted identifier in the old JSON, the new index places `GetConditionQuestArea` near `RegisterTriggerForCurrentParticipant` in the same registration function. The name comparison does not date the addition of a function.

The JSON is an index for investigation. It does not have the old catalogue's schema or type metadata. Some calls are dynamically exposed. Some statically found names are inaccessible in a given Lua state. The extraction gives no completeness claim for either Lua or the game's text-embed language.

For multiplayer classification, the [native command audit](lua-multiplayer-audit.md#follow-a-command-in-the-executable) follows registration leads through argument and receiver-specific branches to message producers, receivers and direct state writes.

## Enumerate the live Lua state

The [runtime script](dump-lua-bindings.lua) inventories named metatables in the Lua registry when accessible, then `ts`, `game`, `session`, `system`, `event` and remaining objects reachable through raw global table entries. It follows raw metatable tables and records dynamic `__index` sites without invoking their lookup functions or any enumerated game command. To capture a controlled test, load the script in the game console with an absolute path:

    assert(loadfile("C:/path/to/dump-lua-bindings.lua"))("C:/path/to/anno-lua-bindings.tsv")

The script can also run via `dofile`, with default output `logs/anno-lua-bindings.tsv`. An explicit output path should be in the local research output directory and is overwritten by that run. Use separate files for each state sampled, such as the main menu and a loaded single-player session. The TSV records functions, aliases for already visited tables/metatables, and dynamic lookup sites. It does not query property getters, enumerate objects returned by calls, infer C signatures, or prove that a command works in all contexts. Compare the runtime rows with the static catalogue before using any candidate. The script was checked with standalone Lua and run in Anno by Serp on 2026-12-12. The TSV captures 3,581 C-function paths and nine Lua function paths. The original TSV's SHA-256 and the capture's comparison counts are recorded below.

## Compare names and inspect parameters

Run from Documentation with `pefile` and Capstone available after generating the static index:

    python -B tools/compare_lua_bindings.py --runtime lua/anno-lua-bindings-live.tsv

Omit `--runtime` for the static comparison. The comparison parses the old Vanilla JSON after repairing invalid backslashes in memory and writes `lua/lua-bindings-missing-from-old.json` in the configured output directory. With a runtime file it also writes `lua/lua-bindings-live-parameters.tsv`, with the observed path, old catalogue status, argument checks, native signatures, reference RVAs and [multiplayer status](lua-multiplayer-audit.md#multiplayer-status-for-the-live-dump). It prioritizes exact-name gaps and marks possible getter or setter spellings of existing members separately. Paths already in the old catalogue follow at the end of the TSV. Only a shared metatable and exact name count as a scoped runtime-to-static match. Global exact-name matches are leads. Runtime-only names without a scoped registration match are retained separately. The runtime alias `ts.<metatable>` → `registry.CRootTextSource*MT` identifies the root that the native metadata calls `TextSourceRoots`. The old JSON describes root aliases among the classes they return.

The same comparison writes `lua/lua-bindings-multiplayer-synced.tsv` with the command, receiver, Lua arguments, known target scope and name flag for each `sync_message_path` result. Use the full TSV to inspect the supporting native path or to find unresolved commands.

The compared live TSV from 2026-12-12 contains 813 game function paths with neither a known exact entry nor a probable old accessor alias. Of these, 449 have evidence from Lua checks, Lua stack conversions, embedded source, or a Vanilla Lua caller. A further 310 have only native metadata or a parallel engine binding signature. The remaining 54 have no supported signature in this pass. A blank Lua-argument column indicates an unknown Lua contract. `(?)` indicates one argument of unknown type. For wrapper checks, `()` indicates a verified zero-argument check. For stack conversion or Vanilla usage, it describes a call with no consumed or supplied arguments respectively. These last two cases do not prove an arity rejection rule.

The local capture `anno-lua-bindings-live.tsv` has SHA-256 `f9df6f118b2471d58c97458e1db45b8777f137e8b34b83df9a340522828d1145`. It records the Lua state encountered in that run. The game state and active modifiers were not independently recorded.

The parameter evidence comes from two independent locations. The Lua C wrapper sometimes checks the exact argument count and primitive type before reaching an overload error. Where the comparison recognizes that control flow, it records the check addresses. Unknown arguments remain unset. The executable's Python/TextSource binding metadata supplies additional signature fragments and, where recoverable, undecorated C++ function pointer types. These describe that registration interface. They may help explain Lua wrappers with the same class and member. They do not prove that either interface accepts the other's argument conversions, overload list or calling syntax.

The follow-up [script-binding inspection](../tools/inspect_script_bindings.py) searches executable name references for the 258 previously unresolved paths. It recovered Lua argument evidence for 44 and found parallel native signatures for another 160. These latter signatures stay in the native column, since the registrations only share the member spelling and the engine interfaces can diverge. The inspected Lua wrappers include compiled stack conversions, such as `game.rotateCameraAroundObjectGUIDWithDuration`, which consumes a number converted to an integer, two further numbers, and a truth value. An inline truth conversion accepts other Lua values with their usual truthiness. The embedded scheduling script at RVA `0x5090930` supplies the exact source parameter names for four `system` functions. Current Vanilla callers separately demonstrate signatures for the benchmark and automation functions listed in the TSV's source column. No additional game function was invoked during this follow-up.

For example, the Lua wrapper for `GetAdditionalOutputAmount` checks for one integer argument. Its exact name is absent from the old JSON. `GetConditionQuestArea` is a possible getter spelling of a known old alias. The Lua wrapper checks for one string argument, while the corresponding native pointer takes a string and returns an `AreaID` structure. Neither entry was invoked by the inventory.

`CGamepadActionManagerTextSource.GetGamepadButtonTooltip` and `GetGamepadActionTooltip` have no old exact name or matching accessor alias in that class. Both Lua wrappers check for one string. The same TextSource family uses the button token `LS_all` and the action token `IncreaseGameSpeed` in the extracted English text file (lines 5 and 17, also present in the main assets at lines 2702430 and 2702484). These examples supply argument meaning for the text-embed calls. The Lua wrappers establish the string type.

## Export only the remaining TextSource additions

The [delta generator](../tools/write_textsource_delta.py) reads the enriched TSV and writes `lua/textsourcelist-neuerungen.json`. The output is grouped by TextSource class and contains aliases, return types and argument types. Argument names such as `arg1` identify positions when the actual name is unknown.

The export compares the current class with the old Vanilla `textsourcelist.json` and treats `Get` and `Set` spellings of the same old member as aliases. It excludes a member exposed in another class when the member name and direct Lua wrapper both match an old entry. Different classes can legitimately expose unrelated members with the same name.

The original export yielded five entries because it also excluded matches from a historical community dump and matched names across unrelated classes. The corrected export uses the Vanilla JSON as its baseline. It contains 447 entries across 85 classes for the recorded live dump. A single native signature can fill unknown argument types where the Lua check is missing, with the evidence marked in `Comment`. An absence from the old JSON does not establish the game update that introduced a binding.
