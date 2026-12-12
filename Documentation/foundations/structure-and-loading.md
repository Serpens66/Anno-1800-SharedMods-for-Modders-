# Mod structure, metadata and loading

## The file overlay

An Anno 1800 mod contributes files under paths relative to the game's virtual data root. A mod folder is a package boundary; it is not a namespace that isolates identically named game files. Two mods contributing `data/scripts/init.lua` compete for that same path. Give custom Lua, models, textures, icons and audio an author-and-feature-specific directory, for example `data/serp/my_feature/`.

Use this layout for a new 1800 XML mod:

```text
my-feature-author/
  modinfo.json
  README.md
  data/
    config/export/main/asset/assets.xml
    config/gui/texts_english.xml
    author/my_feature/...
```

`assets.xml` contains a `ModOps` document, not a complete replacement of the extracted assets database. Its location identifies the original game file to patch. `templates.xml`, `properties.xml` and language XML have their own corresponding paths. Do not put an asset patch into a language file or copy 117's `data/base/config/export/assets.xml` path into an 1800 mod.

For ordinary custom resources, preserve the resource's game-relative path in every XML reference. Slashes inside game paths should follow existing working examples. Serp's Lua notes report that script filenames must be lowercase. Avoid depending on case-insensitive Windows filesystem lookup to establish what the game's resource lookup accepts.

