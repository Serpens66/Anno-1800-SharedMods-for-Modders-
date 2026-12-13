# Native game-code baseline

Start here when a task depends on how Anno 1800 implements a feature. Read the [game-system contracts](game-systems.md), then the original topic audit linked there. Use [the Stronghold comparison](stronghold-methodology.md) for the reasoning and preservation rules behind this baseline. It transfers an investigation method, not Stronghold's game contracts.

This baseline has two distinct deliverables: a maintained, portable semantic catalogue in [contracts.json](contracts.json), and reproducible local machine-code indexes generated from the user's executable. A queryable index helps locate evidence. A feature audit determines whether that evidence supports a change. Neither a decompiler project nor an automatically reconstructed call graph is a complete description of the game.

## Reading order for a new chat

1. Read the documentation [instructions](../../AGENTS.md), [coverage](../../reference/coverage.md) and [discrepancies](../../reference/discrepancies.md). Identify the feature, game build, extraction, execution context and intended effect.
2. Read [game systems](game-systems.md) and the applicable topic audit fully. Check the original limitations, source fingerprints and reported test conditions. Unknown parameters stay unknown.
3. Use the local query commands below to inspect a function, its containing unwind range, direct callers/callees, unresolved indirect transfers and string references. Match the executable SHA-256 before interpreting addresses. The catalogue's semantic labels require the same binary identity.
4. Trace all relevant parameter and state paths using the [native contract worksheet](../../templates/native-contract.md). Complete the [feature audit](../../foundations/vanilla-research.md) before proposing a game-dependent implementation.
5. Add new findings to their existing topic owner and update the curated catalogue if useful. Keep historical evidence unchanged. Build and verify a new local generation when the extractor, contracts or executable change.

External chats can read the maintained chapters and JSON without any installed tools. Local raw indexes and decompilations are deliberately not bundled. An external chat requiring a new machine-code audit needs the user's accessible native evidence; an old catalogue does not authorize applying its addresses to a different build.

## Query the portable semantic catalogue

These commands work with Python's standard library and the maintained files, without an executable, a local configuration or a generated database:

    python -B tools/native_contracts.py stats
    python -B tools/native_contracts.py search Season
    python -B tools/native_contracts.py function parse_condition_boolean_text
    python -B tools/native_contracts.py field "Season manager"
    python -B tools/native_contracts.py edges 0x1af61d0
    python -B tools/native_contracts.py gaps
    python -B tools/native_contracts.py verify

`verify` checks curated schema, links, source pins and the recorded receipt. Optional `verify --exe <path>` rechecks the native hash and recorded instruction bytes with pefile; `--vanilla <extraction-root>` rechecks the four pinned schema/default/dataset files. These are source/instruction checks, not a fresh semantic audit or game execution. `gaps` exposes recorded unknowns and deliberately unmapped parameters. An empty parameter list is not a zero-argument assertion.

## Build and query the local index

Run these commands from Documentation with the configured Python interpreter. Building requires the already used `pefile` and Capstone packages; queries use Python's standard library. The source defaults to `gamePath/Bin/Win64/Anno1800.exe` from ignored `local.json`. `--exe` selects another source explicitly.

    python -B tools/native_baseline.py build
    python -B tools/native_baseline.py stats
    python -B tools/native_baseline.py search Season
    python -B tools/native_baseline.py function 0x54e20
    python -B tools/native_baseline.py callers 0x54e20 --limit 1000
    python -B tools/native_baseline.py callees 0x1af61d0
    python -B tools/native_baseline.py verify

Queries report totals and truncation flags. For example, the audited Boolean helper has 579 indexed incoming transfers; a default 50-row result is a partial view. Request a sufficient limit before asserting that a caller is absent. Out-of-module targets remain raw structural observations and are classified explicitly; they are not valid game RVAs merely because they decoded.

