# Attack side-notification audit

**Serp's in-game confirmation, reported 2026-12-12.** In the reported attack scenario outside diplomatic war, hits produced repeated attack side notifications despite the expected cooldown. The XML changes Serp tried had no effect on that behavior. The exact build, XML edits and test setup were not supplied in the follow-up. Public players also report repeated warnings both with a Pirate Flag and during ordinary war. [Steam reports](https://steamcommunity.com/app/916440/discussions/0/595158831570486665/)

## Extracted Vanilla data

| Item | Verified in the local extraction |
| --- | --- |
| Ship warning | Asset `500694`, `ShipUnderAttack_Owner`, is a military warning using `SideNotification`. Title and body text GUID `11621` resolves to "One of your ships is under attack!" Subtitle GUID `265210` resolves to "Ship under attack!" The asset explicitly sets `BaseNotification/NotificationBlockingTime` to `900000`. |
| Building warning | Asset `501653`, `BuildingUnderAttack_Owner`, uses the same title GUID but its body GUID `21932` describes a building. It inherits the `SideNotification` template override of `0` for blocking time. The base property default is `50000`. |
| Jump behavior | The `SideNotification` property default is `HasJumpLocation=1`. Its schema describes that field as controlling the option to jump. Asset `501378` explicitly sets `HasJumpLocation=0`. The attack warnings supply no override. The jump option is a separate setting from the native decision to emit these two warnings. |
| Pirate Flag | The Pirate Captain's Black Flag buff sets `VehicleUpgrade/ActivatePirateFlag=1`. The schema describes attacking ships outside a diplomatic war. The participant profile's `AttackableThroughPirateFlagItem` is a separate eligibility control. The schema and values provide no link to the notification cooldown. |
| Other notification sources | The schema exposes `ActionNotification`, whose allowed notification templates include `SideNotification`. The two warning GUIDs above occur only as their own definitions in the searched main `assets.xml`. Searches for the ship-warning GUID and its notification names in the extracted Lua sources did not reveal a dispatcher. |

Source positions in this extraction are `assets.xml:1342283–1342320` and `2359675–2359735`, `templates.xml:11415–11427`, `properties.xml:7013–7053`, `properties-toolone.xml:6834–6843`, `30422`, `30668`, `54289`, and `62120`, and `texts_english.xml:123701–123718` and `229633`. Neither warning definition has a `BaseAssetGUID`. The source set was the configured local Vanilla extraction. Its precise archive build has not been independently matched to the executable.

## Native dispatch and blocking

All RVAs below refer to the [inspected executable hash](native-call-logging.md#verify-the-target).

| Stage | Static evidence |
| --- | --- |
| Damage caller | At `0xCE8AA4` the inspected positive-hit path calls `0x8B5B80` after testing for a source object and a manager. The call supplies the affected object's reference. |
| Select and gate the warning | The function looks up state and exits for missing entries or one state value. A component lookup selects the immediate GUID `501653` at `0x8B5D3E` or `500694` at `0x8B5D4A`. It tests bit 2 or bit 0 respectively before sending and sets the corresponding bit at `0x8B5E36–0x8B5E40` after dispatch. The record's reset behavior and its relationship to diplomatic war are unverified. |
| Dispatch with object and location | `0x8B5E02–0x8B5E21` builds a payload containing the warning GUID, object reference data and location values. `0x8B5E29` calls `0x950350` with that payload in `R9`. The direct and queued paths traced from there converge at `0x96B5C0`, which resolves the asset and passes the notification object to `0x3D09A0`, identifiable by its `AddNotification` diagnostic strings. |
| Read the cooldown and register it | The native field binding at `0x2072813–0x2072821` associates `NotificationBlockingTime` with offset `0x20` of the base config. The constructor at `0xB980D5–0xB980D9` copies it to offset `0x70` of the runtime notification. `AddNotification` checks earlier entries for a virtual match at `0x3D0DB0–0x3D0DD1` before proceeding. After an accepted insertion, `0x3D111B–0x3D113B` checks the duration and registers a block with expiration equal to its clock value plus that duration. The SideNotification matcher at `0xB9EF60` compares multiple fields and calls a base matcher. The complete matching criteria and expiration lifecycle were outside this audit. |

The static audit establishes a native dispatch path and a notification manager that consumes the XML duration. Serp's result establishes that the cooldown had no observable effect in the tested case and that the tried XML changes did not resolve it. The exact queue-insertion count and the native cause remain open. The building warning also uses the ship warning's title even though the body and effective blocking duration differ.

## Trace the confirmed behavior

Use the [logging breakpoint](native-call-logging.md#log-the-attack-notification-dispatch) on a disposable single-player save. Compare the same type of victim and attack in a regular war and in a Pirate Flag engagement outside war. Keep the session, camera visibility and notification settings fixed. Record individual damage events, dispatch attempts for `500694`, visible side notifications and voice lines separately. Repeating hits from one attacker against one victim isolates that case before testing multiple attackers, moving ships or other sessions.

If dispatch count exceeds visible entries, trace the downstream match and queue decision on a second pass. If visible entries exceed the traced ship dispatches, record the building GUID and any alternative sender before choosing an interception point. For a trace with edited XML, retain the exact patch and compare the duration loaded into the notification object with the match and queue decisions. The static audit did not independently repeat Serp's in-game test.

## Source fingerprints

| Vanilla source | SHA-256 |
| --- | --- |
| `assets.xml` | `08b6cc7023aa1d834f2e6c2042848a3b3e2f13fcc44735a6248f6b6622d42c6a` |
| `templates.xml` | `099e887c72f97e3a443944e90d45ea544a3d83dd3dd440bf1e420ed709a187f8` |
| `properties.xml` | `a9d10e0c450908ab8f7fb15d29852996a912eea536ccda7855f175cfd972c200` |
| `properties-toolone.xml` | `bf8b81d19a54ab1e7086bc7d47e0239857335422cec6e299b527ef77d462593b` |
| `datasets.xml` | `814e866f3bd38b271e0aa4fa91a1080e9e64121d54431d98c74d916739c30a48` |
| `texts_english.xml` | `e86ed2baec84581974dced4e5bfb8f1c5eed79df085d14494ed85b5fece08ace` |
