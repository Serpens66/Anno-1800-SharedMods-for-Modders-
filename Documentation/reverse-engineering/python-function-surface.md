# Current Python function surface and the Lua comparison

This audit checks the current executable SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, current extracted scripts and the recorded passive Lua capture. It adds a bounded native registration inventory and selected parameter/state traces. It does not activate Python, invoke any native API or certify multiplayer behavior.

## Read the comparison correctly

The [portable inventory](baseline/python-lua-surface.json) contains **155 named bindings with recovered prototype metadata** from current `Anno6` registration `0x15E89C0`. These include function and property bindings. It records exact registration, binder and prototype-reference RVAs, recovered callback pointers when resolved, and the scoped Lua comparison. It is intentionally not an exhaustive Python catalogue: reusable-string/indirect binding patterns, `anno7`, `uiscenes`, `rdmath`, `scriptengine` and the much larger TextSources family are not fully inventoried here. Missing prototype metadata is not evidence that a name is unavailable. The registration-owner dossier covers only these selected binding associations. Its native unwind extent is `[0x15E89C0,0x15ECCC1)`; an exact byte digest for that extent does not certify every registration branch, parameter conversion or its complete ABI.

Of these records, **127 names** also appear on the corresponding current Lua receiver: Game 50, Session 48, UI 24, Net 2, Render 2 and Console 1. **21** have unresolved dynamic Lua lookup (17 GameObject methods and 4 Logger filters). **7** are absent from this scoped exact-name capture: Console.print, Game.registerTrigger and five Utils members. These are comparison categories, not seven proven Python-exclusive engine capabilities. Other current registration names without recovered prototype metadata are deliberately excluded from these counts.

The Lua capture explicitly marks `_G.GameObject`, `_G.Logger`, `_G.net`, `_G.ui`, game and session as `dynamic-index`, whose lookup was not evaluated. Exact-name matches are real observations, but missing matches cannot exclude dynamic members or alternate TextSource paths. In particular, historical `condition.changeOwnerOfSelected` must be kept separate from the current Python `utils.changeOwnerOfSelected`; a current equivalent Lua root/alias is not established by this capture.

The shipped `data/script/predefs/anno6.pypredef` is a small editor stub with Console/Game/Session/UI and example Cheat/Quest constants. It omits most current native bindings. Its parameter names are leads, not a current ABI description. The 2020 metadata/dumps are not substituted for current registration evidence. Current `system/stdoutcatcher.py` does demonstrate `Anno6.Console.print(output)` and the stdout redirection; `system/__init__.py` imports current enum families.

## Calling context and current parameters

The [runtime bridge](script-runtime-bridges.md) establishes Python initialization/publication and the `game`, `session`, `utils` namespace objects. The [entry-routing audit](script-entry-routing.md) separately traces file execution. `SetEnablePython` is an input-backend selector; changing it neither adds native engine functions nor proves every historical Python feature works.

Raw metadata uses `{int}`, `{bool}`, `{float}`, `{str}`, `{List[%]}` and `%`. The `%` placeholder must not be renamed to a concrete C++ type without converter/caller evidence. An implicit object/receiver parameter can appear in the raw metadata. The inventory preserves the original metadata and nullable recovered native type rather than inventing parameter names. A property record may expose only its getter prototype; do not treat it as a complete setter signature.