Addresses are RVAs unless a preferred-image VA is supplied. Under live ASLR, compute `RVA = live VA - actual module base`; do not subtract a remembered preferred base from a live pointer. An address inside a range can resolve to its containing range, which does not establish a callable entry point. Query names are analyst labels, not recovered original symbols.

The build publishes an immutable generation under `outputPath/native/<full SHA-256>/generations/` and atomically selects it through `outputPath/native/CURRENT.json`. Generated JSONL, manifest and SQLite stay in ignored output storage. Query a deliberate historical generation using `--baseline`; never silently choose an older database when the current one is absent or invalid. `restore` reconstructs the disposable SQLite index from the selected generation's validated records. `verify` checks its evidence files; it is separate from checking the installed executable's identity.

When the existing static Lua registration export is present under outputPath/lua, build also imports its hash-matched wrapper/name associations as candidate search leads. Use --lua-catalogue to select an explicit export. Adjacent closure registrations remain weak leads, and every imported binding remains distinct from an audited callable signature or live public path. Missing optional input means no imported Lua leads, not complete binding coverage.

The generation records the binary fingerprint, PE layout, extractor/tool provenance, input contracts and hashes of serialized exports. Changed semantic sources need a new generation even when game bytes have not changed. Do not copy the executable, complete disassembly or analysis database into tracked documentation. Preserve older raw evidence and manifests until a deliberate retention decision; do not silently replace a historical receipt.

## What the machine index establishes

| Record | Supported interpretation | Boundary |
| --- | --- | --- |
| PE exception/unwind range | A native x64 unwind code extent supplied by this image. | A range can be a split/chained fragment. Leaf routines may be absent. It is not necessarily a complete C++ function. |
| Decoded instructions and range digest | Capstone decoded these source bytes in the selected code range. | Decoding code-shaped bytes is not proof every instruction is reachable. Gaps and incomplete ranges remain visible. |
| Direct call or external jump | An instruction encodes the recorded target; its containing range is known when indexed. | A jump can be a tail call, a thunk, a split-function edge or another control transfer. Do not equate every jump with a source-level call. |
| Indirect call/jump | A transfer exists whose destination has not been resolved by this extractor. | Missing vtable/callback targets remain missing. An empty callers result does not prove a function is unused. |
| RIP-relative reference | The instruction addresses the recorded location, possibly printable string data. | A string candidate is a lead. It does not name every nearby function or establish field meaning. |
| Imported symbol | The PE imports that symbol through the recorded import entry. | Import presence does not establish runtime use or that every dynamic import is covered. |
| Semantic dossier | A curated bounded claim with source, confidence and unknowns. | Confidence about purpose does not establish a complete ABI or permission to write memory. |

There is no automatic interprocedural parameter propagation, alias proof, heap/object lifetime analysis, complete vtable expansion, deep P-code slice, multiplayer certification or complete game API in this initial index. Those need explicit evidence and additional tooling. The Stronghold implementation includes deeper facilities; its query command names do not imply those facilities already exist here.

## Inspect selected functions with Rizin and the Ghidra decompiler

The targeted exporter uses the installed Rizin and its matching Ghidra/Sleigh plugin. Configure optional `tools.rizin` and `tools.sleigh` in ignored `local.json`, or supply `--rizin` and `--sleigh` explicitly. `sleigh` is the directory containing `x86-64.sla`, not the Ghidra application root. No installation or download is performed.

    python -B tools/decompile_native.py --rva 0x54e20 --rva 0x1af61d0

The exporter checks the executable against the semantic catalogue hash and checks each target's executable PE section. It invokes `iI`, a seek to preferred-image VA, `af`, `pdr` and `pdg` as separate commands. Each run has its own ignored directory under `outputPath/native-decompile/<full hash>/`, with original stdout/stderr, timing, tool identity, commands and an incremental manifest. A timeout preserves partial output and is not a successful decompilation. Inspect diagnostics even when an export was observed.

