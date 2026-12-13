# Tools and checks

Read [setup](../setup.md), [workflow](../workflow.md) and [maintenance](../maintenance.md) first. All commands below are relative to the Documentation folder. Substitute your interpreter's absolute path when it is not on PATH.

## Routine read-only checks

    python tools/validate_docs.py
    python -m unittest discover -s tests -v
    & .\tools\check-setup.ps1

`validate_docs.py` checks internal links/anchors, text encoding/CRLF, active personal-path leakage and XML snippet well-formedness without changing files or writing a receipt. It needs only Python's standard library. It does not execute Lua or evaluate ModOps. Tests cover configuration/source resolution, isolated use and setup error cases; fake game files in setup tests establish presence handling only.

The Windows setup check is read-only and accepts `-ConfigPath`. Python source tools accept the `ANNO_DOCUMENTATION_CONFIG` environment variable. All configured relative paths are based on that JSON file's location. No check installs tools or extracts game data.

For tooltip research, run `python -B tools/find_infotips.py --guid 500460 --references` from Documentation. It joins the decoded export, main assets and localization; optional reverse lookup prints exact numeric matches in asset fields, templates and defaults. See the [infotip lookup workflow](../ui-and-resources/infotips-and-text.md#find-the-layout-for-a-specific-ui-area) for text search, alternate language and how to verify a binding.

## Serp GUID allocation check

This scanner is fixed to Serp’s reserved range. Use it for new GUID allocation only when the current user is Serp. `python -B tools/guid_inventory.py --check NUMBER` scans the configured workspace for the candidate GUID. Read the [register](../reference/serp-guid-usage.md) for scope, exit codes and limitations. `--write` explicitly refreshes the maintained Markdown/JSON register after allocation; omit it for read-only checks. Same-ModID and declared-incompatible definition pairs are classified separately from pairs needing review.

## Source research and offline evaluator tools

The existing `inventory.py`, `vanilla_audit.py`, `runtime_audit.py`, trigger audits and offline evaluator scripts are specialist maintainer tools. They require configured sources, and many require `lxml`; evaluator scripts additionally require tools.xmltest. They are not prerequisites for reading the knowledge base. Configure the relevant checkout in sources or researchPath; never rely on Serp's temporary research folder surviving.

Fresh extraction/check outputs go to ignored outputPath. The dated artifacts under reference remain historical inputs; new output is not automatically promoted over them. Existing generators may read those historical inputs, so they are not a general current-game build pipeline. Source IDs/hashes must still be checked and interpreted for the feature.

Run evaluator scripts only after the relevant feature audit. Anno 1800's actual xmltest.exe is required; do not substitute xmltest2.exe. Inspect logs, match counts, output files and preservation assertions. Missing tools/sources mean checks are unavailable, never passed. Run Git/Lua outside the Windows sandbox; use the documented permission retry for infrastructure startup failures.

The `build_*`, `complete_*`, `finalize_*`, `integrate_*`, `link_*`, `make_*`, `record_*`, `review_ledger.py` and `reconcile_*` scripts are historical authoring utilities. Some intentionally rewrite chapters/ledgers and contain dated user-answer logic. Do not run them as validation or automatic maintenance; review their entire intended diff before deliberate use. In particular, a recorded test result must not be regenerated from a script's constant claim.

For XML/trigger/Lua reader scenarios and the one-time migration checks, see [consolidation](../reference/consolidation.md). Those checks are not game, save or multiplayer tests. Existing offline results remain in [offline validation](../reference/offline-validation.md).

## Native reverse-engineering tools (separate workflow)

The following tools analyze native binaries/contracts and support the [native workflow](../reverse-engineering/README.md). They are not prerequisites for ordinary XML/Lua/resource modding. Use the [retained reference registry](../reverse-engineering/local-references.md) for current Steam inputs; the temporary download tree is gone.

### Native machine-code baseline

Use [the baseline instructions](../reverse-engineering/baseline/README.md) for native_baseline.py build/stats/search/function/callers/callees/verify/restore and targeted decompile_native.py exports. Building uses the existing pefile and Capstone environment; Rizin/Ghidra is optional for targeted decompilation. All raw output and the disposable SQLite index remain under ignored outputPath. The curated catalogue and source chapters stay readable without these tools. This is native structural and semantic-source validation, not a game/save/multiplayer test.

### Curated state-chain queries

`python tools/native_contracts.py chain clock` (or `chain unlock`, `chain storage`, `chain trigger`) reads the portable curated register without native tools. `stats`, `function`, `field`, `edges`, `search` and `gaps` remain available. Chains retain their boundary, ordered function phases and unresolved consumers. A function's additive `followups` preserve later corrections next to its original source. Refined chains retain a `history` snapshot of the previous boundary, status, phases and remaining frontiers. Verification checks the historical source pin, phase dossiers and previous-catalogue fingerprint; queries return current and historical scopes together. See [the state-chain guide](../reverse-engineering/baseline/state-chains.md).

### Existing-script access and passive Python discovery

`python tools/native_contracts.py access ObjectBuilt` searches the curated access register using only the standard library. Results keep exposure category, audited target dossiers, context/lifetime/error/MP unknowns and a separate runtime-tested flag. `stats`, `search` and `gaps` include the access register. An exposed name is not a complete callable ABI or permission to invoke an arbitrary native address.

[The platform guide](../reverse-engineering/baseline/platform-overview.md#discover-names-without-activating-event-getters) explains `dump_python_bindings.py`. It defines Python-3.5-syntax helpers for an already selected game interpreter; it performs no automatic game import, getter evaluation or command call. An explicit call writes only the selected metadata output. Use a fresh capture filename. Offline tests verify descriptor/proxy avoidance, bounded discovery and syntax; actual in-game execution was not performed.

The targeted native exporter now recognizes both fcn and PE-named sym decompiler definitions. Named-function/disassembly/diagnostic/timeout cases are tested. Historical rejected or timed-out exports remain historical; accepting a fresh export does not rewrite an older receipt.
