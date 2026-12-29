# Difficulty options and popup definitions

**Vanilla XML, 2026-12-29.** This review covers the five schema bindings of each dataset in Anno 1800 PC. It distinguishes the configuration a mod can patch from the behaviour that needs a game test.

## Finding a difficulty option

For starting capital, follow these three links.

1. In asset **500679** (`DifficultySettingsScene`), find `AdvancedPages/Item[PageName='15121']/Options`. The third row is a Choice with `DifficultySetting` set to `StartCredits`. The page vector determines the XML row order. An omitted DifficultySetting can matter. The container default is `ConstructionCostRefund`, as used by the unlabelled Choice between InactiveCosts and RelocateBuildings on page 15122.
2. In asset **2002450** (`DifficultyBalancing`), `DifficultySettings/Descriptions/StartCredits` links text 11026 and infotip 500792. The other three arrays keyed by DifficultyCategory are `OptionOrder` (HasInvertedOptions), `FixedForCampaign` and `FixedForCreativeMode` (Fixed). For example, Fertility has inverted options, StartShips has a campaign restriction and Revenue has a creative-mode restriction. Neither asset uses a base asset.
3. The actual choices under `DifficultySettings/StartCredits` use the separate dataset `DCStartCredits`. Plenty, Medium and Spare give the money product 1010017 amounts of 75000, 50000 and 25000 respectively in the source data. The field is lowercase `amount`. `DifficultySetup/SetupStartCredits` uses that same dataset. Easy (141148) omits the field with a default of Plenty, Normal (141149) sets Medium and Hard (141150) sets Spare. Creative mode 9107 inherits through 141470 from 141148. The flags field `ConditionCorporationDifficulty/DifficultyStartCredits` also refers to DCStartCredits.

A narrow comparison patch changes only the middle amount.

```xml
<ModOps>
  <ModOp Type="replace" GUID="2002450" Path="/Values/DifficultySettings/StartCredits/Medium/StartProducts/Item[MetaProduct='1010017']/amount">
    <amount>51234</amount>
  </ModOp>
</ModOps>
```

The change in the XML is +1234. To check its effect, compare otherwise identical fresh starts before other transactions. A later balance cannot establish which setting was saved. Adding a category name to the UI leaves the choice list, effect and persistence to be established separately.

## Finding a popup and its caller

Asset **500115** (`GenericPopup`, no base asset) defines a `Popups` array with 67 entries. `ErrorPopups` is separate. A row can supply HeaderText, MainText and a Buttons vector. A button can include a text asset, a Command string, an embedded Actions list, ShortcutIdentifier, HideOnConsole and GamepadAction.

| Field | Explicit example in assets.xml |
| --- | --- |
| ActionTriggerPopup/PopupType | Quest 124134 requests SessionStorytellingSpear |
| Building/MoveConfirmationPopup | 24829 requests MoveWaterPumpConfirmation |
| QuestConfig/InvitationCancelPopupConfirmation/Item/GenericPopup | 140496 links quests 119871, 127732 and 135710 to DontMissStoryQuest, UnificationPrompt and DLC09StoryPopup |
| ScenarioMetaInfo/ScenarioResetPopupType | 650, 24719, 1583 and 5858 use different reset confirmations |

Inspect both the button and its caller. For instance, NotImplemented assigns ConfirmPopup and CancelPopup to one button. ResetConsoleOptionsConfirmation has separate buttons. The schema describes CloseOnSelectionChange as closing without an action when the selection changes or a new popup opens. Test this separately from an explicit Cancel button. PopupType defaults to Quit in ActionTriggerPopup. This default does not establish how the executable handles an unknown name.

## Evidence and limits

Local extracted files under `data/config/export/main/asset`. SHA-256 values identify the inputs. No game files are bundled.

| Source | Relevant records | SHA-256 |
| --- | --- | --- |
| assets.xml | 2002450, 500679, 500115 and callers above | `08b6cc7023aa1d834f2e6c2042848a3b3e2f13fcc44735a6248f6b6622d42c6a` |
| datasets.xml | DifficultyCategory 416, DCStartCredits 411, GenericPopup 307 | `814e866f3bd38b271e0aa4fa91a1080e9e64121d54431d98c74d916739c30a48` |
| properties-toolone.xml | DifficultyCategory lines 27693, 27721, 27881, 27928, 34379 and GenericPopup lines 7431, 8746, 29004, 40490, 67046 | `bf8b81d19a54ab1e7086bc7d47e0239857335422cec6e299b527ef77d462593b` |
| templates.xml | DifficultyBalancing, DifficultySetup, DifficultySettingsScene, GenericPopup and ActionTriggerPopup | `099e887c72f97e3a443944e90d45ea544a3d83dd3dd440bf1e420ed709a187f8` |

[Annomod](../modding-tools/annomod.md) 3.3.0 with loader 10.2 confirmed the example's single changed amount and unchanged remaining asset fields. XML patching cannot prove native handling of new names, UI input delivery, save behaviour or multiplayer behaviour.
