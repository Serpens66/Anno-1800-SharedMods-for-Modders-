# ConditionEvaluateTextSource native audit

## Vanilla schema and use

The supplied Vanilla extraction contains one instance with a configured `TextSourceString` in the searched asset XML. Asset `103532`, `CUT ---TutorialHint_DLC11_SB035_LoseTarget_DISABLED`, uses the condition inside a nested `PreConditionList`. It sets `[PlayerHasLostTargetShip]` and `ComparisonValue=1`, with no operator or negation override. The example's TextSource is a Boolean binding in the audited executable (registration near `0x126D6F0–0x126D711`), so the supplied comparison value is not evidence that a numeric comparison ran. The asset name marks cut content, and this example does not establish behavior in active tutorial flow or ordinary subtriggers.

The templates provide `Condition`, `ConditionEvaluateTextSource` and `ConditionPropsNegatable`. The latter defines the Boolean `NegateCondition`. The field schema declares `TextSourceString` as a string, `ComparisonType` as a choice from dataset `259` (`ComparisonOperator`), and `ComparisonValue` as a float. The base and PC properties set `AtLeast` by default. The operator IDs are `AtLeast=0`, `AtMost=1`, `Equals=2`, `LessThan=3`, and `MoreThan=4`.

## Native evaluation order

The following RVAs refer to the [audited Anno1800.exe hash](native-call-logging.md#verify-the-target). The config routine at `0x1927300` binds the three fields at object offsets `0x170`, `0x178` and `0x17C`. The derived constructor at `0x1AF5EF0` installs vtable `0x51D1228`. Its evaluator at `0x1AF61D0` evaluates the configured expression through `0x773930` and only enters the parsing sequence for result tag `4` (the wide-text result inspected here).

1. **Boolean parsing comes first.** The helper `0x54E20` accepts exact `true`, `false`, `True`, and `False`. It also attempts base-10 integer parsing. The checks at `0x54F6D–0x54F7C` require some characters to have been consumed and no parser error. They do not require the entire text to be consumed. The result at `0x54F7E–0x54F8C` is `parsedInteger == 0`. Thus plain text `0` becomes true, `2` becomes false, and `0.5` also becomes true because of its integer prefix. At `0x1AF62D4–0x1AF62E3`, a successful Boolean parse returns directly through cleanup without fetching either comparison field.
2. **The numerical operators are present.** Only after Boolean parsing fails does the evaluator try a floating-point conversion. At `0x1AF6347–0x1AF63D7` it reads the two comparison fields and implements all five operators. A further integer fallback at `0x1AF63E4–0x1AF6485` truncates the configured float threshold to an integer before comparing.
3. **An unhandled result has the same local return value as true.** A result tag other than 4 or failure of all parsing reaches `0x1AF6487` and returns zero. The successful Boolean true path also returns zero, while Boolean false returns `0xFFFF`. The shared wrapper at `0x13CBE70` invokes this evaluator through vtable slot `0x108` and swaps these return values when the wrapper's negation flag is set. Both zero returns reach exactly the same negation logic.

The static path explains two ways the XML operator and threshold can be bypassed. It does not tell us which route the actual historical expressions took. Serp's notes report that the participant-ID comparison and several getter/cost expressions appeared always true, while one spelling of `MilitaryShipScore` appeared always false. A visible value in Lua or an infotip does not establish the tag and text returned to this evaluator. The predecessor observations remain in the [personal test evidence](../reference/personal-test-evidence.md) and [condition notes](../gameplay/trigger-conditions.md#numeric-text-sources-storage-buffs-and-item-activation).

An in-game trace can distinguish these cases by recording the tag at `0x1AF629E`, the wide string passed to `0x54E20` on the tag-4 path, the parse result, and whether the comparison sites are reached. Hold the source value fixed and change only the operator or threshold. Use both literal Boolean controls and numeric test values with known nonzero and zero integer parts. Game, save/load and multiplayer tests remain pending.

## Source fingerprints

| Input | Position and SHA-256 |
| --- | --- |
| `assets.xml` | Lines 4476686–4476990, including the condition at 4476975–4476983. `08b6cc7023aa1d834f2e6c2042848a3b3e2f13fcc44735a6248f6b6622d42c6a` |
| `templates.xml` | Lines 1078–1083. `099e887c72f97e3a443944e90d45ea544a3d83dd3dd440bf1e420ed709a187f8` |
| `properties-toolone.xml` | Lines 1755–1773 and 3727–3732. `bf8b81d19a54ab1e7086bc7d47e0239857335422cec6e299b527ef77d462593b` |
| `properties.xml` | Lines 584–586. `a9d10e0c450908ab8f7fb15d29852996a912eea536ccda7855f175cfd972c200` |
| `propertiespc.xml` | Lines 572–574. `8846f36dba523ac7dd2f34533b26ef6d25f54680a9e8df355304ee9178973bf3` |
| `datasets.xml` | Lines 509–538. `814e866f3bd38b271e0aa4fa91a1080e9e64121d54431d98c74d916739c30a48` |
| Serp's original notes | `HowTo.xml:1486–1515`. The intervening `ConditionThreshold` tests concern that other condition. The participant-ID test is also preserved in `shared_WhichPlayer_Condition`, asset patch lines 1218–1232. |

The Vanilla archive build was not independently fingerprint-matched to the executable. The native field and operator mapping above was checked in the executable itself.
