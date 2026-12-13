# Coverage and continuation ledger

Current entry point: [README](../README.md); [setup](../setup.md) uses each user's own paths and extracted game data. Historical research counts, paths and checks below retain their original scope and dates. See [consolidation](consolidation.md).

## Current state

This is a working knowledge base, **not yet the fully completed documentation requested by Serp**. Counts describe inventory/extraction, not complete semantic understanding.

- Inventory pass regenerated with additional authoring sources, BUILD files and disabled `.json_` tests: 11,136 sources; 583 metadata files; 3,104 URL occurrences. These are inventory counts, not review counts. The explicit review ledger currently contains 994 source-specific records (including narrowly scoped trigger-topic records); partial-review statuses are retained.
- Vanilla extraction: 96,102 top-level GUID-bearing asset records; 27 selected assets, 23 template contracts and 71 property contracts. Selected defaults, datasets, localization and infotip examples are also recorded.
- Loader `stable/anno1800`: all seven `doc/*.md`, XML operations/loading order, automatic/binary serializers, historical external-file-loader/mod-manager/cache, Python startup wrapper and all XML fixtures/runner/generator/BUILD files have been read. Six concrete feature-history diffs were read. See loader-history-and-tests.md for boundaries; remaining relevant history/linked-resource checks are still tracked.
- Current website source: all17 Markdown chapters read, including Basic Types in a complete reread. Source commit recorded; game labels and defective examples reconciled. Recursive linked-resource review and chapter-specific coverage cross-check remain. Anno117-only features are excluded.
- Guide: inheritance, compatibility, GU16/GU17 updates, AI, variations, initial mod structure/tooling, Lua execution/read-after-write/problems and infotips have been reviewed. Large command catalogues, tutorials, graphics guides and external linked sources are not complete.
- Personal notes: all2862 XML-notebook and867 Lua-notebook lines read completely. Outcome register now records tests, corrections and speculation; remaining gameplay contracts/topic transfer remain separate from reading completion.
- Workspace mods: inventory entries byte-scanned; LuaLight, Medium, Ultra startup/save, complete ObjectFinder, CoopCount and peer implementations reviewed. Light XML partly reviewed; helper lifecycle XML/dependencies and differing bundles still need full integration review. This is **not** a completed semantic review of all mods.
- Q001 answered on 2026-10-03: Serp has not tested scalar conditions and prefers implementation evidence. The inspected 1800 evaluator requires node sets; the discrepancy register records the source-based conclusion and its runtime/version limits.
- Eight synthetic offline assertions passed in installed GU17.1 xmltest outside the Windows sandbox, including scalar rejection, container replacement, merge/add lists and @GUID context. No game/MP tests. See offline-validation.md.
- Q002 answered2026-10-03: latest socket result is **probably no desync**, still uncertain; exact conditions unspecified.
- Q003 answered2026-10-03: Serp has not tested authoring-tool ModDependencies URLs and requests the code finding. Document ordinary dependency IDs plus Development.Bundle URLs; do not promise the conflicting shortcut.
- Q004 updated2026-10-03: Serp explicitly selects MoneyValue as income per 100 inhabitants per minute, matching the guide. Serp attributes the contrary "residences" wording to German non-native English comment authors; this context is user-provided. Amount retains Serp's assessment that the guide is correct and the unresolved runtime calculation boundary. The decision is not recorded as a game test or engine-code proof.
- All FileDBReader wiki pages, original/successor Blender READMEs, graphics-guide text/code, AddCustomMusic files, iModYourAnno wiki pages, first two tutorial text/code examples and all 12 vscode-anno documentation pages read. Source-specific outcomes and implementation corrections have been added; images, linked resources, remaining tutorials and relevant native contracts remain separate unfinished tasks.
- Two recipes were additionally checked against exact vanilla asset copies in the installed 1800 XML evaluator: radius replacement preserves the remaining asset and new trigger insertion preserves its anchor. These are offline patch assertions, not game/save/MP tests.
- Missing README destinations have been supplied: foundations, Lua lifecycle/API, multiplayer, infotips/text, CFG/FC and basic recipes. Shared helper implementation chapters and personal-test register are also present.
- AGENTS.md received only the authorized short entry-point hint, appended without re-encoding existing bytes.

## Reverse engineering addition (2026-12-12)

- The [native investigation and patch workflow](../reverse-engineering/README.md) covers feature audit, target identification, ABI, build checks and rollback verification. The [local tool inventory](../reverse-engineering/tools.md) records tool presence and available version metadata.
- [Public project findings](../reverse-engineering/public-projects.md) cover historical native patches and hooks, Python interface probing and binary-format research. Five public GitLab projects were screened, with an XML mod retained as a data-level reference. Current-build native behavior, patch execution and rendering capture remain unverified.

