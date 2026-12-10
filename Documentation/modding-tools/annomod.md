# Annomod CLI for Anno 1800

Use Annomod to inspect how the embedded Anno 1800 loader applies a patch without launching the game. Use `show` for the native asset, `diff` for the change, `patch` for an output to assert against, and `check` for mod-wide diagnostics. Complete the [feature-specific Vanilla audit](../foundations/vanilla-research.md) before choosing a game-dependent change.

## Set up the CLI

Download and unpack the [annomod-tools release](https://github.com/jakobharder/anno-mod-loader/releases/tag/v3.3.0). Keep the bundle together if you intend to build models or textures. Set `tools.annomod` to the executable in your ignored [local configuration](../setup.md#local-configuration). You can also invoke it by absolute path. Check `--version` and the command's `--help`. The online reference covers several games. Always select `1800` for patch testing and use the 1800 path and legacy ModOp syntax. [Upstream CLI reference](https://jakobharder.github.io/anno-mod-loader/annomod/)

The examples use PowerShell 7 from the Documentation folder. Replace the example mod directory with the source mod you want to test.

    $settingsFile = Get-Item -LiteralPath 'local.json'
    $settings = Get-Content -LiteralPath $settingsFile.FullName -Raw | ConvertFrom-Json
    $annomod = [IO.Path]::GetFullPath($settings.tools.annomod, $settingsFile.DirectoryName)
    $vanilla = [IO.Path]::GetFullPath($settings.vanillaPath, $settingsFile.DirectoryName)
    $outputValue = if ($settings.outputPath) { $settings.outputPath } else { 'out' }
    $outputRoot = [IO.Path]::GetFullPath($outputValue, $settingsFile.DirectoryName)
    $mod = 'C:/anno/my-mod'
    $assets = 'data/config/export/main/asset/assets.xml'
    $assetPatch = Join-Path $mod $assets
    & $annomod --version

## Inspect and test ModOps

    & $annomod show 1800 $assets 100437 --rda $vanilla
    & $annomod diff 1800 $assets $assetPatch --rda $vanilla --mod $mod --verbose

`show` reads one asset by GUID. Asset diffs contain the changed assets before and after the patch. Compare the changed leaves and verify that the expected siblings and assets remain intact. For other XML resources the diff can contain entire documents, so a saved output and an XPath assertion are often easier to inspect.

With `--rda`, a target can be a game-relative path. The source can be an extracted game root, game installation, or RDA archive. You can also pass a local target file directly. `--mod` sets the mod root for includes and metadata. Repeat `--prepatch` with prerequisite mod roots in loader order. The comparison then measures your patch against the prepatched baseline. A prerequisite that adds or renames a node can change whether a later XPath matches it.

    & $annomod diff 1800 $assets $assetPatch --rda $vanilla --mod $mod --prepatch 'C:/anno/base-mod' --prepatch 'C:/anno/compat-mod'

Write results to a separate directory under the configured `outputPath`. Use `--output` to name the artifact and `--no-output` with `patch` when you only need diagnostics. `patch` and `diff` can exit successfully after an unmatched XPath or another patch diagnostic. Inspect the diagnostics and assert the resulting structure.

### Infotip patches

Use the binary game resource as the target and the mod's XML as the patch. In the reviewed 1800 CLI, the output is **decoded XML even when its filename ends in `.bin`**. Give the inspection output an `.xml` extension. The file is a disposable result, while the mod keeps its `data/infotips/export.bin.xml` ModOps.

    $testOutput = Join-Path $outputRoot 'annomod'
    New-Item -ItemType Directory -Force -Path $testOutput | Out-Null
    $infotips = 'data/infotips/export.bin'
    $infotipPatch = Join-Path $mod 'data/infotips/export.bin.xml'
    $patchedInfotips = Join-Path $testOutput 'infotips-patched.xml'
    & $annomod patch 1800 $infotips $infotipPatch --rda $vanilla --mod $mod --output $patchedInfotips

For example, the RefGuid smoke test appended ` [RefGuid]` to every `//Text/Text` leaf and verified all 556 suffixes in the output. This shows the XML preview. A later XPath probe found separate text nodes, which the game-side FileDB writer does not concatenate. Use one complete replacement text node for this case. [Infotip serialization and replacement example](../ui-and-resources/infotips-and-text.md#appending-text-and-filedb-serialization)

## Validate a mod

    $report = & $annomod check $mod --game 1800 --rda $vanilla --mods 'C:/anno/dependencies' --nested none --no-guidranges --json | ConvertFrom-Json
    $status = $LASTEXITCODE
    $report.summary
    $report.diagnostics

`check` accepts a mod directory or its metadata file. It checks metadata, GUID declarations, XML and includes. Patch execution needs a game source and the required mods. Repeat `--mods` for dependency search roots. This argument supplies search locations and leaves those mods out of the selected check set. Nested mods are checked by default. Use `--nested none` for the root only or `--nested author` for nested mods matching the author's name.

Errors make the command fail. Add `--warnings-as-errors` when warnings must also fail the check. In a JSON report, inspect `summary.checked`, `summary.patches`, `summary.complete` and the diagnostics alongside the exit status. A missing dependency can skip patch execution even if the command exits with zero. With `--no-guidranges`, version 3.3.0 marks the report incomplete because it uses the bundled registry snapshot, even when patch execution ran. Omit that flag to request the current registry via curl. Continue to verify new GUIDs against the current registry and the workspace rules. [GUID allocation](../foundations/identifiers-and-tools.md#asset-guids-and-independent-namespaces)

## Extract, build and package

For these commands, choose dedicated output directories. `extract` accepts a game installation, archive or extracted data root. A repeated extraction updates the existing output. `--filter` limits extraction and deletion to matching paths. `--force` replaces selected files even if they were edited outside Annomod. Use a fresh output directory for a clean source snapshot.

    & $annomod extract $vanilla -o (Join-Path $outputRoot 'extracted') --filter 'data/infotips/export.bin'

`build --list-inputs` shows which mods would be selected. `build` writes deployment files and can run resource converters. Add `--package` to also create a ZIP. Packaging requires a nonempty README section matching the metadata version, such as `## 1.0.0`. Package names support `{id}`, `{name}` and `{version}`. Inspect the resolved output and package before deployment. Review the current conversion rules if the source uses models, textures or a custom `converter` list. [Upstream build and conversion reference](https://jakobharder.github.io/anno-mod-loader/annomod/#build-and-deploy-mods)

    & $annomod build $mod --list-inputs
    & $annomod build $mod --output (Join-Path $outputRoot 'build') --package '{id}-{version}.zip'

## Verification scope

On 2026-12-09 the Windows x64 bundle reported Annomod **3.3.0**, Anno 1800 loader **10.2** and pugixml **1.10**. The bundle manifest identifies source revision `7f087a162f1ebde602a7a487ce4f734df1b31f6e`. Executable SHA-256 `38135863dcbb61f9f19060af2f76a1a55d042ae5373379b45bd2710e0fe65aae` matched the manifest. The local offline probes used the configured Vanilla extraction and disposable mods. They verified native Gunboat asset lookup, an include and prepatch-dependent diff, checked versus skipped patch execution and warning exit status, and the 556 RefGuid suffixes from the native infotip archive. A filtered extraction from the extracted source tree matched the original archive byte for byte. A minimal fixture also passed build input selection and produced a versioned ZIP in scratch storage. Converter behavior and extraction from installed RDA archives were outside those probes. The infotip archive SHA-256 was `b88fc4f9388f83fe621522b16d20bb7196cbeebcba9fe1a53608be9fe5b0f52e`. Game, save and multiplayer behavior remain outside these checks. [Release provenance](https://github.com/jakobharder/anno-mod-loader/releases/tag/v3.3.0) | [Earlier xmltest evidence](../reference/offline-validation.md)
