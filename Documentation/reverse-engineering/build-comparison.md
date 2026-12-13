# Ubisoft and supplied Steam-like binary comparison

**Current inputs:** use the [retained workspace EXE/DLL links](local-references.md); the temporary Downloads source was deleted after copying. **Current result:** read the [replacement-file follow-up and shared patch design](#replacement-file-follow-up-and-a-shared-patch-design-2026-12-13). The original comparison below is retained as historical evidence; the active loader has since been restored and both EXE signatures checked.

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

## Replacement-file follow-up and a shared patch design (2026-12-13)

This section supersedes the earlier *pending user choice* for the supplied image: the user supplied replacement files and requested a cross-build patching analysis. The earlier inventory/receipt remains immutable. [The follow-up receipt](baseline/build-comparison-followup-20261213.json) records the current files, signatures, discovery scope and bounded hook evidence. All work was static; no game file or NativeModBase source was changed, and no DLL was loaded into either game.

### What changed in the replacement supply

Only the active upc_r2_loader64.dll changed relative to the earlier supplied tree. It now exactly matches the installed Ubisoft loader: 416920 bytes, SHA-256 658a140d0eb8023a24b173544b2a88e8441020e94f4362bbd74fa416a301bb72. The Steam-integrated EXE retains SHA-256 c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7; its earlier static differences therefore remain applicable. There are now 27 shared identical files, one differing shared name (the EXE), two Ubisoft-only and three supplied-only files. The unused-looking _o DLL and UplayR2Unlocker.jsonc remain in the supplied directory; presence alone does not establish that they are loaded or consumed.

Windows Get-AuthenticodeSignature reports **Valid** for both game EXEs, signed by UBISOFT ENTERTAINMENT INC., and for the supplied active loader, signed by Ubisoft Entertainment Sweden AB. This supports intact vendor-signed bytes rather than a patched EXE. It does not authenticate the complete folder, downloading history or game data outside Bin. steam_api64.dll has Valve signer metadata, but Windows returns UnknownError because a chain to a trusted root could not be built; this result establishes neither validity nor tampering. Its SHA-256 is 01663b41a79de1143bdde75dc77e36b4caf9c36480775100ea9ab2d7824f2bbd.

### Broad discovery: useful candidates and a demonstrated false positive

The current catalogue contains 363 function entries, rather than the historical 323. A read-only scanner derived up to 192 decoded bytes from each owning entry unwind range, masking RIP displacements, external direct-transfer addresses and preferred-image absolute pointers. Registers, ordinary constants, object offsets and intra-range branch displacements remained exact. It searched every executable PE section and required a Steam unwind entry at the candidate. The scanner did not infer missing leaf boundaries.

- 257 entries yielded exactly one prefix candidate; 65 were ambiguous or unmatched and 41 lacked an entry unwind range.
- 254 candidates also had a completely decoded, equal-length individual unwind range with equal normalized bytes/masks. These ranges total 201400 bytes before rejection of the false positive. This is not a count of semantically migrated complete C++ functions: unwind records may split a function, and masked references still require validation.
- Cross-reference diagnostics checked 286 edges against other candidate/export correspondences without a conflict. Of 660 printable RIP-reference pairs, 652 matched and eight differed, all in one false candidate.
- Specifically, the unique normalized candidate for bind_game_speed_feature_fields referenced InfluencePopupTitle and seven other influence/UI names instead of NormalSpeedIcon and the speed field names. It is rejected. Thus even a unique, full-range normalized match can identify the wrong function. The other 253 structurally matching candidates remain discovery leads, not approved patch targets.

Code movement is not one uniform offset. Examples among structurally matching candidates include mod-startup update 0x3C10C0 -> 0x3C43B0 (+0x32F0), notification caller 0x8B5B80 -> 0x8B94D0 (+0x3950), and ConditionEvaluateTextSource evaluator 0x1AF61D0 -> 0x1AF9B90 (+0x39C0). These examples do not migrate the surrounding systems' semantics or dependencies. The parser entry 0x54E20 is unchanged, but its first 38-byte unwind fragment is not the whole parser. The exception directories contain 279487 versus 279568 records; these are code extents, not a count of understood functions.

### Existing NativeModBase observation boundaries

The [startup](modloader-startup.md), [attack-notification](attack-notification-audit.md), [logging](native-call-logging.md) and [native safety](native-safety.md) audits were read with NativeModBase's host.cpp, hooks.asm and api.h. The bounded follow-up decodes the complete loader span (8072 bytes, 1755 instructions), the attack selector/caller across seven contiguous unwind fragments (730 bytes, 192 instructions), and the dispatcher (564 bytes, 150 instructions) in both images. Normalized instructions and local branch targets agree throughout those spans; source hashes and reference pairs are preserved locally. External callees, manager lifetime/state, all downstream behavior and Steam runtime hook execution remain outside closure.

| Observation target | Ubisoft RVA | Supplied Steam RVA | Static result |
| --- | --- | --- | --- |
| Integrated loader entry | 0xA5160 | 0xA5160 | Same entry/prologue; full selected span differs only in masked references. |
| Attack selector/caller | 0x8B5B80 | 0x8B94D0 | Local decisions, GUID constants, payload layout and post-call bit marking agree. |
| Notification dispatcher | 0x950350 | 0x953CA0 | Caller resolves this target; full selected span has equal normalized instructions. |
| Audited attack CALL | 0x8B5E29 | 0x8B9779 | Both bytes E8 22 A5 09 00; the caller and target moved together. |
| Required caller return address | 0x8B5E2E | 0x8B977E | Must move with the profile or the attack event filter misses the Steam call. |

At the attack call, R9 points to a stack record beginning with a DWORD GUID. The GUID choices 500694/501653, LEA into R9, DWORD GUID write, remaining selected payload construction and subsequent bit mark are byte-identical at corresponding sites. NativeModBase reads only the first DWORD after validating the exact return address. Other dispatcher callers do not acquire this payload contract. The dispatcher has multiple masked-prefix hits; joining the uniquely matched attack caller's decoded direct CALL is necessary to disambiguate it.

The existing loaded-byte expectations remain valid at the respective targets: loader 48 8B C4 4C 89 40 18, dispatcher 48 89 5C 24 08 48 89 54 24 10, and the CALL bytes above. For an ordinary five-byte entry jump, the loader needs seven whole original instruction bytes and the dispatcher five; those displaced instructions have no RIP-relative operand or control transfer. This is an instruction-copy precondition, not a live MinHook relocation/allocation/unwind/thread-safety test. Both EXEs import the same three version.dll functions (GetFileVersionInfoSizeA, VerQueryValueA, GetFileVersionInfoA), so the existing bootstrap dependency has a common static basis; Steam initialization and actual proxy selection remain untested.

### Recommended form of the same patch

For the scoped observation boundaries, the evidence supports developing **one native host/patch DLL with two exact executable profiles**, sharing the detour/observer logic while selecting RVAs and caller guards by full EXE hash. This is an architecture recommendation based on the completed bounded comparison, not approval to activate a Steam profile before its remaining native-safety gates. Keep both hashes exact; an unknown image remains unsupported.

1. Select the profile from the actual executable identity, then derive addresses from its loaded module base. Keep profile-specific globals, vtables and any patch-dependent field contracts alongside the targets when a later feature needs them. Never apply one universal RVA delta.
2. Verify loaded prologues, the complete displaced instructions, the attack CALL target and its expected return address before any hook is activated. Validate all required targets before installation; retain the existing failure/recovery requirements.
3. Use signatures for offline discovery and independent target checks, qualified by caller/data references. Do not silently accept an unknown hash because a pattern is unique. The false positive above demonstrates the risk on these very inputs.
4. Share behavior code only for a feature whose two-build parameter/state/consumer contracts were audited. A mutation/bugfix needs additional downstream and lifecycle evidence beyond these observation boundaries. Reuse the game's own code through the hook trampoline rather than copying the Ubisoft function body wholesale; raw relative references in that body are build-specific.
5. Test the same artifact on both real storefront installations: initialization timing, observer delivery, unchanged original behavior, invalid-build/loaded-byte rejection and applicable failure paths. Add gameplay/save/MP checks for any feature that changes those behaviors.

The current host still contains only the Ubisoft hash and RVAs and intentionally rejects Steam. Merely adding the Steam hash is incorrect: its dispatcher and return-address filter must change too. No host code, API, supported-build table or patch package was updated by this analysis. The conclusion is that a common distributed DLL is feasible to develop for these observation boundaries; an identical fixed-address binary edit for arbitrary game code is not established.

### Retention after this analysis

The comparison now preserves compact file identities, all 363 candidate outcomes, rejection evidence, and the selected hook spans' hashes/normalized checks, exact patch-boundary bytes and profile proposal. This supports future implementation review without keeping every duplicate DLL. It does not preserve the complete Steam executable or every unreviewed callee. For broader future reverse engineering, retain one copy of the signed Steam EXE and its distinct steam_api64.dll (or a reliably obtainable exact-hash source). Deleting every Steam EXE would prevent fresh audits outside the saved evidence. The 27 identical shared files can be recovered from the compared Ubisoft bytes while that exact installation is retained; the original Ubisoft loader is already among them. No source was deleted or copied into tracked documentation.

## Local reference retention completed (2026-12-13)

At the user's request, the signed supplied Steam Anno1800.exe and its steam_api64.dll were copied into configured outputPath under `native-reference/steam-c323fd6be31bef2cfd30a80cc6585818ba01e99799dc48e47862ab5a150da1e7/`. Both source identities and both destination SHA-256 values were checked against the follow-up receipt. A local manifest records sizes, hashes and copy provenance. Git check-ignore confirms the existing `Documentation/.gitignore` rule `out/` excludes both files; no files were already tracked at the destination. These retained binaries are local-only and are not part of a Git checkout downloaded by another user. The temporary source directory was left unchanged. This copy adds no runtime or patch-support evidence.

## Temporary source removed; workspace references are authoritative

The user subsequently deleted the temporary Downloads tree. Both retained files were rehashed successfully in this documentation update; new native audits use the [current local reference registry](local-references.md). Earlier statements about the supplied directory, its contents and copy-time source state describe historical observations. Original receipts and the local copy manifest retain those provenance fields unchanged. No current process requires the deleted full tree.