- [Shared native hooks](../reverse-engineering/README.md#shared-native-hooks) compare the local Stronghold
  Script Extender source and record a PE-backed bootstrap candidate and multi-subscriber test design.
  Anno 18.4 loaded the host through Ultimate ASI Loader. Two observers recorded the same mod-loader pass in game.
  A live attack-notification event and multiplayer behavior remain unverified.
- The [attack-notification audit](../reverse-engineering/attack-notification-audit.md) traces the current local PC executable from the positive-hit caller through native GUID selection and the duration-based blocking path. The [logging example](../reverse-engineering/native-call-logging.md) was validated structurally against the executable and tested in CDB with a local control call. Serp subsequently confirmed the repeated warnings outside diplomatic war and reported that the tested XML changes had no effect. Game attachment, the actual queue-insertion count and the native cause remain open.

- The [ConditionEvaluateTextSource audit](../reverse-engineering/condition-evaluate-textsource.md) follows the three schema fields into the runtime evaluator and identifies Boolean and unhandled-result paths that bypass numeric comparison. The historical expressions have not been traced in the game.
- The [parent-condition object filter audit](../reverse-engineering/object-use-parent-condition-objects.md) identifies nine native object providers, matches the six Vanilla filter flag instances and distinguishes the quest fallback. The proposed XML combination and hook remain untested in the game.
- The [Lua binding catalogue](../reverse-engineering/lua-binding-catalogue.md) records 3,210 direct C-function sites, 376 named C-closure registrations, 367 field assignments followed by a C closure, and 7,901 other field assignments for the audited executable. Serp's live dump captured 3,581 C-function paths. Lua wrapper checks and native signature metadata are marked separately in the generated comparison. Coverage for dynamic getters, all Lua states, and full argument contracts remains open.
- The [native Lua multiplayer audit](../reverse-engineering/lua-multiplayer-audit.md#multiplayer-status-for-the-live-dump) maps all 3,590 callable dump paths to the TSV and records 238 scoped message paths, 177 without `Net`. The follow-up traces forwarded item-container, game speed, upgrade, diplomacy and session messages. Client entry-point behavior and multiplayer outcomes use existing tests. Unresolved Lua paths remain marked and transport coverage is partial.

- The [integrated modloader startup audit](../reverse-engineering/modloader-startup.md) traces the startup gates, async mod.io dependency, common load pass and independent UI marker in the PC build. The state actually reached during the recorded failed start remains unobserved.

- [Season and EcoSystem in Sandbox](../reverse-engineering/season-and-ecosystem-sandbox.md) traces the native scenario predicates and initialization paths against the scenario assets and Lua bindings. ToolOne scenario-context switches and manually queued seasons now have live single-player Sandbox evidence. The follow-up traces native Season promotion, its pool and effect consumers, and the original scenarios' broad asset overrides. The multiplayer follow-up identifies a native ToolOne hot-load rejection for an active multiplayer world under the ordinary helper state and traces Season's scenario-dependent selection and participant mask. Automatic Sandbox progression, measured gameplay modifiers, EcoSystem regeneration, save reload and live multiplayer behavior remain open.

## Native game-code baseline (2026-12-13)

- [Baseline entry and queries](../reverse-engineering/baseline/README.md) join the existing feature audits to a portable semantic catalogue and a reproducible local PE/Capstone index. [Game-system dossiers](../reverse-engineering/baseline/game-systems.md) explain function/parameter/field/state relationships. The [Stronghold comparison](../reverse-engineering/baseline/stronghold-methodology.md) transfers reviewed methodology without transferring Stronghold game semantics.
- The current native hash matches the earlier Anno 18.4 audits. The local generated index contains 279,487 exception/unwind code ranges, 20,092,095 decoded instructions, 1,630,702 call/external-jump/indirect-transfer records, 921,222 RIP references and 745 imports. These are structural records, not counts of understood functions. 1,631 ranges have an undecoded tail (2,909,925 bytes); indirect targets, leaf routines and protected/dynamic code coverage remain incomplete.
- The maintained catalogue contains 42 bounded function dossiers, 20 field records and ten typed semantic relationships. The local index also imports 3,953 hash-matched Lua registration leads as candidates, separate from the curated semantic claims. Empty parameter lists do not establish zero arguments.
- Rizin 0.8.1 with the matching Ghidra/Sleigh plugin produced targeted disassembly and pseudocode for five functions. Instruction/caller checks establish the Boolean parser's output/validity record and independently expose the Season setter's DL input omitted from the inferred decompiler prototype. No new runtime behavior is claimed.
- [The validation receipt](../reverse-engineering/baseline/validation.json) records generation/input/export fingerprints, 35 instruction anchors, 306 semantic/source/byte integrity checks, six real-index query assertions and 46 passing automated tests. Raw-index verification includes the installed executable hash and full serialized-record/SQLite consistency. Capstone module and distribution report different version strings; both are preserved. No new game/save/multiplayer test or full interprocedural semantic reconstruction.
- [Stronghold provenance](../reverse-engineering/baseline/stronghold-transfer.json) identifies 43 reviewed source records and a 63-file Script Extender reverse-engineering inventory. Large game-specific headers/projects and the full historical feature archive remain explicitly outside completed review. Deep P-code/memory slicing, automated vtable closure, version diffs and transactional semantic-project annotation are continuation work, not implemented capabilities of the initial Anno index.
- README, documentation instructions, native audit guidance, maintenance and tool/setup navigation now link the baseline. Raw generated data remains under ignored outputPath; portable dossiers, tools and compact receipts are maintained here. No commit, publication, game installation or native patch was performed.

## Native systems continuation (2026-12-13)

- Four original static audits add [unlock scope/state](../reverse-engineering/unlock-state.md), [pause/speed/clock settings](../reverse-engineering/simulation-clock.md), [area/meta storage](../reverse-engineering/economy-storage.md) and [message framing/context/consumption](../reverse-engineering/meta-message-pipeline.md). They follow complete bounded parameter/state chains with explicit alternative/error branches and outside-scope frontiers. No whole-system or runtime certification is implied.
- The catalogue grows from 42 to 113 function dossiers,20 to 64 fields and10 to 91 typed relationships. New receipts contain 283 native byte assertions, including data/vtable observations; the initial 35 assertions remain unchanged. The source join includes current owning XML/schema/default/dataset definitions where the native claim depends on them.
- The new code-level conclusions include GUID-keyed lock state and its absent-node predicate; request/current/remembered speed with explicit multiplayer policy; AddAmount's two overloads/four message variants and storage clamps; and local message staging distinct from transport or gameplay success.
- The raw query tool retains exact incoming edges for leaf entries without unwind ranges and explicitly withholds outgoing-body completeness. The portable verifier supports independently pinned audit receipts and manually reviewed code-span hashes. Initial native generation and validation receipts remain historical; a new generation incorporates the extended catalogue.
- Open: entitlement/default seeding and lock persistence; complete clock/tick integration and requester lifecycle; storage/capacity/negative-gate initialization and special-counter consumers; transport/context-map/observer lifecycle. No game/save/multiplayer execution or native patch in this continuation.

## In-game automation groundwork (2026-12-12)

- [The automation workflow](../workflow.md#local-in-game-automation-groundwork) records Ubisoft Connect and game log milestones plus an inactive-desktop control test. A subsequent live launch with Ubisoft Connect already running reached game startup on the input desktop. A direct `Anno1800.exe` launch with an already-running Connect session reached the main menu on the inactive desktop. A named single-player fixture was loaded on that desktop using window-targeted messages and screenshot checks. The game rewrote the profile's session backup. An unattended runner and simulation assertions remain unverified.

## Script manager interpreter selection (2026-12-12)

- [The SetEnablePython audit](../lua/api-and-timing.md#setenablepython-in-the-script-manager) follows the installed PC build's Lua binding, native flag and Python/Lua text-input dispatch. Live switching and other script entry points remain unverified.

## Trigger-topic addition (2026-10-03)

- Added design/lifecycle, condition selection, native field/dataset lookup and complete recipe chapters; see [trigger audit](trigger-audit.md).
- Native lookup covers 91 direct-Condition templates, related objectives/selectors, 141 Condition-prefixed property definitions plus supporting contracts. Exact revision counts and hashes are in [extraction summary](triggers/extraction-summary.json) and [native contracts](triggers/vanilla.json).
- Current inventory search reached 3,885 source rows / 879 distinct byte groups with trigger-related text, including both notebooks. The [prose evidence register](triggers/prose-evidence.md) maps 1,354 distinct trigger-relevant quotations to topic guidance; duplicates and non-identical bundles remain distinguishable. These are discovery/topic-evidence counts, not complete integration-review counts.
- Eight complete documentation XML recipes were checked against native structures and the installed XML evaluator; see [results](validation/triggers/results.json). No game/MP execution, independent new-chat agent test or dependency-loading test was performed.
- Q005 updated from Serp follow-up2026-10-03: XML registration is a no-op while active and possible again after full completion; Lua may register concurrent copies; fresh registration snapshots current code. Optional branches exempting non-optional descendants is very likely, not absolutely certain. Direct self-registration remains possible but unconfirmed. Parent gating is confirmed; timer restart remains probable and owning-main optionality an author assessment.
- Existing whole-source review statuses were retained; new source records expressly describe trigger-topic evidence only. Remaining helper/action/quest/system integration work below is not silently marked complete.

- Q007 records Serp condition follow-up2026-10-03: MutualArea simultaneous subconditions very likely, quest-linking minimum flags still unclear, all Threshold comments reaffirmed with original probability qualifiers. T004–T006 answered: quest-start distinction remains a reasoned hypothesis, ForceBuild usability requires identical-tick execution on every client, and CorporationDifficulty probably fails in MP without further tests; see [condition clarification receipt](triggers/condition-clarifications.json).

- Q008 answered2026-10-03: Serp has no newer attractiveness or third-party inventory findings; HowTo remains the latest state with original qualifications. All eight submitted condition questions are answered; remaining uncertainty is not a pending clarification or runtime certification.

## Six real trigger cases (2026-10-03)

[Six mod walkthroughs](trigger-mod-walkthroughs.md) follow 1500003013, 1500003820, 1500003835, 1500001103, 1500004302 and 1500004332 through their relevant definitions, bundled versions, native contracts and caller/consumer patches. All six source payloads and the selected real ModOps passed [offline checks](validation/mod-trigger-cases/results.json). Integration evidence records 178 source hashes and resolved includes; it does not mark every whole mod reviewed. M001–M003 received Serp clarification: parent gating confirmed, timer restart probable but unconfirmed, owning-main optionality assessed as ineffective without a parent. Follow-up clarifies registration entry points and saved code refresh; optional-depth is very likely resolved, with direct self-registration and source-specific runtime qualifications retained. No runtime sign-off, source changes or new game/MP tests.

## Reward-pool topic addition (2026-10-05)

- [Standalone Reward Pool Guide](../Guide_RewardPools.md) covers pool creation, linking, group references, weights, amounts, target-property restrictions and related pool types.
- [Native audit](reward-pools-audit.json) records source hashes, defaults and the quest 151562 -> pool 151049 -> pool 151062 -> Product chain. XML examples passed parsing/reference/target checks; no loader executable or game/save/multiplayer test was performed.
- Nested sampling, duplicate handling, nonpositive weights, cycles, unlock precedence and missing-region fallback remain unverified. The flat probability example is a qualified relative-weight model; RegionRewardPool has schema evidence but no instance in the inspected main asset set.
- KIT016 tracks deliberate adaptation into the starter kit; this addition does not broaden unrelated source-review statuses.

## Infotip lookup and patching addition (2026-11-10)

- [Infotips and text](../ui-and-resources/infotips-and-text.md) now traces the supplied decoded export against the configured Vanilla export, main asset names, consumer paths, selected schema/defaults and localized text. It distinguishes layout GUIDs, text GUIDs, shared layout templates and context IDs, with worked starting points by UI area.
- The workspace pass compared 49 distinct XML contents across 184 source and bundled files, including includes and WIP variants. The chapter records what representative patches do and how to inspect their selectors and dependencies. The [lookup tool](../tools/find_infotips.py) repeats the structural GUID/text join on a user's own extraction.
- Main XML joins and standalone XPath counts were inspected; hardcoded or scenario bindings, ordered loader evaluation of the full corpus and new game rendering tests remain outside this pass.

- Factory goods follow-up traced the abstract input branch and the factory-level output binding, including the Cyanide Leacher's zero override for FakeProductWaste. See [factory input and output goods](../ui-and-resources/infotips-and-text.md#factory-input-and-output-goods). Runtime behavior for other abstract outputs remains unverified.

## Next steps, in order

The [savegame reading addition](#savegame-reading-addition-2026-10-25) below extends offline coverage only; the outstanding whole-mod and runtime reviews remain open.

The [standalone English Trigger Guide](../Trigger_Guide.md) provides a progressive 18-chapter learning path, nine complete ModOps examples, six reviewed source cases and all 91 captured Condition templates. It now embeds 115 property references with full schema/defaults, 105 native template definitions and all 52 referenced datasets. It has no private documentation references or other-file links; only internal anchors and the two user-approved optional public repository links remain. [Its native audit](validation/trigger-guide/native-audit.json) verifies the opening 130221 counter, every unlock/unhide target and base chain, and relevant templates/properties/defaults/datasets against current source hashes. [Guide validation](validation/trigger-guide/results.json) checks exact in-file reference completeness, actual offline evaluator results, source-preserving case presentations, collapsible XML, links/anchors and four authored design walkthroughs. No game, MP, dependency-loader or independent new-agent test; existing uncertainty remains qualified.

1. Q001 is resolved for documentation purposes from implementation evidence; retain the distinction between this conclusion and an in-game test. Continue recording any new discrepancies separately.
2. Retain review-ledger statuses when regenerating inventory; complete workspace revision and external-source provenance.
3. Loader external/cache/test inspection is recorded. Reconcile remaining loader history and linked implementation coverage. In addition to eight synthetic assertions, 54 unchanged well-formed upstream cases passed offline; seven cases were excluded with concrete reasons.
4. Complete personal-note gameplay transfer and helper XML integration. Algorithm/interface chapters exist for ObjectFinder/CoopCount and Medium/Ultra; verify every resource consumer and distinct bundled version.
5. Read every Anno 1800 guide/tutorial and recursive technical link. Record inaccessible material and source-specific review outcomes.
6. Review unique workspace sources per mod, compare non-identical bundled shared copies, classify WIP/retired examples and document all relevant patterns.
7. Complete feature-specific vanilla audits and gameplay/resource chapters. Expand recipes only after their reference chains are reviewed.
8. Validate links, snippets, CRLF/encoding, examples and representative new-chat workflows. Reconcile the coverage register with every inventory row.

## What counts as complete

A source is not complete merely because it was downloaded, searched, parsed, hashed, indexed or summarized mechanically. A complete review has a source-specific outcome, records applicable game/version/context, reconciles its claims with relevant tests/contracts, and links useful findings to an explanatory chapter or explicitly justifies exclusion.

For duplicated files, a completed review of one identical SHA-256 content group can cover the other copies, while the mod integration and metadata still require review. Different versions of the same shared ModID are not automatically equivalent.

For runtime behavior, preserve the original test's limits. Offline XML/Lua checks cannot establish multiplayer synchronization, UI context or game-specific C-function availability.

## Savegame reading addition (2026-10-25)

- Added [read-only savegame reading](../gameplay/savegames.md), the [Campaign New World case (historical local evidence; summary available)](local-evidence.md#open-review) and [anonymized evidence (historical local evidence; summary available)](local-evidence.md#savegame-audit). Eight source saves were extracted; selected managers were read structurally. Three saves also received FileDBReader conversion and exact agreement of all condition-key/owning-GUID pairs (11100, 11116 and 12404 rows).
- Inspected RDAConsole 1.1.0, FileDBReader 3.0.3, local interpreter files/unpack driver, and pinned V2/V3 parser/dictionary implementation. The generated interpreter has guessed types and can produce invalid XML 1.0 character references. This addition does not certify every interpreter rule, nested session or save format.
- Actual release 1.021 retains the wrong New World Skip/default callback, already corrected in workspace XML under the same version. Actual saved definitions retain old callbacks and an older late registration. Current one-off migration does not reconstruct missing progression. Remaining diary/DLC risks and a misplaced TriggerSetup are classified separately in the case report.
- Saved account assignment supports solo repair-test inferences for later saves; PeerToSessionMap is not a reliable connected-peer count. Duplicated quests/listeners do not establish normal Coop duplication or confirm which manual commands were used.
- Source/tool/save hashes, excerpts and decoder validation are retained without complete saves or account identifiers. No mod/save edits, game launch, repacking, repair or new multiplayer test. Full semantic review of every Campaign/Story quest remains open. KIT017 tracks possible portable adoption and is open.


## Campaign vanilla comparison follow-up (2026-10-25)

- Compared explicit-GUID condition replacements with 364 native condition matches, including 150 event matches. The [case report (historical local evidence; summary available)](local-evidence.md#trigger-comparison) and [selected definitions/hashes (historical local evidence; summary available)](local-evidence.md#trigger-comparison) record the scope and two concrete source regressions: lost MutuallyExclusive on 151434 and revival of cancelled 151076 through 150931.
- Traced their native owners, kontor upgrade/base chains, registration/cancellation callers, event sources, resulting actions and applicable templates/defaults/property contracts. Native schema reset wording remains distinct from Q005's runtime clarification. The diary-open source comment is now explicitly retained as a qualification.
- Documentation/evidence only. No mod or save changed, no clean-game/Coop reproduction, no runtime certification of every quest. KIT018 is open; prior KIT017 evidence and adoption/exclusion history remain intact.


## Campaign 1.022 correction follow-up (2026-10-25)

- Campaign 1.022 corrects the lost native child-completion mode, preserves the newspaper reminder's native InitCampaign/quest-cancellation lifecycle using an event-gated timer, and places worker TriggerSetup under Values. Story remains 1.031; no saved-instance migration was added at Serp's request.
- The complete dependency chain passed the actual GU17.1 evaluator. A normalized comparison of all 96,272 resulting assets found exactly five expected changed trigger GUIDs and no added/lost identities. Original range/spawn actions and the native cancellation caller remain intact. [Current source hashes and validation (historical local evidence; summary available)](local-evidence.md#campaign-validation).
- C004 caller investigation found 18 play triggers / 36 script call sites. Both scripts were disabled in their earliest Git revision. Author notes document slow-speed coroutine delays and a separate speed mod's multiplayer-exit guard. Comment-only bodies are not themselves a confirmed bug; no speed change was enabled. [Caller evidence (historical local evidence; summary available)](local-evidence.md#movie-speed).
- [CodeReview (historical local evidence; summary available)](local-evidence.md#open-review) now lists only unresolved questions/risks. Existing evidence and past validation receipts are historical snapshots. No new game/MP test or publication. KIT019 is open.


## Persistent DLC milestone follow-up (2026-10-25)

- C006 is corrected in Campaign 1.022: all four final-campaign DLC gates accept Active and later terminal states of optional rebuild quest 153232, including manual/automatic abort. Triggered alone remains excluded. Native state-flag examples and the exact dataset support these names; no new persistent asset or save migration was added.
- The Cape chain 112116 -> 113430 -> 111842 depends on 113818 (700 artisans). A late evaluation after rebuild completion/abort no longer fails solely because Active expired. Existing DLC activation, population/timer and Coop/story-pool requirements remain unchanged. This is a demonstrated source-state defect, not a reconstruction of the recalled external user's specific save.
- A new complete GU17.1 pass preserves all 96,272 assets. Exactly four further gate assets differ from the preceding 1.022 output; the helper/Story XML outputs are identical. [Audit, state membership and validation (historical local evidence; summary available)](local-evidence.md#dlc-gates).
- Both speed Lua scripts now document risks and Serp's uncertain recollection that movie-time slowdown left background speed normal. They remain entirely commented; Lua 5.3 syntax passed without executing scripts. Story metadata is 1.032 for this comment update. No new runtime test, save repair or publication. The active review now contains only C005; KIT020 is open.


## Mod-composition addition (2026-10-25)

- Added [Mod compatibility](../foundations/mod-compatibility.md), reconciling Serp's direct requirement, private notebooks, both snippet collections, shared-component policy and selected actual mod comments with pinned loader/community sources. [Source register](validation/mod-compatibility/sources.json) records hashes, excerpts, classification and bounded keyword coverage. A keyword hit is not a completed review or author attribution.
- The empty-container merge plus list-entry add pattern is now explicit. Historical add/replace advice, positional repeated-name merging, copy timing, targeted Vanilla GUID selection, anchor/template preservation, shared versions, resource/Lua naming and separate save/MP limits are retained with their evidence categories.
- Ten actual GU17.1 fixtures passed, including foreign additions in both orders and explicit non-idempotence/preexisting-duplicate limits. The complete dependency chain retains all 96,272 asset identities and has zero semantic changes against the captured pre-edit Campaign 1.022 output. [Results](validation/mod-compatibility/results.json).
- Campaign 1.023 changes only the preparation/append shape for the existing 151076 timer and adds its version/changelog entry. Story stays 1.032. Existing mod source examples, snapshots and review IDs remain historical and unchanged. No game, MP, save migration, publication or kit synchronization; KIT021 remains open.

## Shared mod decision guidance (2026-11-25)

- [Mod compatibility](../foundations/mod-compatibility.md#when-to-use-or-create-a-shared-mod) records Serp's reuse policy and uses a shared effect target pool and a shared participant role as examples. Source scope for the participant example covers the Vanilla `ParticipantID` dataset in `datasets.xml` (SHA-256 `814e866f3bd38b271e0aa4fa91a1080e9e64121d54431d98c74d916739c30a48`), the workspace `shared_NatureParticipant` 1.033 `assets.xml` (SHA-256 `a6324d033d572a7fc6a73c62e4f367773a04d1366299a61e20e8f124ba086a5d`) and the reviewed LuaMedium intermediary. This records source evidence for the example. Game, save and multiplayer behavior were outside the review.
- Aligned the [bundling guidance](../foundations/identifiers-and-tools.md#shared-resources-and-development-tool-dependencies) with the pinned vscode-anno builder finding in [Q003](discrepancies.md#q003-urls-in-authoring-tool-moddependencies). The build/download execution status is unchanged.

## Serp GUID allocation inventory (2026-11-12)

- Added the [workspace GUID register](serp-guid-usage.md) and repeatable live allocation check. The scan records literal occurrences, asset/text definition evidence, source hashes and nearest mod metadata; same-ModID copies and declared-incompatible pairs are classified separately. This is a conservative source inventory, not a feature audit or runtime collision certification. Serp explicitly requests normal use of the inclusive 1500000000-1500010000 reservation for Serp assets.

- On 2026-11-25, Serp clarified that only Serp can allocate new GUIDs from this reservation. Every other user follows the [allocation rules](../foundations/identifiers-and-tools.md#asset-guids-and-independent-namespaces) for their own registered range. This is an author instruction.

## External modding-tools addition (2026-11-16)

- Added the [modding-tools section](../modding-tools/README.md), with a task-oriented Anno Toolbox inventory, Python/MSI setup distinction, CLI examples and the local fast-forward update helper workflow.
- Reviewed upstream 0.1.2 at `edb26301d79c7af1b497103ca5b5691451ad0946`: root README, packaging/CLI dispatch and linked app/export guides. This is a bounded documentation/source review, not a whole-code audit or an 1800 native feature audit.
- Explicit limits: no generated output loaded by a game according to upstream; 1800 island replacement assumed, activation/profiles unverified, no 1800 save sample; Live Link is 117-only. Conflicting Mod diff claims about 117 constructs are not accepted as 1800 support. GUI/dependency installation, game/save and multiplayer checks were not performed locally.

### Toolbox source runtime follow-up (2026-11-16)

- Added local dependency-only venv/source launchers with UI-first startup, isolated process-local settings/cache, existing ffmpeg/texconv paths and an explicit dependency-refresh helper. Upstream tracked files remain unchanged.
- GUI library imports and pip dependency checks passed; an offscreen UI window opened the installed Anno 1800 archives and enumerated 4,461 scenes/widgets. This is application startup/read evidence, not a native contract audit, preview-fidelity result or generated-output game test. See the [runtime instructions](../modding-tools/README.md#local-source-runtime-and-ui-editor-2026-11-16).

### UI editor capability audit (2026-11-16)

- Added [UI editor capabilities](../modding-tools/ui-editor.md), distinguishing new widgets from engine scene registration, UI event/action declarations from arbitrary callbacks, and whole-binary mod output from XML merge patches. Toolbox source revision is pinned.
- [Native receipt](ui-editor-audit.json) follows confirmation/pause scene container templates through 16 complete binary documents (85,546 bytes); event declarations and hashed GameContext connections are structural evidence. Arbitrary Lua bridges/new engine actions remain unestablished. No modified UI/game/MP test was performed.

### UI replacement and multiplayer follow-up (2026-11-16)

- Extended the [UI editor chapter](../modding-tools/ui-editor.md) with native PauseMenu instance/shared-template boundaries, editor-side composition proposals versus missing demonstrated Phoenix loader patch support, and the local-click versus synchronized-command distinction.
- Historical 1800 loader serializers/overlay were inspected; native scene/widget evidence is the existing dated receipt. Serp GUIEvent/command-hook observations remain qualified author evidence. No editor/loader change or game/MP test was performed.

## Discord community research (2026-11-26)

- Indexed and reconciled 115,296 unique messages from all 24 HTML export pages, including 20,333 resolvable reply pointers. Reviewed the 24 distinct cross-channel link destinations in context. See the [channel counts, version timeline and source notes](../community-research/README.md).
- The [graphics](../community-research/graphics.md) and [code/XML](../community-research/code-and-xml.md) reviews use topic and link searches across the entire corpus followed by contextual reading of selected conversations, source targets and attachments. The corpus counts measure extraction coverage. Individual findings carry their own review status and version. Remaining work includes manual reading of additional conversations and unopened or inaccessible attachments, links and videos.
- Export identity, aggregate SHA-256 over the UTF-8 filename-sorted lines `<filename> <lowercase file SHA-256>\n`: Graphics `6e3f2b78dc18090a4d680b8777baffb032adb44e8651e0e15cff0b129c1ee963`, Code `64bceea0f38d5156d8a01c0ad5b7b0fb3b7a903895f6565d58452c4e66847d5d`. The hashes cover the HTML export pages. The per-page manifest, message tables and selected research outputs are local ignored files.
- Follow-up on CFG conditions: inspected the Vanilla renderer-ID defaults and their dataset, scanned 7,928 CFG resources and traced examples to sequence tracks and consuming transforms. [CFG render conditions](../ui-and-resources/cfg-and-fc.md#cfg-render-conditions-and-sequence-tracks) distinguishes the derived bit mapping from untested engine behavior.
- Confirmed the GU17-to-GU18.4 PC release dates and documented the authoring-tool releases independently. Reviewed selected tool READMEs and source, actual Anno 1800 assets and texture headers for the cited examples, and selected reported cases. No new game, save, or multiplayer experiment.

## Annomod CLI (2026-12-09)

- Added the [Anno 1800 Annomod workflow](../modding-tools/annomod.md) for asset inspection, patch tests, dependency ordering, mod diagnostics, extraction and packaging. Tested Windows x64 3.3.0 against the local Vanilla asset database and infotip archive. Verified an include and prepatch-dependent diff, checked versus skipped patch execution, warning exit status, and 556 appended RefGuid values in decoded output. Game and multiplayer behavior remain unverified.

## Native parameter/state-chain continuation (2026-12-13)

[The lifecycle continuation](../reverse-engineering/baseline/README.md#parameter-and-state-chain-continuation) adds targeted Rizin/Ghidra and independent Capstone/byte audits for timer-to-tick integration, storage initialization/capacity rebuild, unlock lifecycle/telemetry and trigger registration. Read the [chain register](../reverse-engineering/baseline/state-chains.md) for precise closed versus partial boundaries. Native identity and current relevant schema/default/template/dataset/asset hashes are pinned per audit. Historical sources and validation receipts are retained; later corrections are additive follow-ups.

New portable `chain` queries expose ordered function endpoints, resolved parameters and remaining state/lifetime frontiers. Exact byte/source integrity, bounded semantic tracing and runtime acceptance are separate evidence categories. No new game/save/multiplayer run was performed.

## Four native frontier continuations (2026-12-13)

[Current chain coverage](../reverse-engineering/baseline/state-chains.md) now includes the ordinary-area auxiliary map's actual reader/clear/meta forwarder and resolved synchronous context traversal. The selected storage chain is closed-static. Two unlock chains add concrete owners, selector bootstrap callbacks, VisibleWhenLocked list consumers and outer component-to-map codecs; a trigger chain adds creator/index/runtime/evaluation/action/common-serialization links. These three retain their remaining world bootstrap, outer save/version/graph or active-result boundaries.

The catalogue contains 235 function dossiers, 164 fields, 182 typed relationships and 11 chains (8 closed-static, 3 partial-static). [The separate receipt](../reverse-engineering/baseline/validation-frontiers-20261213.json) records verification and preserves earlier source/receipt hashes. Current chains retain queryable history snapshots. No new game/save/MP execution or publication is implied.

## Reusable engine and scripting foundation (2026-12-13)

[The five-domain platform map](../reverse-engineering/baseline/platform-overview.md) covers object/component lifecycle, event/update/callbacks, serialization/restoration, modifier/effect configuration and command/multiplayer context. [The depth register](../reverse-engineering/baseline/platform-coverage.json) records deliberate benefit/cost choices. New native audits deepen full-OID/context lookup, existing Lua path compilation, CPython bootstrap/publication/execution, selected Python event-list subscription/invocation/removal and an AdditionalOutput config-reader chain. Existing local codecs, clock and scoped command audits supply the remaining cross-system map; no whole-game completeness is claimed.

The catalogue now holds 323 functions (including twenty tiny new event-selector thunks), 211 fields, 251 typed relationships and 36 evidence-qualified access entries. The [forty-property index](../reverse-engineering/baseline/property-families.json) is schema inventory, not forty native modifier implementations. [The separate validation receipt](../reverse-engineering/baseline/validation-platform-20261213.json) preserves prior source/receipt hashes and records new checks.

The installed Python component and current code wiring establish a real existing route, not a proven live switch/restore or universal API. Passive metadata tooling avoids native getters; runtime, payload/lifetime and MP acceptance remain explicit. The context-table count is corrected from 32 to 64 through additive evidence/history. No deployment, native invocation, new game run, save write or publication was performed.

## Cross-build inventory and structural comparison (2026-12-13)

- [The supplied-build comparison](../reverse-engineering/build-comparison.md) covers every file in both aligned Bin trees and the duplicate loose EXE: 26 shared identical files, two differing shared names, two Ubisoft-only and three supplied-only files. The supplied active loader identifies as UplayR2Unlocker; unchanged official Steam provenance is not established.
- Both EXEs have 374 common named exports, but 362 RVAs move. Only nine of 323 32-byte dossier entry probes and 25 of 1572 historical receipt byte checks match at their prior RVA in the supplied image; all 1572 match the installed baseline. Counts describe static byte evidence, not migrated functions. Semantic cross-build audits, assets outside Bin, game/save/MP acceptance and cleanup remain pending.

## Python function, event and binding continuation (2026-12-13)

Added current [function/signature comparison](../reverse-engineering/python-function-surface.md), [selected event payload/converter contracts](../reverse-engineering/python-event-payloads.md), [XML/file entry routing](../reverse-engineering/script-entry-routing.md) and [actual binding machinery with a separate extension design](../reverse-engineering/script-binding-extension.md). Current native registrations supersede old predefinitions as an inventory source; scoped Lua absence and dynamic lookup remain qualified. The camera payload is an owned eight-byte scalar copy with signed fields; session public fields and object-event converter coverage remain unresolved. `.py` file routing is statically reachable independently of the text-input flag, without a shipped Python XML example or a live test.

The [continuation validation](../reverse-engineering/baseline/validation-python-api-20261213.json) preserves previous pins and records exact native/source checks, fresh decompiler observations and structural tests. No game, save, multiplayer, hook installation or publication was performed.

## NativeModBase preventive review checklist (2026-12-13)

- Added [native safety and release gates](../reverse-engineering/native-safety.md), required by NativeModBase/AGENTS.md and linked from the host README and reverse-engineering workflow. Covers identity, native layout/ABI, hook/thread/error/rollback behavior, initialization publication, module/cache/save lifecycle and a verification matrix. Source-reviewed existing safeguards and pending host checks are explicit. Documentation only: no code change, build, game, save or multiplayer test.

## Supplied Steam binary follow-up for shared patching (2026-12-13)

[The replacement-file analysis](../reverse-engineering/build-comparison.md#replacement-file-follow-up-and-a-shared-patch-design-2026-12-13) confirms the same vendor-signed Steam EXE and restored original Ubisoft loader. The 363-entry discovery pass finds 254 equal normalized individual unwind ranges; one is rejected by eight mismatched string references, leaving 253 structural leads. Bounded complete spans of the current loader/attack observation boundaries were compared, including seven caller fragments and the profile-specific return guard. A shared DLL with exact per-build profiles is a development recommendation; host activation, full transitive contracts, Steam runtime/game/save/MP and general feature migration remain unverified. Historical receipts are unchanged.

## Separate workstreams and retained native sources

The main index now routes ordinary XML/Lua/assets/resources modding separately from native EXE/DLL reverse engineering and patching, with distinct setup, workflow and validation/tool entry points. The existing feature audit remains mandatory within its applicable scope. [Current native references](../reverse-engineering/local-references.md) point to the retained workspace Steam files; both SHA-256 values were rechecked after the temporary source was deleted. Historical receipts remain unchanged. This is documentation/source-location maintenance, not a new game or native runtime test.