Sources: [1800 file structure](https://jakobharder.github.io/anno-mod-loader/file-structure/), [guide structure](https://github.com/anno-mods/modding-guide/blob/main/getting-started/structure-of-a-mod.md), local `HowTo.xml`, lines 337-344; `Python Modding/info.txt`, lowercase-script note.

## Metadata

Always supply valid JSON metadata for a new mod. JSON examples in upstream documentation sometimes contain comments or omitted fields for illustration; comments are not valid strict JSON.

```json
{
  "Anno": 7,
  "Version": "1.0.0",
  "ModID": "my-feature-author",
  "ModDependencies": [],
  "LoadAfterIds": [],
  "DeprecateIds": [],
  "IncompatibleIds": []
}
```

Replace the example ID with a unique, stable identity. Changing a folder name is not the same as changing `ModID`. `Anno: 7` identifies Anno 1800 for tools; `Anno: 8` belongs to Anno 117. The current reference describes `Anno` as optional for 1800. Legacy manually installed 1800 mods can fall back to their folder name without metadata, but mod.io mods and mods discovered in subfolders need metadata according to the installation reference.

| Field | Meaning and limit |
| --- | --- |
| `Version` | Three numeric components are recommended. Use a major version change for a release that recommends a new game, a minor for additions and a patch for fixes. This convention does not itself prove savegame safety. |
| `ModDependencies` | Required mod IDs. Missing dependencies are reported; do not assume this field downloads or installs them. |
| `LoadAfterIds` | Ordering dependencies. Absence of the named mod does not itself generate a required-dependency warning. |
| `OptionalDependencies` | Optional integrations; inspect the tool/version that consumes this field. Current tooling moves development-only dependency information into `Development.Dependencies`. |
| `DeprecateIds` | IDs superseded by this mod. Do not add an unrelated ID merely to suppress a duplicate. |
| `IncompatibleIds` | Declared incompatibilities. A declaration is not a repair for conflicting resources or patches. |
| `Development` | Tool-specific settings such as `DeployPath`, `Bundle` and `Dependencies`. These are not Lua lifecycle hooks. |

The 1800 version parser compares numeric components, not decimal fractions: a metadata version `1.009` is not a decimal quantity. Existing workspace helpers use such historical spellings. Preserve their IDs and versioning when documenting or making a targeted change; do not independently renumber them.

Source: [Modinfo reference](https://jakobharder.github.io/anno-mod-loader/modinfo/), [pinned 1800 metadata/order implementation](https://github.com/jakobharder/anno-mod-loader/blob/8326b7c5a7648787c52f1252cd6e8ae60e593d1c/libs/xml-operations/src/mod_loading_order.cc). Display/localization metadata and the separately linked Modinfo specification must be checked before publishing a distributable mod.

## Loading order and nested helpers

There are normal and late phases. `LoadAfterIds: ["*"]` places a mod in the late phase. A normal-phase mod cannot load after a late-phase mod by naming it alone. A late compatibility patch must also use `*` if its prerequisite is late:

```json
{
  "Anno": 7,
  "Version": "1.0.0",
  "ModID": "postprocessing-author",
  "LoadAfterIds": ["*", "other-late-mod"]
}
```

Within a phase, explicit dependency ordering takes priority over historical alphabetical behavior. Cycles have undefined meaningful order; removing a cycle is part of fixing the integration. Folder prefixes such as `zzz` are not a substitute for dependencies.

`Condition="#mod-id"` means the mod is active. It does not mean its XML has already executed. Add the appropriate `LoadAfterIds` if your `Content` expression must see that mod's changes.

A nested mod has its own metadata and loading order, independent of the parent's order. Its activation follows its parent. A collection folder containing several independent mods is different: the folder is not itself a mod and has no activation identity.

Shared nested copies with the same `ModID` are deduplicated by version. The highest version is selected. Equal-version but different-content copies are unsafe: the reference only promises that one is chosen. Compare actual hashes and integrations, not just version strings. This is especially relevant to bundled Light/Medium/Ultra helpers in this workspace.

Source: [loading order](https://jakobharder.github.io/anno-mod-loader/loading-order/), [nested/shared mods](https://jakobharder.github.io/anno-mod-loader/file-structure/).

## Release archives and linked submods

A Windows development tree can use directory junctions to keep one source for both a standalone mod and its bundled copy. A release must contain ordinary files under each intended submod path. Compare the finished archive's file paths and bytes with the resolved source tree before upload. For submods promised in a public description, also check their ModIDs against an explicit list so that a directory missing from the source tree is detected. Give an unreadable target or a junction cycle an actionable build error.

The Community Patch downloads demonstrate this distinction. Releases 1.025 and 1.0261 each contain 36 mod manifests. Release 1.0262 contains 18 and omits exactly the 16 local junction subtrees, including two nested manifests. The Windows Python 3.12.8 copy-and-ZIP test reached all 36 manifests. This identifies the omission pattern and a working local pack path. The historical step that generated the incomplete archive is unverified. These are archive and filesystem observations. [Download 1.0261](https://g-4169.modapi.io/v1/games/4169/mods/5121313/files/7945356/download) · [Download 1.0262](https://g-4169.modapi.io/v1/games/4169/mods/5121313/files/8220476/download)

## Installation, activation and diagnostics

The current 1800 reference lists the user's `Anno 1800/mods` folder and the installation's `mods` folder. This workspace is a development collection, not automatically the folder the running game reads. Inspect the user's chosen installation and deployment configuration before copying a finished mod.

Manual mods can be disabled with a leading `-` on their folder or ZIP name. The reference says this is unavailable for mod.io folders and discourages changing it while the game runs. Alternatively, `activation.json` in a manual mods folder contains:

```json
{
  "disabledIds": ["my-feature-author"]
}
```

The audited PC build 18.4 constructs the plural filename `activations.json` in its loader. The public reference uses the singular filename above. See the [build-specific discrepancy](../reverse-engineering/modloader-startup.md#activation-filename-on-this-build).

This uses metadata IDs, with folder-name fallback for legacy mods. Anno 117's `active-profile.txt` is not an 1800 profile mechanism.

The reference supports ZIP-contained 1800 mods but warns about island files in ZIPs. For map/island work, use an unpacked installation when following the documented procedure. A game start creates a new loader log under the user's `Anno 1800/log/mod-loader.log`. Examine loading order, missing IDs, unmatched paths and parse errors before diagnosing game logic.

Source: [installation](https://jakobharder.github.io/anno-mod-loader/install/), [activation](https://jakobharder.github.io/anno-mod-loader/profiles/), [debugging](https://jakobharder.github.io/anno-mod-loader/debug/).

### Comparing intermittent startup failures

Preserve the game log and a copy of the loader log before restarting. Match the opening game-log timestamp to the loader pass, then compare the order of the mod entries, patch diagnostics, ToolOne data finalization and the main-menu marker. A `Load` entry shows that the loader selected that mod for a pass. `Loading complete` marks the end of the pass. Check a concrete mod effect in the same run to establish runtime visibility. [Modloader troubleshooting](https://jakobharder.github.io/anno-mod-loader/debug/)

In the local 2026-12-12 incident on PC build `18.4.1412158.165275`, Serp reported a failed start. The game reached `Startup Complete (A)` at 05:30:30. The first preserved loader excerpt listed the console mod at 05:31:39.458 and completed that pass at 05:31:41.751. The following start listed it at 05:33:04.818 and completed its pass at 05:33:06.007, ahead of the same UI marker at 05:33:21. ToolOne logged the same first three checksum values in both starts, with its second and third values appearing after the marker in the first start and before it in the second. The first loader excerpt came from a pre-restart command in the original investigation. The original complete file was superseded at restart. These observations establish a change in startup ordering. The trigger for the later loader passes and a working in-game comparison are unverified.

Vanilla `assets.xml` identifies infotip 19755 as `ModdingList`. In `export_bin_infotips.xml` (SHA-256 `8D2DF52BB2EAC4B5A942BDB7BE490FFA2B8407DF9782E65DBCE1AEFA4B210A26`), its row count comes from `[Mods ActiveAccountMods Count]`. Each row resolves its icon and text separately through the same list. The header uses text GUID 18248, also used by the savegame-diff tooltip 18252, which reads a different list. Serp later confirmed that on the first start the browser showed only online entries, apparently disabled. On the second start the local entries returned, while the main-menu tooltip in the screenshot showed five rows with text `0`. The tooltip symptom persisted into the third start. In that third start the loader completed at 05:36:35.784 before the 05:36:51 UI marker. The second and third loader logs contained identical messages after stripping timestamps. Serp confirmed the console key still opened the console with the zero labels present. The reason for the row texts and any persistent account-state change remain unverified. The [native startup audit](../reverse-engineering/modloader-startup.md) traces the ordering dependency shared by local and online mods. Keep the tooltip observation independent of a patch-effect observation.

## Reloading and historical external-loader code

Serp's notebook records reload limitations: graphics do not refresh reliably through `mods.reload()`, changed keybinding commands can retain the old command, target matches can require a restart, and QuestPool cooldowns/limits can reset. Advanced Lua helper comments contain additional reload concerns. A reload is not equivalent to closing and restarting the game, or loading a newly created save.

The pinned repository contains older external-loader integration, including Python forwarding and a file watcher. Its `external-file-loader/src/mod_manager.cc` still recognizes `start_script.py`, scans only its historical folder arrangement and treats `.xml` as patchable. These remnants must not override current integrated-loader documentation about nested mods, binary patches or Lua. The reusable `xml-operations` implementation is the inspected source for ModOp semantics; provenance is recorded per component.

Ubisoft confirmed the integrated PC loader in April 2023. Game Update 18 added the mod.io browser in August, and GU18.1 subsequently fixed a load-order issue for identical files. Use the release boundary when interpreting older installation or ordering reports. [Ubisoft's April follow-up](https://www.anno-union.com/union-update-news-patch-plans-and-a-community-spotlight/) [GU18](https://www.anno-union.com/updates/anno-1800-pc-game-update-18/) [GU18.1](https://www.anno-union.com/updates/anno-1800-pc-game-update-18-1/)

Do not install historical replacement Python DLLs as a step in a new integrated-loader workflow. Python remains useful outside the game for extraction, XML/XPath checks, generation and analysis.


For composition rules beyond metadata, see [Mod compatibility](mod-compatibility.md): prepare missing containers, retain foreign list entries and anchors, and distinguish declared ordering from compatible behavior.