| Current Python entry | Recovered shape / parameter contract | What is actually established |
| --- | --- | --- |
| `game.registerTrigger(trigger_guid)` | `(int) -> None`, native `0x15F7AE0`; GUID32 copied ECX to EDX | Nullable interface gate, then tail transfer to existing sender `0x98F3A0`. This is also reached by Lua/TextSource `RegisterTriggerForCurrentParticipant`; see [trigger registration](trigger-registration.md). It adds a direct Python spelling, not a new game subsystem. |
| `utils.showVariableOptions(index)` | `(int) -> None`, native `0x15E8460` | Uses low 16 bits. Unsigned values 0..6 survive; every other low-word value becomes `0xFFFF`. Writes manager-relative WORD `+0x118`. The option names and consumers are unclosed; the body assumes a valid global manager and does not safely skip a null manager. |
| `utils.changeOwnerOfSelected(participant)` | `(int) -> None`, native `0x15E8490` | Obtains selection context, registers a fixed label for the selected OID when needed, constructs action kind `0x11`, copies the label to action `+0x60`, and sends low 16 bits of the argument to virtual `+0x58`. Executes via the existing action pipeline `0x990850`, selector `0xFFFF`. This is not a direct guaranteed synchronous owner write. |
| `utils.getReplayScriptName()` / `getReplayOutputFolder()` / `getErrorOutput()` | raw `({%}) -> str`, shared member binder `0x161AF90` | Current names and string-return conversion metadata. Receiver lifetime, string contents, filesystem interpretation and callback identities remain open. No arbitrary filesystem or process API is implied. |
| `Anno6.Console.print(text)` | raw `({%}, {str}) -> None`, binder `0x160D470` | Shipped stdout catcher uses this exact entry. Lua's global `print` is an alternate route to examine; the missing Console.print spelling is not a Python-only printing capability. |

The nominal calls above describe the statically wired surface; none were executed in this audit. Preserve the context and identity constraints. An OID is not an Asset GUID or participant ID. Native `None` metadata is not a gameplay success result.

## Object methods with unresolved Lua dynamic lookup

Python Session `getObjectByID` produces an OID-backed wrapper, not a permanently retained game-object pointer. Its text parse and lifetime constraints are already recorded in [object/component foundations](object-component-foundations.md). A nominal Python shape is `obj = session.getObjectByID(str(oid))`, followed by an object method; existence of a wrapper alone does not establish a live object or valid target component.

| Current registered member | Raw emitted metadata | Recovered native callback RVA |
| --- | --- | --- |
| `getType` | `({%}) -> str` | `0x15f9d90` |
| `getName` | `({%}) -> str` | `0x15fa6e0` |
| `destruct` | `({%}) -> None` | `0x15fa1b0` |
| `setDebugInvincible` | `({%}, {bool}) -> None` | `0x15fa500` |
| `enterBombardementTargetMode` | `({%}) -> None` | `0x15fa5f0` |
| `kill` | `({%}) -> None` | `0x15fa680` |
| `debugStop` | `({%}) -> None` | `0x15fa580` |
| `addUpgrade` | `({%}, {int}) -> None` | `0x15fa8b0` |
| `removeUpgrade` | `({%}, {int}) -> None` | `0x15fa930` |
| `removePropsAtBlocking` | `({%}) -> None` | `0x15fad10` |
| `showPropsAtBlocking` | `({%}) -> None` | `0x15fad80` |
| `hidePropsAtBlocking` | `({%}) -> None` | `0x15faeb0` |
| `showGroundDecal` | `({%}) -> None` | `0x15fafe0` |
| `hideGroundDecal` | `({%}) -> None` | `0x15fb050` |
| `changeGUID` | `({%}, {int}) -> None` | `0x15fb0b0` |
| `startSequence` | `({%}, {int}) -> None` | `0x15fb110` |
| `enableAmbientArea` | `({%}, {bool}) -> None` | `0x15fb150` |

The first `%` in these member prototypes represents a receiver conversion; its exact full Python/native ABI is not certified here. The names identify the registration association, not a complete effect contract. This audit deepens three particularly useful methods:

* **addUpgrade(integer)** at `0x15FA8B0` and **removeUpgrade(integer)** at `0x15FA930` unpack the stored 64-bit OID and return without effect for zero OID, failed OID lookup or missing component selector `0x34E`. Lookup `0x886C20` uses flag 1. The integer is retained in EDI and forwarded unchanged as EDX to `0xDD3A30` / `0xDD3C70`. Component selection uses virtual `+0x18`, selector `0x34E`, flag 1. The valid upgrade identifier domain, duplicate behavior and full downstream asset/upgrade rules remain unclosed.
* The downstream add/remove routines read the component owner at `+8` and branch on owner byte `+0x54 == 4`. For other states they serialize an outgoing frame: pair `D77A5CE9 / 19462EE5` (add) or `D77A5CE9 / F296B7E2` (remove), followed by owner OID64 from owner `+0x28` and the supplied integer32. Frame selection uses the alternating collector bit `+0x888`, stride `0x70`, collector `+0x7C8` and start offset `+0x7D0`, matching the [meta-message pipeline](meta-message-pipeline.md). Message framing is not multiplayer acceptance; receiver dispatch and authoritative state mutation for these pairs remain open. Existing [personal multiplayer qualifications](lua-multiplayer-audit.md) are retained.
* For owner state byte 4, those routines instead call local update helpers `0xDD4380` / `0xDD4180`, then test `0xDD3E80` and conditionally call refresh/effect helpers `0xC0BD60`, `0xDD47F0`, `0xC0BED0`. Add additionally requires its global-provider/`0x1FF6C00` gate before reaching either route. These helpers were observed as handoffs; their internals and upgrade constraints are not reconstructed here. The numeric state 4 is not renamed as a global gameplay mode.
* **changeGUID(integer)** at `0x15FB0B0` resolves the wrapper OID with lookup flag 1 and skips a missing object. On success it constructs a temporary pair using native manager `0x2AF0D0` plus `0x50` and the resolved object pointer, passes the supplied int32 in EDX and zero in R8D to `0xB77260`. The latter is a tail thunk to `0x6A37A20`; the semantic mutation, replacement/lifetime and valid asset constraints remain open. A name match alone is insufficient to promise a safe GUID conversion.

The add/remove routines cross multiple unwind fragments. Their original first unwind entries end early (`0xDD3A63`, `0xDD3C8B`); the audit independently decoded the explicit complete inspected spans `[0xDD3A30,0xDD3C6F)` and `[0xDD3C70,0xDD3E7D)` and compared them with targeted Rizin/Ghidra output. These bounded ranges must not be mistaken for a universal C++ ABI or an automatic whole-game call graph.

## Extension implications and remaining closure work

The strongest reusable finding is a separation between exposure and implementation: Python's typed object bindings, Lua dynamic object lookup, TextSources and the action/message pipelines can reach overlapping native services with different conversion, ownership and state constraints. Compare exact native targets, full identifier widths, lookup flags and dispatch context before porting or extending a binding. See the [binding-extension audit](script-binding-extension.md) for converter/publication patterns and the [event-payload audit](python-event-payloads.md) for payloads; a scripting language switch does not remove any of these contracts.

Next bounded closures are: current Lua dynamic aliases for the seven missing spellings; exact native callbacks of the Utils string getters; `0xDD4380`/`0xDD4180` and the receivers for both upgrade frame pairs; the protected changeGUID target and replacement lifetime; valid participant domain/action receiver for changeOwnerOfSelected; option consumer/enum meanings for showVariableOptions. Test only after a feature-specific audit closes the required paths. The current material gives future chats names, signatures, state gates and precise frontiers to start from.

## Evidence and reproducibility

The [dated receipt](baseline/evidence/python-function-surface-20261213.json) pins exact native bytes, current source fingerprints, inventory hash and accepted targeted Rizin exports. The ignored local fragment is `out/native-research/python-api-20261213/function-contracts.json`; disassembly and decompilation exports stay in ignored output. Capstone 5.0.7, pefile 2023.2.7 and Rizin 0.8.1 were used. Rizin diagnostics include its known large string-search-region startup warning; no full-module string completeness is claimed. No game/native function was called and no mod was deployed.