Compare `pdr` instructions with `pdg` pseudocode and the independent Capstone view. Decompiler argument names and types remain inferred. In particular, a hidden return-buffer pointer can look like an ordinary argument. Do not turn a guessed prototype into a callable C++ signature.

The local 2026-12-13 checks used Rizin 0.8.1 and the bundled Ghidra decompiler, Capstone 5.0.7 and pefile 2023.2.7. Rizin's startup warns that large string-search regions are skipped: this does not invalidate a targeted instruction/decompiler observation, but it prevents claiming a complete string catalogue. The initially attempted `bin.relocs.apply` setting is unavailable in this Rizin and is omitted from the maintained exporter. Whole-module `aaa` is not a prerequisite for these targeted observations.

## Join XML, Lua, native code and saved state

Use the following evidence chain for a parameter. Record each link independently; a shared name alone is not a link.

| Stage | Questions to answer |
| --- | --- |
| Authoring schema | What is the owning property/path, data type, dataset, bound and declared meaning? |
| Effective asset | Which asset, template, property default and base chain supplies the value? What overrides it? |
| Lua/TextSource entry | Which exact receiver/metatable and overload? What argument count, conversion and rejection rules occur? |
| Native binding/dispatch | Which registration, alias/hash test, wrapper and call site establish this association? |
| Native parameter | Which register/stack slot, width, signedness, pointer origin, unit and lifetime? Is there a hidden return or implicit object? |
| State mutation/message | Direct write, deferred work or typed game message? Which object, participant, area and session owns the target? |
| Consumer/result | Which later reader, normalizer, matcher, update, transition or serializer uses it? What is the terminal result? |
| Observation | Which game/save/MP test actually saw that result, with what build and active mods? |

For example, `NotificationBlockingTime` has distinct config and runtime offsets; the existence of its duration consumer does not establish why a reported warning repeats. The parent-condition object flag selects a provider path before the normal filter search; a successful condition is not automatically an object provider. Season enable, queued next season, pool selection, active season and effect application are separate state. The [game-system dossiers](game-systems.md) explain these relationships and their open ends.

Lua wrapper types, Python/TextSource metadata and native function-pointer types are different contracts. Use the [Lua binding catalogue](../lua-binding-catalogue.md) and [multiplayer audit](../lua-multiplayer-audit.md) for their current evidence. A `Net` suffix is not a synchronization proof; a matching message producer/receiver does not guarantee application for all inputs.

## Measured initial coverage

[The validation receipt](validation.json) records the first populated generation and its tool/input/export hashes: 279,487 PE code ranges; 1,630,702 transfer records; 921,222 RIP references; 745 imports; 42 curated function dossiers; 20 field records; and 3,953 additional Lua registration leads. There are 1,631 partially decoded ranges. These figures describe different evidence categories and must not be added into a count of understood functions. The five targeted Rizin/Ghidra exports, 306 curated integrity/source/byte checks and 46 automated tests passed within their stated scopes. No new runtime/save/MP check was performed.

## Evidence and update policy

Keep identity confidence, semantic confidence and ABI/storage confidence separate. A confirmed branch can still have an unknown clock unit, pointer lifetime or caller contract. Record counter-evidence and unresolved frontiers beside the finding. Do not suppress unknown values in a diagnostic because they violate a guessed enum range.

For a game update, select a new binary identity and revalidate the affected control/data flow. Byte similarity and version matches are search leads, not automatic address migration. A pattern match can identify code without validating its dependent fields or tables. For a tool update, preserve the prior generation and compare changed decoding/decompilation before promoting findings. For a wrapper or hook-host update, review that component's identity even if the executable hash is unchanged.

Keep Vanilla implementation, extracted data, historical Serp observations, mod-host integration and external components explicitly scoped. The existing topic chapters remain the maintained explanations; the baseline is their shared navigation and machine-evidence layer. New semantic facts need chapter-level explanation, source hashes and limitations, not just another anonymous JSON row.
