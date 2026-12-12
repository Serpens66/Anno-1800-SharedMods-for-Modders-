# Multiplayer synchronization in native Lua command handlers

A Lua entry point determines which clients execute the script. The native command handler determines whether one invocation submits a game message, modifies the simulation directly, reads state, or affects only the executing client. A game message can be processed by multiple clients and still apply to a single participant, session, or object. Coop peers share a participant and can submit the same action multiple times. See [Multiplayer and Coop execution](../multiplayer/synchronization.md).

## What the inspected commands do

| Lua command | Native behavior in the inspected build | Multiplayer evidence and scope |
| --- | --- | --- |
| `ts.Unlock.SetUnlockNet`, `SetRelockNet` | Each serializes a typed meta message. The receiving handlers call the same mutation functions used by the direct variants. | Serp reports synchronized unlock and relock. Invoke for the intended target and account for duplicate submissions. |
| `ts.Unlock.SetUnlock`, `SetRelock` | Direct calls to the unlock and relock mutation functions. The Lua branches bypass the message submission branches of the Net variants. | Serp reports desync for an asymmetric `SetUnlock` call. `SetRelock` has the analogous direct path and no separate multiplayer result in this audit. |
| `ts.Conditions.RegisterTriggerForCurrentParticipant` | Queues a typed meta message carrying the trigger GUID under the current participant context. | Serp reports synchronization for the invoking participant. This does not start the trigger separately for every participant. |
| `ts.Quests.StartQuestForCurrentPlayerNet` | The inspected quest branch submits a typed meta message when its native checks pass. | Serp reports a quest started for the invoking participant in that player's current session. Quest prerequisites and active session can affect the result. |
| `ts.Selection.Object.SetChangeSkin` | The three-argument branch reaches a session message collector after a flag-dependent check. It queues a typed record containing the target object and skin data. | Serp reports successful synchronization from one client for `SetChangeSkin(8,true,true)`. Other flags and invalid targets were not tested. |
| `AddAmount` on economy text sources | The two metatables share a Lua wrapper. The area economy handler also serves `ClearIslandStorage` and `SetCheatChangeWorkforceNet`. The meta economy handler also serves the population research and research-cap queries. Each handler serializes messages specific to its branch. | Both scoped handlers queue gameplay messages. Serp's `ts.Economy.MetaStorage.AddAmount` timing note documents a deferred write. Target eligibility and effects of every argument combination remain open. |
| `ts.SessionParticipants.GetParticipant(id).Trader.ForceBuild` | The zero-argument handler writes a flag directly on the native object when it exists. | Serp's conditional multiplayer assessment requires all clients to invoke it on the same tick with equivalent targets. The later flag consumer and its timing are outside this trace. |
| `ts.Participants.SetChangeParticipantReputationTo` | Reaches the diplomacy reputation mutation, including a direct update and clamp of the reputation value. The traced path performs the mutation during the call. | Serp reports desync when only one client changes reputation in the observed setup. |
| `ts.GameSetup.SetDifficultyNet` | Checks for two convertible arguments and a message manager, then appends a typed meta message. The dispatcher has a receiver for it. | Serp observed no effect from `SetDifficultyNet(0,0)` in his setup. The accepted gameplay values, conditions and effective target remain open. |
| `game.playSound` | No native trace in this audit. | Serp reports local audio without desync. |
| `ts.Unlock.GetIsUnlocked` | The inspected branch checks the current state and returns a Boolean. | A read can be used as input to Lua logic. Its result's meaning still depends on the participant context. |

Keep the historical item-container and ownership observations scoped to their exact access paths. `SetClearSlot`, `condition.changeOwnerOfSelected` and object userdata upgrades have reported desync or divergent effects. `ItemContainer.SetCheatItemInSocket(192168,1)` remains uncertain. See [personal test evidence](../reference/personal-test-evidence.md) and [Q002](../reference/discrepancies.md) for the item case.

## Multiplayer status for the live dump

