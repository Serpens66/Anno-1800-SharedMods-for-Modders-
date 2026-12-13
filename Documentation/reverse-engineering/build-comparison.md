# Ubisoft and supplied Steam-like binary comparison

## Scope and evidence

On 2026-12-13, the configured Ubisoft installation's complete recursive Bin tree was compared with the user-supplied temporary tree. The supplied outer Bin directory contains another Bin directory; comparison roots were aligned at the inner Bin. A separately supplied Anno1800.exe was also checked. All files were read statically; none was launched, installed, patched or deleted. The [portable receipt](baseline/build-comparison-20261213.json) retains every relative filename, size and SHA-256, PE layouts, import differences, named-export address pairs and bounded fixed-RVA probe counts. Full local reports and scripts are under ignored outputPath/build-comparison-20261213 and outputPath.

The audit boundary is binary identity, file equality, PE structure and compatibility of existing fixed-address byte evidence. It does not reconstruct every changed function, certify callable ABI, compare game assets outside Bin, or test loading, gameplay, saves or multiplayer. No XML/schema feature change is proposed by this comparison.

## Identity and provenance

| Input | Bytes | SHA-256 |
| --- | --- | --- |
| Installed Ubisoft Anno1800.exe | 430828056 | b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535 |
| Supplied Anno1800.exe, both copies | 430808600 | c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7 |

The installed hash matches the maintained native baseline. Both images are AMD64 with preferred image base 0x140000000. PE timestamps are 2024-11-11T14:12:49+00:00 and 2024-11-11T14:50:10+00:00 respectively; timestamps are header metadata, not authenticated build provenance. Raw VS_FIXEDFILEINFO versions are 21.35902.2.34203 and 21.35902.2.34201; these raw values must not be confused with the previously recorded public build label 18.4.1412158.165275.

The supplied tree is modified: its active upc_r2_loader64.dll is 8138240 bytes and identifies itself as UplayR2Unlocker 3.0.1. The accompanying upc_r2_loader64_o.dll is byte-identical to the installed Ubisoft loader (416920 bytes; SHA-256 658a140d0eb8023a24b173544b2a88e8441020e94f4362bbd74fa416a301bb72). UplayR2Unlocker.jsonc is also present. The EXE directly imports twelve Steam API functions, which supports a Steam-integrated build, but neither an untouched official Steam distribution nor the EXE's authenticity was independently established. Do not attribute every observed difference to storefront alone. No unlocker configuration or behavior was changed or tested.

## Complete file comparison

There are 30 installed and 31 supplied files, with 33 distinct case-insensitive relative names. Of 28 shared names, 26 are byte-identical and two differ. Case-only filename spelling differences are preserved in the receipt but do not count as separate Windows files.

| Difference | Result |
| --- | --- |
| Win64/Anno1800.exe | Different native image; see below. |
| Win64/upc_r2_loader64.dll | Original Ubisoft loader versus self-identified unlocker. |
| Supplied-only | steam_api64.dll, upc_r2_loader64_o.dll, UplayR2Unlocker.jsonc. |
| Ubisoft-only | Anno1800_plus.exe and vcomp140.dll. Absence does not prove a launch failure or that Steam requires them. |

The 26 shared identical files include python35.dll, libcef.dll, chrome_elf.dll, Bink, AMD AGS, NVIDIA Aftermath, shader compilers, the common Visual C++ runtime DLLs, CEF data/resources and both SwiftShader DLLs. Exact equality applies only to these supplied on-disk files. Their runtime configuration and all data/scripts outside Bin were not compared. The additional Ubisoft Anno1800_plus.exe has its own identity in the receipt; its semantics and native compatibility were not audited.

## Native differences and existing research

The size difference is only 19456 bytes, but 413640322 byte positions differ in a full same-file-offset comparison, counting the unmatched tail as different. All 6574 compared 64 KiB blocks differ. This is a raw layout comparison, not a percentage of changed gameplay logic: shifted data, addresses and differently represented code can amplify it.

Both images have 18 sections, with different names/layouts and mostly different hashes. Section labels are not reliable type descriptions here: the installed .xtls is executable and the large installed .rsrc is also executable; use characteristics and directory RVAs. Entry RVAs differ (0x19a3c020 versus 0x19a40020). Export, import, exception/unwind, TLS, resource and relocation directories move. This is not a certificate-only or checksum-only change. The receipt preserves every section extent and hash.

Ordinary imports contain 745 versus 762 DLL/symbol pairs. The supplied image adds twelve Steam imports plus GetUserDefaultUILanguage, LCIDToLocaleName and four Nt thread functions. UPC_StorePartnerGet_Extended is present only in the installed image's ordinary imports. Import presence/absence does not prove a runtime call, dependency search result, store policy or gameplay effect; dynamically resolved imports are outside these counts.

Both EXEs expose the same 374 named exports. Only twelve retain their RVA; 362 move. The receipt records all name/address pairs as structural correspondences, not verified equivalent implementations. For the 323 maintained function dossiers, only nine 32-byte entry probes match at the old RVA. For 1572 byte checks from the catalogue's 15 separately pinned evidence receipts, all match the installed executable and only 25 match the supplied image at the same RVA. These probes are not whole-function equivalence or semantic migration. The initial validation receipt's additional 35 checks are outside that 1572-check count. Matching short bytes can be coincidental or shared boilerplate.

Consequently, the supplied hash cannot be added to the existing native baseline's supported-build identities with its old RVAs. A future native compatibility change needs a separate per-build target mapping and a feature audit of every affected function, caller, data/vtable reference and runtime prerequisite. The existing baseline and its receipts remain unchanged. No native patch or host support table was updated here.

Identical python35.dll establishes the same interpreter binary, while the game's Python exports/bindings can still have moved or changed inside the EXE. XML/Lua mod compatibility, integrated loader policy, entitlement interactions, hook bootstrap behavior and multiplayer remain unverified for this supplied build. This static result establishes no general incompatibility of ordinary XML mods.

## Retention and unfinished work

The separately supplied EXE is an exact duplicate of the EXE in the temporary tree. A complete semantic comparison requested by the user remains unfinished: the modified distribution raises a choice between continuing bounded native-target audits on this supplied build and obtaining a clean official Steam reference first. The choice was presented to the user; no answer is presumed.

Do not treat the compact receipt as a replacement for the source EXE. Hashes, section metadata and byte probes cannot reconstruct a different native image. Keep at least one supplied EXE until the deeper comparison is complete or explicitly abandoned. Distinct Steam/unlocker files also remain unaudited beyond inventory and selected PE metadata. The user has not authorized their deletion before that condition. No automatic backup, deletion, commit or publication was performed.
