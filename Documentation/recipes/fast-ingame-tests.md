# Fast in-game tests

Reach the state you want to test with commands instead of playing towards it. Check this page before planning any wait longer than about a minute.

## Choose the shortest way

1. **A save that already contains it.** Work on a copy in a separate test profile, never on the user's own save.
2. **Creative mode** for buildings, research and unlocks. Costs and many conditions are off. It is no substitute where costs, unlock conditions, opponents or normal timing are part of the test.
3. **A Lua or XML command** from the table below.
4. **A change in the test mod**: a shorter time, a lower cost or a trigger that builds the state at the start.
5. Waiting on the highest game speed only if nothing else works. Look at the screen after the first minute to see that it progresses.

If a command has no visible effect after two tries, change the method. Do not repeat it in a loop.

## Commands

The source for most of them is the [Cheat Keybinds mod](https://github.com/Serpens66/Anno-1800-Mods/tree/master/Recommended-Mods/Cheat%20Keybinds%20%28Serp%29), script `data/scripts_serp/cheatkeybinds_serp.lua`. "Yes" means also observed on 2026-12-25, Ubisoft, single player.

| Goal | Command | Observed |
| --- | --- | --- |
| Finish the current stage of a monument | select it, then `ts.Selection.Object.SetUpgrade(false,false,false,false,false)`, once per stage | yes, see below |
| Advance a monument in small steps | select it, `ts.Selection.Object.Monument.SetCheatUpgradeMicro()` | no effect in the case below |
| Finish the running research | `ts.Research.SetSkipCraftingTimeCheat()` | yes |
| Know all recipes of a category | `ts.Research.SetCheatAllRecipes(123212)` | yes |
| Start or queue an item in the institute | `ts.Research.SetCraftOrAddToQueue(guid)` | yes |
| Research points, money | `ts.Economy.MetaStorage.AddAmount(119392, 10000)`, `(1010017, 100000)` | |
| 1000 of every unlocked good on the island | `ts.Area.Current.Economy.AddAmount(1000)` | |
| Unlock something | `ts.Unlock.SetUnlockNet(guid)` | yes |
| No building costs | `ts.Cheat.GlobalCheats.ToggleIgnoreBuildingCosts()` | |
| Allow every upgrade | `ts.Cheat.GlobalCheats.ToggleUpgradeCheck()` | |
| Free electricity | `ts.Cheat.GlobalCheats.ToggleElectricity()` | |
| Fill all houses of the island | `ts.AreaManager.AreaPopulation.SetFillAllResidencesOnIsland()` | |
| Finish the ship in the selected shipyard | `ts.Selection.Object.Shipyard.SetCheatSkipRemainingTime()` | |
| Trigger the regional festival draw | `ts.AreaManager.AreaFestival.SetTriggerFestival()` | yes, see below |
| Stop the current festival | `ts.AreaManager.AreaFestival.SetStopFestival()` | yes, see below |
| Fast ships | `ts.Cheat.GlobalCheats.ToggleSuperShipSpeed()` | yes |
| Move a ship | `ts.GetGameObject(oid).Walking.SetDebugGoto(x, z)`, whole numbers, target in water | yes |
| Move the camera to an object | `ts.MetaObjects.CheatLookAtObject(oid)`. Called every tick, the camera follows a moving ship | yes |
| Move the camera | `ts.SessionCamera.ToWorldPos(x, z)`, whole numbers | yes |
| Damage an object | `ts.GetGameObject(oid).Attackable.SetAddDamagePercent(60, participant)`. Without the second argument nothing happened, and no error was shown | yes |
| Declare war | `ts.Participants.SetDeclareWar(0, enemy)`. Repeat it after first contact, meeting the opponent reset an earlier declaration | yes |
| End expeditions | `ts.Expedition.SetCheatEndExpeditions()` | |
| Put an item into a socket | `ts.GetGameObject(oid).ItemContainer.SetCheatItemInSocket(guid, socket)` | yes |
| Change reputation or owner of the selection | `ts.Participants.SetChangeParticipantReputationTo(...)`, `ts.Selection.ChangeParticipantOfSelected()` | desyncs multiplayer according to the mod |

Commands starting with `Toggle` switch back when called again.

## Research institute in seconds

Creative mode: place the foundation from the scholars' build menu, select it, then run this. The institute went from 118938 over 118939 to 118940 in about two seconds.

    system.start(function()
        local wait = function(ms) system.waitForGameTimeDelta(ms) end
        for i = 1, 2 do
            ts.Selection.Object.SetUpgrade(false, false, false, false, false)
            wait(2000)
        end
        ts.Research.SetCraftOrAddToQueue(190615)
        wait(1000)
        ts.Research.SetSkipCraftingTimeCheat()
    end, "test_institute")

The loading screen hint of creative mode says the same: the upgrade tool finishes monuments at once, without goods or workforce. Outside creative mode, switch on `ToggleIgnoreBuildingCosts` and `ToggleUpgradeCheck` first. That combination has not been tested for monuments.

Waiting did not work here. Without goods and roads the foundation showed a full progress ring but did not change its stage for half an hour.

## Conquer an island in three minutes

Start a new sandbox game with AI opponents. A small test mod gives the flagship 101121 the mortar 192168 through `ItemContainer/InitSocketItems` and raises these values:

- item 192168: `ActionDistance` 7000, `ActionCooldown` 1
- its projectile 102494: `InnerDamage` and `MinimumDamage` 2000

1. Use the commands above for fast ships, approach the opponent's harbour, declare war after the first contact and move the camera to the kontor.
2. The two steps before the shot can be shortened: `Object.SetMove` puts the flagship on free water about 90 units from the kontor, which also gives the first contact. Shoot at once, the harbour fires back (2026-12-30, two computers).
3. Otherwise keep the firing ship far away. The harbour and nearby ships sank a flagship within seconds, and the range covers the whole map.
4. Select the ship, click the mortar, click the kontor. One shot at the starting island was enough.
5. Choose in the dialog within one minute. "Claim shares" keeps the owner and all buildings. "Conquer" removes the buildings of the former owner, buildings of other participants on the island stay (2026-12-30, one run each in single player and with two computers).

Script damage does not replace the shot. `addDamagePercent(100, participant)` on the kontor destroyed it, but no takeover started. After `addHealPercent(100)`, which took effect with a delay, one mortar hit started it (2026-12-30, multiplayer, both islands).

## Transport oil and mail on a fresh island

An island has no storage for these goods until it has the right building, and `AddAmount` then does nothing. For oil (1010566) place an oil harbour 100783. For mail (535) place an airship platform 962 with a mail module 966, and a post office 3741. Check with `StorageCapacity(guid)` first. Mail for an island of the same region arrives as 536. To skip most of a voyage, move the loaded ship near the target harbour with `Object.SetMove` (2026-12-30, Ubisoft, two computers).

In text expressions `Area Current` is the island shown on that computer. To compare stocks between computers, read `Area Area(id) Economy StorageAmount(guid)` in the context of the owner.

## Island festivals

On Ubisoft 34203 in single player (2026-12-28), run the command on an owned island after loading. The local test used a lowercase Lua filename and a delayed action seven seconds after the load trigger. Check the session and island first. The command uses the current area. The static alias `ts.FestivalManager(areaID)` was nil in this Lua environment.

In a private native extension test, restricting the regional draw to one entry per region produced two different active types and attractiveness bonuses (31 and 337, 25 and 313). The first retained its start time through a reload with the trigger disabled. After the stop command the next save had a zero start time and no active type. These commands bypass the natural happiness threshold. The test did not exercise a quest action or multiplayer.

The island tooltip can identify a festival by its **first effect**. In the local `export.xml` entry 501213, lines 76169–76182, effect 141896 selects icon and headline 20105. Both tests used this effect and displayed the beer festival tooltip despite different regional bonuses. Check the saved type and bonus separately.

## Complete an item set without the menu

Observed on Ubisoft in single player on 2026-12-30, with the Lua Extension draft for creating the buildings. Museum items sit in the modules, not in the museum. Set 193408 needs only three items: build a museum 1010471 with three empty modules 100454, then put 112825, 113472 and 113473 into socket 0 of one module each with `SetCheatItemInSocket`. The empty modules change into 1010481 and the set acts at once, also without a road.

To open the delete dialog in a hidden test window, click a ship so that its panel is open, then send the Delete key.

## Test profiles

Give test profiles a recognizable name and delete them when the test is finished. Delete them in the game, main menu, Load, then the bin on the profile card. This also removed the cloud copy. A folder deleted in Explorer can come back from the cloud.

- The profile list reopens on the page that was open last. The profile played last moves to the front, so a test profile seen on the last page before is the first card afterwards. Check the page and the name on the card in a fresh screenshot before every deletion.
- A click on the card itself loads the profile. The bin is in the upper right corner of the card.
- Do not delete a profile in the same run in which it was loaded. On exit the game wrote a new `Session Backup.a7s` for it, also to the cloud folder. Deleting it after a restart worked (30.12.2026).
- The bin only appears on the card under the pointer. The remaining cards move up after a deletion.
- After each deletion check that exactly the expected folder is gone, and stop otherwise.
- Keep a copy of the account folder until the end. The list ignores folders that are added while the game is running.
- Every new multiplayer game creates its own `MP-...` profile on each computer, also after a restart for a second attempt. Delete them on all computers. Right after a return to the title screen this worked in the same run, and the folders were still gone after the exit (30.12.2026).
- If a click hits a card by mistake and a list of differing mods appears, Escape cancels the loading. The game then shows the main menu.

## Compare two computers in multiplayer

1. Compare the installed mod files by hash before the start. If a mod creates files at startup, compare those as well.
2. Watch the lobby for a message about differing mods.
3. Let both sides do something in the game, for example build a house, then wait at least a few seconds.
4. In the newest `log/Anno1800_LOGFILE_*.log` of both computers compare the three `Final checksum` values and search for `desync` and `FATAL`. Check the `desync` folder for new entries.
5. For a direct comparison let a read-only Lua script write a sorted list of objects on both computers (OID, GUID, owner, position) and compare the lines. Take both lists at the same game time: wait for the next full five seconds of `ts.GameClock.CorporationTime`. Sort before comparing, the order of a Lua table differs between computers.
6. Save, load the match together and compare again.

Used on Ubisoft on 30.12.2026 with identical mods. Equal checksums say nothing about long games, and whether a mod's file is part of the checksum is a separate question, see [multiplayer mod match](https://github.com/Serpens66/Anno-1800-NativeModBase/blob/main/Documentation/reverse-engineering/multiplayer-mod-match-20261225.md).

## Traps

- Fetch a `ts` object again after every wait. A stored one returned unrelated numbers.
- Commands on `ts.Selection` need the object to be selected, also on screen.
- `SetUpgrade` without its five arguments fails with "no matching overload found".
- Text commands through the text source manager had no effect on item containers and research. The direct `ts` call worked.
- A cheat can bypass the code under test. State in the result which part was reached by a cheat.
- In multiplayer, assume that a cheat desyncs until shown otherwise.
- The unmodified game can desync when an AI builds a house, already behind the finished loading screen. One desync therefore does not prove a fault in the mod. Compare the reports of both computers first: [Desync when an AI builds a residence](https://github.com/Serpens66/Anno-1800-NativeModBase/blob/main/Documentation/reverse-engineering/residence-path-desync-20261230.md) (30.12.2026).
- If the game vanishes without a message, look for `UplayCrashReporter.exe` in `logs/overlay_log.txt` of Ubisoft Connect. Its start marks a crash, even without a dump file (30.12.2026).
- Short texts at the cursor vanish within two seconds. Take the screenshot right after the click.
- The main menu can ignore the first click on "Load". Check the screen before the next click. A click meant for the profile list can open the mod browser, which shrinks the game window until the next start.
- A hidden game window can report itself without display scaling, for example 704 by 382 instead of 1584 by 861. The capture then shows only the upper left part, and clicks need divided coordinates. Compare the capture size before clicking.
  - Dividing also reaches the part the picture does not show. On a second computer with a 1052 by 562 capture of a 1578 by 844 window, a button at 787, 797 was clicked by sending 525, 531. Check the effect elsewhere, for example on the host (30.12.2026).
  - To see interface parts outside such a picture, a test mod can move them. A copy of `constructionbarscene` with a shifted `ConstrBarWrapper` brought the construction menu into view (30.12.2026).
- The terms of the mod browser can appear by themselves in the main menu. Escape closes them without accepting (30.12.2026).
- To test building upgrades quickly, use the harbour: `ts.GetGameObject(oid).SetUpgrade(false, false, false, false, false)` worked at once with enough goods, from both players in multiplayer. Residences also need a road to the harbour, a connected market and filled needs. Without them the command does nothing and reports no error. `SetDowngrade(false)` worked on a residence without a road or fulfilled needs (30.12.2026).
- Clicking the open construction menu tab closes the menu. When the menu is outside the picture, bring it to a known state first, for example by choosing a tool whose preview is visible (30.12.2026).
- A new game hides construction menu tabs without available buildings. To test many tabs there, let the test mod repeat categories that are filled from the start (30.12.2026).
- To test real resolutions on a scaled desktop, set `__COMPAT_LAYER=HighDpiAware` only in the environment of the process that starts the game. The game window then uses real pixels and can be resized while running, up to the desktop size. Observed on Ubisoft 34203 at 225 percent scaling, 1280 by 720 to 3840 by 2100 (30.12.2026). To reuse click positions of the bottom bar at another size, scale them by min(height, width x 9/16) from the bottom centre. This held from 1024 by 768 to 3440 by 1440 (31.12.2026).
- In large windows a mouse move directly followed by another one can be missed. Wait one to two seconds on each position before judging hover effects (31.12.2026).
- To visit another region, click the globe below the minimap and choose it from the list. The change took less than 15 seconds in a late save.
- To see what AI players build, start a new custom game with the map revealed and click the opponent's colour on the minimap. After 45 seconds at the fastest speed a village with roads stood there (30.12.2026).
- Ubisoft Connect can bring back old test profiles from the cloud at the first start. Compare the account folder with a backup afterwards.
