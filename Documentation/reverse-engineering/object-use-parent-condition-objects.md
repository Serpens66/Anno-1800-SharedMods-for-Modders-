# ObjectUseParentConditionObjects

`ObjectUseParentConditionObjects=1` selects a separate native path for obtaining an action's targets. The filter asks the condition in the action context for its object list. This requires a specific condition interface and a context that still resolves to that condition. Most runtime condition classes lack the interface. Some implementations retrieve quest-related objects or evaluate a collection again during action execution.

## Conditions with a native object provider

The Windows executable with SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535` has nine concrete classes with the interface used by this branch. The class list comes from enumerating MSVC complete object locators, following their inheritance descriptors to interface type descriptor `0x5F4DB60`, and checking for the corresponding secondary vtable and first callable slot. The runtime condition name table at `0x52BB1B0` and factory jump table at `0x1930A10` identify the classes. These runtime indices differ from ToolOne's `ConditionType` dataset IDs. All addresses below are RVAs.

| XML property | Runtime index | Provider | What the provider returns |
| --- | ---: | --- | --- |
| `ConditionShipsInRange` | 22 | `0x168F460` | Copies the stored `ValidTargets` vector at condition offset `+0x1D8`. The evaluator inserts range-query matches there at `0x168F123`–`0x168F164`. The separately stored `TargetObjects` at `+0x1C0` are the objects the ships approach. |
| `ConditionGoodsInRange` | 21 | `0x1AFBF20` | Copies the recorded object list when its internal availability flag is set. Otherwise it returns an empty list. `GoodsInRangeType` and `AllowKontors` are part of the condition's matching rules. |
| `ConditionShipyardState` | 39 | `0x1690F60` | Enumerates shipyards on request. Callback `0x1693650` appends OIDs after checking the configured owner and whether the construction queue is empty. |
| `ConditionPhotographObject` | 42 | `0x1685A10` | Uses the quest area when available and enumerates through `0xB00EA0` with its object callback at `0x1694380`. The provider belongs to this underlying condition. The outer `ConditionQuestPhotography` is a distinct runtime type. |
| `ConditionQuestPickup` | 26 | `0xA2D080` | Returns the stored `LastCollectorID` as one object reference when the ID is present. The object is the collector, which can still resolve after pickup. |
| `ConditionQuestPicturePuzzle` | 34 | `0xA2FBD0` | Enumerates candidates using the stored `ItemStorageArea` through `0xB00EA0` and callback `0xA80510`. The source is area-based. |
| `ConditionQuestDelivery` | 9 | `0x1AC8370` | Gets a related quest delivery condition through `0xA723B0`, obtains its object list, and applies the delivery-specific predicate at `0x1AF0F80`. Missing delivery context gives an empty list. |
| `ConditionQuestDestroy` | 28 | `0x1ACB500` | Uses a quest-related object provider and its own predicate. The output requires initialized quest data and object references that still resolve when the action uses them. |
| `ConditionQuestEscort` | 18 | `0x1AD33C0` | Uses a related provider in the escort quest and filters its object list. Missing escort quest context gives an empty list. |

`ConditionPlayerCounter`, the generic `ConditionEvent` used for object-built events, `ConditionObjectPosition`, `ConditionObjectSelected`, `ConditionObjHPCheck` and `ConditionTutorialInteraction` are outside that native interface list. This explains the lack of direct handoff in Serp's tests. A Boolean success and an object provider are independent. In particular, a visible result from a tutorial hint does not establish how its success actions obtained their targets. [Earlier test notes](../gameplay/trigger-conditions.md#area-session-and-object-propagation)

## Use in a trigger or objective

Place the provider condition where the action receives it as its parent, and put the flag in the action's actual `ObjectFilter` property. A direct `TriggerCondition` with immediate `TriggerActions` is the simplest arrangement to verify outside a quest. For a quest objective, use the objective's `ConditionQuestObjective/OnSuccessActions` path. When there are subconditions, delayed actions, action lists shared between triggers, or separate quest success handlers, verify the condition context seen by the consumer before relying on it.

For a test with two moving ships, use `ConditionShipsInRange` as the direct trigger condition. Set `Range`, `TargetObject_sir`, and the ship and target owner filters in the condition. Arrange that exactly one of the moving ships enters the range. This `TriggerAction` fragment goes inside an existing `TriggerActions/Item`. The condition supplies the objects that the action tries to stop.

```xml
<TriggerAction>
  <Template>ActionStopObjectMovement</Template>
  <Values>
    <Action />
    <ActionStopObjectMovement />
    <ObjectFilter>
      <ObjectUseParentConditionObjects>1</ObjectUseParentConditionObjects>
    </ObjectFilter>
  </Values>
