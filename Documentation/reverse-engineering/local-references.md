# Local native reference binaries

This page belongs to native reverse engineering and EXE/DLL patching. These files are not inputs or prerequisites for ordinary XML/Lua/resource modding.

## Current retained Steam inputs

The user deleted the temporary Downloads source directory after the verified workspace copy. Use the retained files below for new Steam audits; do not ask for or depend on the deleted temporary directory. Links are relative to this Documentation checkout and work locally. The `out/` Git ignore rule deliberately excludes the binaries and their local manifest, so Git/GitHub readers must supply their own matching files. The documentation validator reports explicitly marked unavailable local binary links separately in such a checkout; it does not treat them as delivered inputs or weaken ordinary link checks.

| Local file | Bytes | SHA-256 |
| --- | --- | --- |
| [Local-only: Anno1800.exe](../out/native-reference/steam-c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7/Anno1800.exe) | 430808600 | c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7 |
| [Local-only: steam_api64.dll](../out/native-reference/steam-c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7/steam_api64.dll) | 204880 | 01663b41a79de1143bdde75dc77e36b4caf9c36480775100ea9ab2d7824f2bbd |

The local manifest is `Documentation/out/native-reference/steam-c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7/manifest.json` relative to the SharedMods checkout. Its original source field is historical copy provenance; it is not the current lookup path. The [comparison](build-comparison.md#replacement-file-follow-up-and-a-shared-patch-design-2026-12-13) and [portable receipt](baseline/build-comparison-followup-20261213.json) preserve the inspected scope and limitations. Copies were rehashed after the user reported deleting the temporary source; both still match these identities.

## Local configuration and tools

In ignored `local.json`, `nativeReferences.steamExe`, `nativeReferences.steamApi64` and `nativeReferences.manifest` name the current retained files. Resolve them with the existing `workspace_paths.configured_path` helper. Configured relative paths are relative to local.json, not this page or the shell's working directory. File-specific historical aliases can resolve old references to these two files; they do not recreate the deleted full Bin tree. Do not rerun historical full-directory comparison scripts against the two-file archive.

Read-only identity check from Documentation with the configured Python interpreter:

    python -B -c "import hashlib; from tools.workspace_paths import configured_path; p=configured_path('nativeReferences.steamExe'); print(p); f=p.open('rb'); print(hashlib.file_digest(f,'sha256').hexdigest()); f.close()"

Pass the resolved executable explicitly to an analysis tool only if that tool supports the selected build. The current native semantic catalogue and its calibrated Lua/decompiler helpers remain pinned to the Ubisoft EXE hash; pointing them at the Steam copy does not migrate contracts, enable a supported host profile or certify a patch.

## Ubisoft inputs and retention

The current Ubisoft source remains `gamePath/Bin/Win64/Anno1800.exe` from local configuration; check its full hash before reusing the baseline. The 27 shared byte-identical ancillary files remain available from the compared Ubisoft installation while those exact bytes are retained. The deleted Steam tree, redundant loader copy and residual unlocker configuration are historical inventory evidence, not required active dependencies. Retained native references are intentional local archives: do not include `out/native-reference/` in routine output cleanup. Native binaries remain outside Git; portable documentation and compact evidence remain versionable.
