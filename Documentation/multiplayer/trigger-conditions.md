# Can I use this condition in multiplayer?

Find the name from your XML below. The same advice applies to **separate companies and Coop** unless a row says otherwise.

[ConditionEvent values A–Z](#conditionevent-values-a-z) · [Other condition templates](#other-condition-templates) · [Single-player XML example](#xml-pattern-for-a-single-player-feature)

## ConditionEvent values A-Z

**Can I use it in a saved multiplayer trigger?**

- **Yes, with checks** — verify the target, timing and actions.
- **Local only** — avoid it in saved MP triggers. A separate client-side callback is an option if it only changes that player's display or audio and leaves trigger state and gameplay untouched.
- **Unknown** — avoid it until delivery has been verified.

| Event in XML | MP use | What you can do and what to avoid |
| --- | --- | --- |
| `CameraControlSwitched` | Local only | Adapt camera controls on this client. Other players may still control their cameras. |
| `CameraSequenceEnd` | Local only | Restore the local display. Advance a quest from a shared milestone, even if a script started the camera sequence. |
| `ChangeSelection` | Local only | Refresh a selection panel. Never infer a shared action target from the current selection. |
| `CloseUIState` | Local only | Clean up a local panel. Closing a menu does not confirm a gameplay decision. |
| `DragOperationInProgress` | Local only | Highlight a drop area. Check the resulting shared change before awarding progress. |
| **`EnterUIState`** | **Local only** | Show a hint to whoever opens the menu. Avoid starting a saved subtrigger, granting a reward or unlocking an asset. [Example](#enteruistate-example) |
| `IniFileChanged` | Unknown | The listener exists. Delivery of configuration changes is unverified. |
| `LeaveUIState` | Local only | Hide a local hint. Leaving the loading screen can also fire this event. |
| `MovieFinished` | Local only | Restore the local UI. Award a quest reward on the quest result, since playback can end at different times. |
| `NewspaperEditNotificationClicked` | Local only | React to opening the newspaper UI. This does not establish that the newspaper was published. |
| `NotificationOnScreenAdded` | Local only | Adjust local presentation. The active session and participant can filter which messages appear. |
| `NotificationOnScreenRemoved` | Local only | Hide a visual cue. A message disappearing from one screen says nothing about other screens. |
| `NotificationRemoved` | Local only | Clean up local UI. Even a shared removal command can find different queues. Avoid using dismissal as confirmation. |
| `NotificationSideArchiveAdded` | Local only | Update an archive indicator. Each client processes its own queue. |
| `NotificationSideArchiveRemoved` | Local only | Refresh the archive display. Another client may lack the entry entirely. |
| `NotificationTriggered` | Local only | React to local display timing. Use the original shared cause of the message for progress. |
| `ObjectSelected` | Local only | Show details for the selected object. Use an explicit, validated object ID for shared actions. |
| `OnlineStateChanged` | Unknown | A similarly named connection event has a different listener. Avoid using this to decide who submits a command. |
| `ScreenshotTaken` | Local only | Show local feedback. Avoid tying a reward to taking a screenshot. |
| **`SessionEnter`** | **Yes, with checks** | Entry travels through a multiplayer command. Match the company and destination, ensure listeners agree and handle [save-load repeats](../gameplay/triggers.md#session-lifecycle-and-luacoop). |
| `SessionLeave` | Local only | A computer can react before the shared command. If the destination matters, use `SessionEnter` there. It cannot identify the session left. |
| `ShortcutChanged` | Local only | Refresh key labels for this player. Bindings can differ. |
| `TutorialSystemStateChanged` | Local only | Adjust local hints. Tutorial settings belong to each account. |
| `UbiservicesNewsReceived` | Local only | Refresh a news panel. Service responses can arrive at different times. |
| `UplayActionUnlocked` | Local only | Display account feedback. Use a shared in-game milestone for company progress. |
| `UplayRewardUnlocked` | Local only | Display account rewards. Avoid granting company goods from this callback. |
| `WorldMapClick` | Local only | Update a map overlay. Zooming to an object can also reach this path. |

### EnterUIState example

**Can I show a hint when a player opens a menu?** Yes, if you have a verified client-side UI callback that only shows the hint. Only the player opening the menu needs to see it.

**Can I use an XML trigger with `EnterUIState` and only `ActionPlaySound`?** Avoid it in multiplayer. Even if the sound is harmless, the trigger itself can complete, reset or register a child on just one machine. If you only have that XML trigger, use the [single-player gate](#xml-pattern-for-a-single-player-feature).

**Can I reward the player for using the menu?** If the goal is to buy an item, check the synchronized purchase result. If merely opening the menu must count, there is no verified shared signal for that here. Switching to `ConditionGUIEvent` still leaves the input local.

## Other condition templates

| Template | MP use | What to check |
| --- | --- | --- |
| `ConditionActiveSession` | With checks | Serp reports that any Coop peer in the session can satisfy it. It cannot identify the client running Lua. |
| `ConditionCorporationDifficulty` | Avoid | Serp reports probable MP failures. The affected setups remain uncertain. |
| `ConditionGUIEvent` | Local only | Use the shared outcome of a button press for gameplay. |
| `ConditionIsMultiplayer` | Yes | Negate it **above** a single-player branch. Counting companies misses one-company Coop. |
| `ConditionObjectSelected` | Verify target | Separate template from `ObjectSelected`. Check the object and owner. Selection alone cannot identify the acting Coop peer. |
| `ConditionObjectSpawnedObject` | Avoid random pools | Prefer a fixed `ExecutionObject`. Serp reported desyncs with random AssetPool choices here and in `ActionSpawnObjects` → `SpawnGUID`. |
| `ConditionTextPopupClosed` | Local only | Several letters can share the same layout. Closing one cannot reliably confirm a specific letter. |
| `ConditionUnlocked` | With checks | Check an existing synchronized unlock. For a future unlock use `ConditionEvent` with `GUIDUnlocked`. Both depend on how the unlock was created. |

See [session and selection](synchronization.md#session-and-selection-conditions), [randomness](synchronization.md#randomness) and [UI observations](../gameplay/trigger-conditions.md#events-ui-and-quests).

## Why the order of conditions matters

Each computer simulates all companies. In Coop, several players (peers) can control one company (participant).

**Separate companies.** Alice leaves the Old World. Her computer can react to the local leave immediately. Bob's computer also simulates Alice's company, but may still be waiting for the shared command. If the two machines register a child in different simulation steps, they can disagree even though Alice is the only person playing her company.

**Coop.** Suppose only one player closes a notification. Their computer can activate a child condition immediately. The other computer may still be waiting for the notification. Vanilla can include that child registration in its multiplayer check **before it knows whether the child succeeds**. A later false result, a timer or an empty action list cannot undo a registration that has already happened.

For a single-player feature, compare these two orders.

| Parent | Child | Multiplayer consequence |
| --- | --- | --- |
| `SessionLeave` | Negated `ConditionIsMultiplayer` | A local leave can already activate the multiplayer check on just one machine. |
| Negated `ConditionIsMultiplayer` | `SessionLeave` | The parent stays unsatisfied in multiplayer. The child cannot advance this branch. |

### XML pattern for a single-player feature

Use this fragment at `Asset/Values/Trigger` for a simple trigger. Put the existing actions at the comment. Keep any unrelated branches separate. For a repeating feature, check that its reset starts the intended sequence again.

```xml
<Trigger>
  <TriggerCondition>
    <Template>ConditionIsMultiplayer</Template>
    <Values>
      <Condition />
      <ConditionIsMultiplayer />
      <ConditionPropsNegatable>
        <NegateCondition>1</NegateCondition>
      </ConditionPropsNegatable>
    </Values>
  </TriggerCondition>
  <SubTriggers>
    <Item>
      <SubTrigger>
        <Template>AutoCreateTrigger</Template>
        <Values>
          <Trigger>
            <TriggerCondition>
              <Template>ConditionEvent</Template>
              <Values>
                <Condition />
                <ConditionEvent>
                  <ConditionEvent>SessionLeave</ConditionEvent>
                </ConditionEvent>
                <ConditionPropsNegatable />
              </Values>
            </TriggerCondition>
          </Trigger>
        </Values>
      </SubTrigger>
    </Item>
  </SubTriggers>
  <!-- Insert the existing TriggerActions block here. -->
</Trigger>
```

This disables the branch in multiplayer. To support multiplayer gameplay, use a verified shared result for the intended company. Reversing the order of a gate and an event can change when listening begins. Test the first occurrence as well as later ones.

## Before release

1. Test a fresh registration. An old save can retain the previous trigger definition. Then reload and test again.
2. Try separate companies first. Have just one player change sessions or skip the movie. Repeat in Coop with two peers in the same company looking at different sessions.
3. Check that the right company receives the effect exactly once. Test a second occurrence and a different order of clicks. A synchronized command sent by both Coop peers can double a reward without a desync.
4. If the peers diverge, compare the earliest differing trigger registration as well as later actions. Record the GUID, participant, step and what each player did.

## Evidence and limits

The first table covers all 27 events explicitly marked NonNetwork in this Anno 1800 build. The flag affects condition tracking. It does not determine delivery. “Local only” is a recommendation even for events with both local and network paths. An unlisted condition still needs its own review. The event groups come from the local static audit of Anno1800.exe with SHA-256 `B02B7B98761D6138093010B0E01C327C14F904822A4391D2C32A10E27E709535`. The detailed chapters `reverse-engineering/nonnetwork-event-delivery.md` and `reverse-engineering/nonnetwork-conditions.md` belong to the [native documentation](https://github.com/Serpens66/Anno-1800-NativeModBase/blob/main/Documentation/README.md) and are pending publication. Client-side findings cannot rule out every indirect caller. See also [Serp's recorded tests](../reference/personal-test-evidence.md) and [trigger design](../gameplay/triggers.md). No new in-game or multiplayer tests were run for this guide.
