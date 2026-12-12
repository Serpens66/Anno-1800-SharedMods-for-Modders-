# Integrated modloader startup in Anno 1800 18.4

The Windows x64 `Anno1800.exe` audited on 2026-12-12 reports build `18.4.1412158.165275`. Its SHA-256 is `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. The table records module-relative addresses. Instruction evidence comes from Capstone 5.0.7 and the PE exception table. State names in prose describe observed behavior. The original symbols are unavailable.

## Startup gates and the online dependency

| RVA | Static instruction evidence |
| --- | --- |
| `0x3B6670`, `0x3B6390` | Read `AnnoFeatureSwitches/EnableModLoader` and `EnableModio`, respectively. The general query returns 2 on its readiness guards and starts from false when looking up a setting whose optional value is absent. The diagnostics at `0x3C3492` and `0x3C355F` map the general switch as 0 disabled, 1 enabled, otherwise unknown. |
| `0x3B6222–0x3B62AF` | Account event discriminator 5 enters startup state 2 when the preceding state is 0. For an unknown switch value, this path reads the account fallbacks `ModLoaderFeatureSwitch` and `ModioFeatureSwitch`. It stores the resolved values at offsets `+0x38` and `+0x3C` in the manager. The polling path at `0x3B52B6` re-queries the pair only when at least one still has value 2. |
| `0x3C10E2`, `0x3C12CA–0x3C12EE` | The state update first requires a nonzero manager byte at `+0x69`. In state 2 with both switches enabled it queues `InitModio` through `0x3BF7C0` and returns. When the general switch is enabled and the online switch is anything other than 1, it sets state 4 directly. With the general switch set to 0 it sets state 1. |
| `0x3BF8C0`, `0x3BFB85`, `0x3C06E3`, `0x451FCD` | The queued startup function can put the manager in state 3. The `InitModio` callbacks reached through vtables `0x50B3F10` and `0x50B3F48` set state 4 and state 5, respectively. The state 4 callback also handles the `Connected to mod.io.` message. |
| `0x3C1184–0x3C12B6` | Entry to state 4 or 5 invokes common loader setup `0x3C0A90`. State 4 can queue `ListMods` first in the same update. State 3 falls through the state dispatch without calling loader setup. The previous state at `+0x34` prevents repeating entry actions on every update. |
| `0x3C0AB9–0x3C0AC7`, `0x3C0ECF–0x3C0EEA`, `0x3BC984–0x3BC995` | Loader setup returns early on a nonzero byte at `+0x62` or if the general switch is not 1. It collects the online locations only when both switches equal 1. The common patch function `0x3BC950` also returns early on a null manager global or a general switch other than 1. The actual loader call at `0x3BCAE9` enters `0xA5160`, which logs the start and end of the pass. |
| `0x23BE9B0–0x23BEA12` | The UI transition to `Startup Complete (A)` uses its own state and scene-object flag. This decision contains no check of the mod manager state or the load-pass completion. |

This creates an ordering dependency shared by local and online mods. When the online initialization is queued, its completion path is a prerequisite for the normal initial local patch pass too. The UI can reach the menu while the patch pass is still pending. The general feature switch and the common entry-point guards provide additional paths that can prevent a load attempt. On exiting the browser, `0x3C6660` has a separate `OnExitModBrowser - start Reload` job. Its callback at `0x451DD0` can invoke the same patch function. The existence of this route does not establish that it caused the later passes in the incident.

## What the 2026-12-12 runs establish

In the failed 05:30 start, the UI marker preceded the first preserved loader pass by 69 seconds. In the 05:32 and 05:36 starts the loader completed about 15 seconds before that marker. Serp reports that the first run's browser omitted local mods and that online mods were also ineffective in the failure mode, where the UI can show mod.io identifiers. The browser showed local mods again on the second run. The separate tooltip symptom, five rows with text `0`, persisted across the following launches. Serp confirmed that the console key worked despite those zero labels, establishing a concrete runtime effect of the console mod. See the [startup log comparison and the tooltip binding](../foundations/structure-and-loading.md#comparing-intermittent-startup-failures).

The logs do not identify the manager state at the first UI marker, the two feature-switch values, or the `InitModio` completion result. An outstanding initialization callback is consistent with the code and the observed ordering. A feature switch initially unresolved or disabled can also block the common entry point. The captured evidence does not establish which path fired on the failed boot, whether an account state was changed, or whether the incident matches the startup issue addressed in [Game Update 18.3](https://www.anno-union.com/updates/anno-1800-pc-game-update-18-3/).

For a future failing and control startup, log the switch writes at `0x3B52C7`, `0x3B52D2`, `0x3B6269`, `0x3B627E`, and `0x3B62A8`; the initialization enqueue at `0x3C12DA`; the callback state writes at `0x3C06E3` and `0x451FCD`; the common patch entry and actual loader call; and the UI marker at `0x23BE9FA`. Pair them on the same timeline before selecting a fix. No live debugger trace or game modification was performed for this audit.

## Deterministic isolated dispatcher test

On 2026-12-12, a Windows x64 Python harness checked the executable hash, copied the entire native dispatcher at `0x3C10C0–0x3C1305` into private memory, and executed its original instructions with a synthetic manager. External calls were stubbed. The harness counted entry to `InitModio`, shared loader setup and the `ListMods` job constructor. It injected the states written by the online callbacks instead of running their code.

| Synthetic input or transition | Calls to shared loader setup |
| --- | ---: |
| State 2 with both feature switches enabled | 0. One `InitModio` call. |
| State 3 for two successive updates | 0 in both updates. |
| Transition from state 3 to state 4 | 1. One `ListMods` constructor call. |
| Next update still in state 4 | 0. |
| Transition from state 3 to state 5 | 1. |
| State 2 with the online switch off | 0 on the first update, which selects state 4. One call on the next update, without calling `InitModio`. |
| General loader switch disabled or unknown, or manager readiness guard closed | 0 in each case. |

All eleven assertions passed. This executes the native decisions and demonstrates that a pending state withholds shared setup, while either completion state releases that gate. It does not execute the loader worker or apply patches, start the UI, contact mod.io, or establish which state occurred in the historical failed boot.

## Candidate intervention boundary

The normal initialization path calls the common patch function at `0x3C1058` and sets manager byte `+0x62` at `0x3C105D` on return. The common patch function also has early returns. The byte therefore identifies an initialization attempt and cannot alone prove that the patch work ran or that its consumers finished. The UI code at `0x23BE9FA` emits telemetry and then commits the UI state transition at `0x23BEA06`. A native readiness gate would need to defer the transition or the affected game actions while the update loop continues. It would also need explicit terminal handling when mod loading is intentionally disabled or startup fails. Which earlier data consumers should be gated, as well as native bootstrap and safe integration, remain to be verified before an implementation.

## Activation filename on this build

The reference describes `activation.json`. This executable's parser at `0xAAE40` constructs `activations.json` at `0xAAE83` and is reached twice from the actual loader function. Both filename variants were absent in both manual mod roots in this investigation. This filename observation is for the inspected build. [Mod activation reference](https://jakobharder.github.io/anno-mod-loader/profiles/)