The [build-specific evidence table](lua-multiplayer-evidence.tsv) is joined to the original live dump by exact Lua path by [the catalogue comparison](lua-binding-catalogue.md#compare-names-and-inspect-parameters). Its generated `lua/lua-bindings-live-parameters.tsv` covers all 3,590 callable paths, including 235 paths already in the old catalogue. The first pass found 144 message paths, 84 without `Net`. Following forwarded dispatch, native thunks and Lua callback registration brings that to **238 message paths, 177 without `Net`**. The generated `lua/lua-bindings-multiplayer-synced.tsv` contains the classified message paths, sorted by receiver with names without `Net` first. `receiver` is the dumped metatable's native class name or the actual Lua table for global APIs such as `session`. For the complete evidence and argument checks, look up the exact path in `lua-bindings-live-parameters.tsv`.

The [reviewed compact list](lua-multiplayer-synced.tsv) is a versioned snapshot for this executable and capture. The evidence TSV remains the source for individual results. Refresh the snapshot from a reviewed comparison when the evidence changes.

| Status | Meaning |
| --- | --- |
| `sync_message_path` | Static tracing identifies a scoped branch that serializes a typed game message with a matching receiver. Arguments, mode and effective target can gate submission or application. |
| `sync_candidate` | A message and its receiver are visible, and the association with this particular Lua receiver remains unresolved. |
| `direct_state_write` | The inspected handler performs a direct mutation. The evidence records any corresponding desync observations. |
| `read_only`, `local_effect_observed`, `desync_observed` | An inspected query, an observed client-local effect, or a historical desync observation, respectively. |
| `unknown`, `not_game_command` | Either the game-command behavior is unresolved or the row belongs to Lua library or binding infrastructure. |

The systematic pass started from direct calls and jumps to the native frame finalizer `0x2A55B0` in the executable sections. It checked the type IDs against the decoding tree at `0x2A76C0` and traced back through direct callers and selected forwarding branches. Scoped binding addresses, alias strings, CRC32 comparisons and exact argument branches were used to match the findings to Lua paths. The review also followed known trampolines and branches that assign different IDs before sharing a message finalizer. Missing indirect calls, other command pipelines and ambiguous receiver matches limit coverage. A path through the dispatcher establishes a message path for the inspected branch. Effect, permissions and target selection may still need a game check.

- `ChangeRecipe`, `SetBuyShare` and `SetSellShare` write distinct session messages. `SetTriggerFestival`, `SetStopFestival`, `SpawnSpecialist` and `EndInterval` also reach typed message receivers.
- `SetCraftOrAddToQueue` and `SetTransferCraftedItems` write different research messages. The latter shares its finalizer with other commands and supplies its own message ID before the shared tail.
- `CSelectionManagerTextSource.ChangeParticipantOfSelected` serializes a selection-based session message (`3064B0EE / 4680E901`). Serp's desync report concerns `condition.changeOwnerOfSelected`. Use the exact API when comparing the findings.
- The string setter branch of `CPropertyNameableTextSource.SetName` serializes a session message (`BC27C6EA / A7DB77FE`). The earlier results for names written through other object access paths still apply.
- `SetSatisfyRecursiveNet` reaches the meta-message writer through `0x13CB530` → `0x6D7B880` → `0x13A8CF0`. Header `4F29CA9B / B8EA9321` reaches `0x14DDC30`. The 33 matching dump rows share wrapper `0x175F4F0`.

The raw capture has SHA-256 `f9df6f118b2471d58c97458e1db45b8777f137e8b34b83df9a340522828d1145`. The table preserves earlier game observations and adds static evidence on the executable below. No new multiplayer sessions were run.

### Follow-up on game-state commands without Net

The follow-up followed tail jumps into downstream decoder functions, including the item-container family (`AC6DE522` → `0x1513910`). It reconstructed split native functions from chained x64 unwind records, resolved thunks into the protected executable code, and followed direct calls back to both TextSource operation branches and native callbacks stored by the global Lua registrar. Matching message types establishes the operation sent by an eligible invocation. A shared producer can still carry different commands, and a later incidental message is insufficient to classify the Lua operation itself.

| Commands | Evidence and scope |
| --- | --- |
| `SetUpgrade`, `UpgradeSelected`, `UpgradeSelectedFloor` | Share the upgrade writer in the object session. Header `9FF09E6D / 864FB19D` reaches `0x14EB310`. The target object or current selection supplies the scope. |
| `SetDeclareWar`, `SetCancelAlliance`, `SetCancelDoubleProtection`, `SendSmallGift` | Reach a diplomacy sender via `0xE25800` and a thunk into `0x6BD4770`. Header `C82AC157 / D35C1045` reaches `0x14F5110`. The diplomacy action and participant pair travel in the request, and the affected relationship is scoped to that pair. |
| `SetEquipSlot`, `SetUnequipSocket`, `SetCheatItemInSlot` | Submit distinct item-container messages. `SetCheatItemInSocket` reaches direct application via `0x1053E10` → `0x104FB60` on the inspected branch. Serp's uncertain no-desync report for the socket cheat remains as recorded in Q002. |
| `SetPaused`, `SetContinued`, `SetPlayed`, speed setters in `CPauseManagerTextSource` | Use a shared pause or speed request, header `4BA2745B / 3EEE7B14` → `0x1509930` → `0x752A30`. Policy and game state can gate the effect. The object-level `CPropertyPausableTextSource.TogglePause` reaches a separate message via `0x10A2B30` from the receiver that also implements `GetIsPaused` and `GetIsPausedByQuest`. |
| `session.spawnDebugGameObject`, `session.spawnDebugGameObjects` | Lua session registration stores native callbacks `0x15FDBD0` and `0x15FDB80`. Both reach the session spawn sender `0x892790`. Header `651A81F1 / B7F1676F` reaches `0x14EC9D0`. |
| `session.killGameObject`, `session.destroySelectionNextGametick`, `DestructSelected` | The kill operation and selection destruction use separate object-state messages. Selection-based commands depend on the invoking client's active selection. |
| `SetResolveDecision`, `SetDiscardExpedition`, `Publish` | Queue expedition or newspaper mutations through the matching scoped receiver. The target expedition or current newspaper still determines eligibility. |

These are shared simulation requests when the traced branch runs in multiplayer. Recipients can process the same request while the affected game entity is an individual participant, a participant pair, a session or an object. A local Lua entry point can submit the request once. Calls made independently by multiple peers can submit it multiple times.

## Follow a command in the executable

1. Find the Lua path and metatable in the [live inventory and native catalogue](lua-binding-catalogue.md). Inspect the wrapper's argument count, conversions and overload branches. A name match across different metatables is insufficient.
2. Look for an alias handed to the native TextSource resolver. One shared front end at `0x7339B0` builds an expression that reaches the resolver via `0xF8F520` and `0x124D420`. Its native dispatchers compare the CRC32 of the case-sensitive ASCII token. For example, `zlib.crc32(b"UnlockNet")` yields `0xA94ACE92`. The Lua name is `SetUnlockNet`. Confirm the hash comparison within the relevant receiver and follow the matching branch.
3. Follow the mutation or query to its endpoint. For a queued operation, match both serialized type IDs to their receiving branch. Check the actual payload and the participant, session or object selection. For a direct write, follow the writer and its subsequent calls before assessing any secondary synchronization. A read or a presentation command can also depend on local state.
4. Record the invocation source and how many peers will submit the command. Test argument gates or target assumptions separately when the native trace leaves them open. The catalogue's registration and signature data alone does not classify multiplayer behavior, and neither does a substring such as `Net`.

### Build-specific anchors

Installed Windows `Bin/Win64/Anno1800.exe`, SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. Addresses are RVAs. Native labels below come from game diagnostics or describe the observed role.

| Command | Dispatch and operation | Message type IDs and receiver |
| --- | --- | --- |
| `SetUnlockNet` | Wrapper `0x11F4CF0`, alias compare `0x11F4F3B`. Call at `0x11F4FFD` reaches writer `0x77FD80`. | `031D094C / EE68BD54` → `0x152EEF0` → `0x77FAF0`. |
| `SetRelockNet` | Wrapper `0x11F4DF0`, alias compare `0x11F4F2F`, inline write starting at `0x11F5058`. | `031D094C / 262F73BB` → `0x152F150` → `0x780250`. |
| `SetUnlock`, `SetRelock`, `GetIsUnlocked` | Comparisons at `0x11F4F23`, `0x11F4F17`, `0x11F4F43`. Call sites `0x11F5179`, `0x11F5201`, `0x11F4F95` reach `0x77FAF0`, `0x780250`, `0x77FE20` respectively. | Direct mutations or Boolean query. |
| `RegisterTriggerForCurrentParticipant` | Compare `0x174840D`, call `0x17485EA` → `0x98F3A0`, type IDs at `0x98F475` and `0x98F47C`. | `6783062F / EEB3637B` → `0x14DE310`. |
| `StartQuestForCurrentPlayerNet` | Compare `0x155FE7A`, call `0x155FECC` → `0x9C3480`, type IDs at `0x9C3545` and `0x9C354C`. | `59973F20 / 416CB2D5` → `0x1523EA0`. |
| `SetChangeSkin` | `ChangeSkin` compare `0x16BC6FD`, call `0x16BC887` → `0xC15D00` → `0x6A91E90`. The latter gets the collector through the session context at `0x2AF0D0` and writes the type IDs at `0x6A91EED` and `0x6A91EF4`. | `9FF09E6D / 18C27DC4` → `0x14EA5E0`. |
| `AddAmount` | Compare `0xFA8483` → call at `0xFA88C9` → `0x10DC910`. Second compare `0x1730842` → inline writer at `0x17309C2` and `0x17309C9`. | `312E43C2 / 68904125` → `0x14D8DA0`. `45FD1DA6 / 68904125` → `0x14F4020`. |
| `ForceBuild` | Compare `0x155081D`, zero-argument branch `0x15509CF`, flag write `0x15509E0`. | Direct flag write. |
| `SetChangeParticipantReputationTo` | Compare `0x182F80A`, call at `0x182FA2F` → diplomacy `ChangeReputation` at `0xE30B30`. A downstream call goes via `0x10D04E0` to `0x6D36000`, with reputation writes at `0x6D3613F` and `0x6D3616C`. | Direct reputation mutation. |
| `SetDifficultyNet` | Compare `0x16D1DF3`, two-argument gate `0x16D1F6A`, type IDs at `0x16D2065` and `0x16D206C`. | `ECDF8A43 / 67EAC8F0` → `0x14ECC20`. |

The constructor around `0x9AA8CA` assigns the diagnostic name `MetaMessageManager`. The inspected meta producers append to its buffer at manager offset `+0x38`. The manager path at `0x9AADF0` stages the outgoing data in indexed slots. The consumer path at `0x9AAF10` establishes a participant context for each slot and calls `0x2A54B0` at `0x9AAF99`. The message dispatcher at `0x2A76C0` matches the header IDs. The skin operation uses the session collector, and its type IDs also occur in that dispatcher. The trace establishes the submission and decoding paths. It does not enumerate every transport route or guarantee that an arbitrary command will apply for a given target.

## Vanilla and runtime evidence

The current extraction's `data/config/export/main/asset/templates.xml` defines `ActionExecuteScript`, `ActionRegisterTrigger` and `ActionUnlockAsset` at lines 220, 384 and 702. The corresponding entries in `properties-toolone.xml` declare `ScriptFileName`, `TriggerAsset` and the `UnlockAssets` and `UnhideAssets` vectors near lines 6586, 6904 and 7488. The Scenario 03 Start Trigger (GUID 100128) references `data/dlc11/scenario03/sessions/maps/scenario_03_colony_01/scenario_03_start.lua` in `assets.xml:4530372`. That script fills island residences and unpauses bonus needs. On the native XML path, `CActionExecuteScript::OnExecute` calls the script runner at `0xA9CD35` → `0x75FB20`, which reaches Lua-side execution through `0x15F1DD0` or `0x15EF1D0`. Vanilla `GlobalGUIBalancing` (GUID 2001271, `assets.xml:741320`) uses the keybinding `Command` field directly, for example to invoke the save-game TextSource. The observation that the trigger action starts Lua on each active human client, including Coop, and that a keybind starts Lua only on the invoking client comes from runtime notes. [Lua entry points](../lua/execution-and-lifecycle.md) · [Community Lua basics](https://anno-mods.github.io/modding-guide/Scripting/basics.html)

The command-specific runtime evidence comes from Serp's local `notes:info.txt` source configured in `local.json` (audio and skin 71–78, reputation 86–94, trigger and quest 498–501, economy timing 559–563, difficulty 629, unlock and relock 843–849) and the [personal test evidence](../reference/personal-test-evidence.md). This audit used static analysis and prior observations. No new multiplayer session was run. Commands outside the scoped traces and cited runtime observations remain unclassified.