</TriggerAction>
```

`templates.xml:1568` declares `ConditionShipsInRange` and its session defaults, including `AllowParentConditionSession=0`. `assets.xml:781965` shows an instance of the condition. `templates.xml:643` declares the action with `ObjectFilter`, and `assets.xml:4039679` shows the action shape with an ordinary GUID filter. Native `CActionStopObjectMovement::OnExecute` at `0x1542590` calls the object-list helper at `0x15425E8` → `0xA58A40`. The fragment combines these traced paths. It has not been run in the game.

The parent-object branch is selected before the ordinary GUID, participant, area and session search. Putting `ObjectGUID` or `CheckProcessingParticipantID` beside the flag does not narrow the inherited list through that ordinary search. Keep the restrictions in the provider and check any eligibility tests specific to the action. The list-returning wrappers can apply their own `MaxObjectCount`. An unsupported parent also does not switch back to the ordinary GUID search. In a quest, it can instead feed the separate quest fallback below.

`TargetUseParentConditionObjects` is the equivalent authoring field for `ObjectTargetFilter`. The conversion handlers at `0x22FC559` and `0x2310259` read the object-side and target-side fields respectively. The target-side list only matters to actions that consume that second filter. `CActionMoveObject::OnExecute`, for example, calls the shared list helper for both filter members at `0xAA1E8E` and `0xAA1EFF`.

### Explicit Vanilla flags

The extracted `assets.xml` has six positive object-side flags and no target-side instance. Every positive flag is in a tutorial-style speech bubble filter. The presence of the flag says which branch the filter requests and does not prove which object the player saw in each case.

| Asset | Field location | Native reading |
| --- | --- | --- |
| `136342`, Trigger Second Dialog | `ActionSpeechBubble`, line 4155877 | The direct trigger condition is `ConditionPlayerCounter` with `CollectablesCollected`. Its native type lacks the interface. |
| `103798`, Paloma Q3.1 bis hidden pick up | Quest success bubble at line 4399554 and `PickupObjective` success action at line 4399688 | The latter is the closest Vanilla pattern for handing a concrete object to an action. `PickupObjective` uses `ConditionQuestPickup`, whose provider returns the collector. The quest-level success bubble is a separate call path. |
| `101312`, `102181`, `102185` | Quest success bubbles at lines 4401402, 4401801 and 4402203 | The assets use `A7_QuestDeliveryObject`. These quest-level bubble definitions do not by themselves establish that the delivery condition is the parent passed to the object filter at runtime. |

## Native dispatch and extension points

1. The runtime filter serializer at `0xA586DF` reads `UseParentConditionObjects` into the filter's `+0x56` byte, default zero. The resolver at `0xA58FF8` tests that byte and calls the parent-target path at `0xA5902B` → `0xA5AA80`. This branch bypasses the normal filter search.
2. The helper at `0xA57C90` tries the condition references carried by the action context. At `0xA73CD0` it uses C++ RTTI to cast the condition base (`0x5F43780`) to the object-provider interface (`0x5F4DB60`). On success it calls vtable slot zero at `0xA5AAD5`. It walks 16-byte object references at `0xA5AAD8` and passes resolved objects through the existing callback at `0xA5AB23`. `0xADE000` resolves a record's object ID when its cached pointer is empty.
3. If the cast fails or no condition reference is available, `0xA5AC20` obtains the quest ID and looks up the quest. It can enumerate the quest's separate object list through `0xA5AC72` → `0xA5AD90`. Outside that context it can produce no objects. A provider returning an empty list follows the provider path and does not take this fallback.

A targeted extension is feasible. A first hook would observe the actual condition type and returned OIDs at the parent-target branch. Then an existing condition such as `ConditionObjectPosition` could supply the matched objects via a mod-owned handler. Its factory case is `0x192FCA5` and its primary vtable is `0x51DABB8`. Its RTTI hierarchy contains the condition base and lacks the provider interface. The handler should capture the OIDs that pass the condition's predicate, preserve the condition's result, and deliver those objects through the existing action callback during the same evaluation/execution context. Verify the evaluator's exact match point and callback ABI before implementing it.

Scope the hook to explicitly supported condition types. Preserve native providers and the existing behavior for unhandled types. Store OIDs with their participant and session context, resolve them again before invoking the callback, and clear the result on failed evaluation, reset, or invalidated context. Per-invocation state is required for nested evaluations. In multiplayer, use the game's authoritative event or simulation context for gameplay effects. A client-local selection or tutorial click can differ between Coop peers.

A small build-specific detour at the dispatch or consumer is a better fit for the first extension than changing the condition's RTTI declaration. Flipping the flag, forcing the cast to succeed, or pointing slot zero at unrelated code cannot create the required subobject or result list. There is also no unique matching object to recover from a global counter in general. For an object-built event, the event's object identity would need to be captured while its payload is available. These are implementation designs derived from the static paths. No hook or game test was performed.
