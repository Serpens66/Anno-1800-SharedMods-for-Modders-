# Stronghold lessons for an Anno native baseline

This chapter transfers a reviewed **research method**, not Stronghold game behavior, into Anno 1800 documentation. The comparison sources were read locally on 2026-12-13. Their identities, reviewed scope and destinations are retained in [the transfer register](stronghold-transfer.json). That register uses paths relative to the Stronghold project; those source files are optional local evidence and are not included with this documentation. The explanations below are self-contained so a new chat does not need that project.

The [native Anno index](README.md) accompanying this documentation is an initial address and discovery layer. It does not implement Stronghold's selected High P-code flows, context-sensitive slicing, reconstructed memory models, installed-backend hook checks or transactional Ghidra annotation pipeline. The comparison describes how to extend the baseline without confusing generated facts with audited behavior. Read [the reverse-engineering entry point](../README.md) and [the mandatory feature audit](../../foundations/vanilla-research.md) before using any native finding to change the game.

## What was reviewed

The main comparison source is Stronghold's `_inspect/CrusaderDE-Native-Baseline/`, selected through its `CURRENT.json`. Its captured native identity is `FBCB93195FC7EFCA9BDAC5204852EFDD76F9818F59A6711750D77C9CEF2831E2`. This is a Stronghold identity, never an Anno build identifier.

| Source group | Review performed | Meaning of coverage |
| --- | --- | --- |
| `AGENTS/native-analysis.md`, `native-hooks.md`, `ids-enums.md`, `runtime-lifecycle.md` | Complete reading | Research, parameter, identity, diagnostics, hook ownership and lifetime rules; implementation and game-specific claims were not independently replayed. |
| Baseline `CURRENT.md`, `CURRENT.json` | Complete reading | Navigation, architecture, selected identity and reported coverage. |
| `tools/semantic/ANALYSIS.md`, `NATIVE_KNOWLEDGE.md` | Complete reading | Pipeline/query contracts, evidence limits and annotation lifecycle. |
| `tools/semantic/query.py` | Selected source sections | Function resolution/packets, read-only database access and query commands; not a whole-module validation. |
| `tools/semantic/curated_knowledge.py` | Selected source sections | Evidence, function identity, confidence and hook-span validators; not every report/build path. |
| `sem/FBCB9319/DATABASE_INFO.json` | Manifest identity, validation counts and input structure | Captured provenance and selected generation; not a fresh database reconstruction. |
| Vanilla index and memory summary, function claims and four hook-span rows | Topic and representative record inspection | Curated representations and their qualifications; not all feature audits or native instructions. |
| Script Extender `ReverseEngineering` runtime-debugging, IDB-migration and struct README documents | Complete reading | Cross-version and interop lessons; Stronghold/Unity setup is not applicable Anno setup. |
| Wider instruction topics and small Script Extender RE tools | Additional complete source reading documented below | Scope and per-file hashes are recorded in the transfer register; no execution. |
| Other semantic tools, native archives, decompiler exports, projects and large source/header modules | Inventory only where discovered | Their existence does not establish a completed source review or successful execution. |

No Stronghold game, baseline builder, debugger attachment or runtime hook test was executed for this transfer. Existing acceptance observations retain their original scope. The 150 reported feature dossiers and the full historical archive were not read exhaustively. An unreviewed archive is not evidence that a feature is understood.

## Keep five layers distinct

A useful baseline has several related layers with different authority and update rules.

| Layer | Contents | What it establishes |
| --- | --- | --- |
| Binary identity and raw extraction | Full module hash, PE sections/imports, independently decoded instructions, raw strings/references/function candidates | Facts about one input image and the extractor's reconstruction. |
| Semantic working project | Analyst names, comments, selected types and explanatory links | A maintained interpretation whose origin and confidence remain visible. |
| Audited contracts | Function, parameter, field, state and message records with proof sources and open questions | Bounded conclusions from reviewed control/data flow. |
| Curated topic knowledge | Current explanation per game system, linked to dated audits | A usable entry point for new chats, including contradictions and limits. |
| Mod integration and acceptance | Hook ownership, changed behavior, dependencies and test observations | What a particular mod changes and what was checked. |

Stronghold keeps raw projects and historical generations immutable while allowing a separately owned semantic project to improve. Its current summaries live apart from dated audit evidence. The SQLite database is a reproducible local search index, not the sole copy of knowledge. Anno should retain these distinctions even when the first implementation uses smaller JSON/JSONL indexes.

A mod source can contain a useful native observation, but the observation needs a separately identified Vanilla proof. A successful mod, test fixture, wrapper name or callback does not automatically describe every native caller. Put mod decisions and acceptance in their integration context; extract reusable Vanilla facts with an explicit evidence chain.

The equivalent cross-layer join for Anno is often schema/defaults/assets -> inherited effective values -> Lua/textsource binding -> native producer -> queue or manager -> consumer -> UI/save/session consequences. Stronghold's managed/PInvoke/XAML joins illustrate this method; they do not prove that Anno has the same layers or entry points.

## Read a function as a contract

A useful function dossier answers what reaches the function, what it interprets and what happens afterward. Keep discovery output and reviewed conclusions separately labelled.

| Record element | Required content |
| --- | --- |
| Stable identity | Claim ID, module/full binary hash, entry RVA, known end/ranges and exact source of function boundaries. |
| Name | Analyst label, original symbol or wrapper-derived name, with name origin and confidence. |
| Evidence | Source identity/hash/location, relevant instructions/call sites, category, independent chain and bounded conclusion. |
| Invocation | Native convention, implicit object/hidden result arguments, parameter and return representation, supported entry contexts. |
| Parameters | Ordinal, machine location, width/type, signedness, semantic domain, unit, source and transformations. |
| Control flow | Relevant branches, alternative entries, abort/error/fallback paths and unresolved indirect targets. |
| State | Reads/writes, ownership and lifetime, manager/object bases, invariants, later readers/writers and normalization. |
| Result | Return/out values, allocations, enqueued messages, callbacks and terminal effects. |
| Limits | Partial review frontier, unresolved evidence, test conditions, build applicability and counter-evidence. |

Identity confidence, meaning confidence and ABI confidence are independent. A function can have a confirmed entry and probable role while its safe callable signature remains unknown. Preserve unknown parameters or return representation as unknown. Do not construct a callable C++ declaration simply because a decompiler prints one.

Caller and callee lists are useful navigation, but a direct-call graph is incomplete when there are virtual calls, function tables, callbacks, message dispatch or tail calls. A data reference to a function is not itself a proven indirect invocation. Record unresolved edges and the reason a boundary remains open. Conversely, do not stop at the first plausible helper when the effect depends on later code.

### Parameter provenance and transformations

Trace each value from its source to every relevant use. For Anno, distinguish asset GUID, live object identity, participant, session, enum, list index, text/resource identifier and pointer even if several use the same integer width.

A parameter sheet should record the source field or API argument, explicit/inherited/default value, native argument position, intermediate conversions, effective use and observable result. Preserve truncation, sign/zero extension, scaling, clamping, sentinel handling, normalization and branch-dependent substitution. A name such as `amount`, `time` or `index` is insufficient without unit, base and domain.

Keep register/stack locations tied to the observation point. A fifth stack argument at function entry is not at the same offset after a prologue changes the stack. A call-site register value may be copied, transformed or replaced before use. Validate hidden object arguments, aggregate returns and out pointers before declaring an invocation ABI.

Use a producer -> transformation -> consumer table for each disputed parameter. If two paths transform the value differently, retain both. An audit needs more than the path taken by the motivating example.

### Returns and side effects

A returned Boolean may describe acceptance, scheduling, completion or a predicate; only the caller/consumer establishes which. Follow out values independently. A queued command is not immediate state mutation, and a manager field update is not proof that UI, serialization or other peers consumed it.

Trace error and fallback returns along with success. Distinguish attempted dispatch, successful insertion, actual processing and user-visible output. An installation or initialization marker proves neither a callback nor a completed operation.

## Memory and field contracts

A displacement establishes an address expression in one instruction, not the original structure definition. For every field, name the base: module, manager, record, subobject, public interop view or temporary buffer. Retain the equation from base to record and from record to field.

| Question | Evidence to retain |
| --- | --- |
| Which record? | Manager provenance, slot formula, stride, prefix/header and pointer indirections. |
| Which identity? | GUID/OID/index domain, generation/reuse discriminator, sentinel and invalid cases. |
| Which storage? | Width, alignment, signedness at each operation, array count/stride, known extent and overlapping aliases. |
| Which meaning? | Producers, consumers, branch use, competing historical interpretations and confidence. |
| When valid? | Allocation/destruction, loading/spawning, session switches, callback lifetime and thread/tick phase. |
| Safe to read/write? | Independently verified binding and bounds, permission and consistency requirements. |

Stronghold's field catalog separates a preferred meaning from a hash-bound storage binding and read permission. A field with a plausible meaning but unknown storage remains unreadable under the catalog's default policy. Relaxing semantic confidence never relaxes memory safety or proves a write contract.

Retain overlapping alternatives explicitly. A DWORD and two WORD interpretations can coexist historically; neither authorizes conversion, merging or writes through the other. Signed comparison behavior can differ from the unsigned type chosen by a wrapper. An observed scalar width does not establish the entire enclosing object extent.

A useful Anno field record therefore has a permanent identity, owning record family, binding hash, origin, offset/size, element count/stride, read/write access evidence, meaning confidence, storage verification, aliases and source references. Unknown object extent must remain unknown. A known prefix is not a full native manager definition.

### Avoid off-by-one and frame mistakes

Stronghold's concrete ID/index and tile-origin mistakes show why basis is part of every contract. Do not import its numeric bases or coordinate scale into Anno. Instead determine Anno's actual source and target domains independently, document each conversion once at the boundary, and keep variable names explicit.

A wrong index base can still reach a valid neighboring object, so successful lookup is not proof of correct identity. Similarly, a symmetric-looking distance test can be wrong if one coordinate is a corner and the other a center. Boundary tests need independently derived expected positions and the native comparison semantics.

### Metadata views are not executable contracts

Stronghold's Ghidra NativeKnowledge views carry offsets, names and documentation without automatically changing native signatures or pointer types. Unverified storage renders as undefined bytes; documentation-only carrier types are not applied to game memory. The same separation is useful in Anno: rich analyst notes can exist before a safe type assignment is justified.

An importer should own only its annotations, check the program hash, detect manual edits/collisions, transact changes and verify a second import is unchanged. Removing an owned type requires an explicit migration because humans may already reference it. This is future annotation-pipeline guidance, not a feature supplied by the initial Anno index.

## Data flow, state flow and time

A state transition audit follows both the decision and its consequences. Identify the initial state, triggering context, eligibility checks, mutation, next update, normalizers and final externally meaningful state. Include later writers that can undo an apparent fix.

When a symptom is intermittent, ask whether the observed field is authoritative, a scratch accumulator, cached snapshot or partially rebuilt value. An external read can combine several phases even when it performs no writes. Record thread, tick/frame/session context and the method used to obtain a consistent snapshot. The Stronghold observations demonstrating this are specific to Stronghold; they justify asking the same questions in Anno, not assuming the answers.

A read-only debugger snapshot, isolated original-code replay, in-game single-player observation and multiplayer test are different evidence. Preserve those distinctions. A scalar result matching an offline reconstruction does not prove lifetime, ownership or synchronization.

For Anno multiplayer paths, follow wrapper -> producer -> serialized payload -> transport/queue -> receiver -> mutation, with participant and session scope. A method name or `Net` suffix alone cannot establish scope or determinism. The [existing Anno multiplayer audit](../lua-multiplayer-audit.md) supplies bounded examples.

## Query design and honest output

Stronghold's query surface includes function/caller/callee lookup, full-text search, instructions, flow, bounded traces/slices, memory accesses, types, switches, summaries, feature dossiers, version changes and hook checks. That breadth depends on its existing extraction pipeline and populated records. It must not be advertised as implemented merely by adding equivalent command names.

The initial Anno discovery layer should make exact addresses, source identity, confidence and links easy to retrieve. Any later semantic query should return its coverage limits alongside the result.

| Query result | Required qualification |
| --- | --- |
| Function/callers/callees | Exact selected binary, boundary source and unresolved indirect/tail-call cases. |
| Search | Match excerpt and source; no semantic conclusion from word proximity. |
| Parameter trace/slice | Seed, direction, supported ABI, caller context, budgets and unresolved frontier. |
| Memory access | Reconstructed address expression, widths/casts, model authority, unknown aliases and bounds. |
| Switch | Known labels, raw table observations, shared bodies, defaults and unknown labels kept separate. |
| Function summary | Audited contract separated from decoded writes and inferred effects. |
| Version diff | Match confidence and structural changes; no automatic equivalence or migration claim. |
| Hook check | Backend/profile, actual span, conflicts, incomplete ownership and outstanding live checks. |

A trace should withhold an unsupported argument/return binding rather than invent one. Memory analysis should not silently equate pointer loads or infer valid IDs from indexed access. A bounded trace exposes omitted edges; empty output is not proof of absence. Truncated pseudocode or paginated results must visibly say so.

The Stronghold implementation opens SQLite in read-only mode. Its reproducible database can be restored from tracked exports without changing the reference manifest. Anno's maintained source records should remain useful without a local binary database or access to either author's machine.

## Diagnosis before correction

An open-ended diagnosis gathers the values needed to determine the contract. Do not discard unexpected values under the very assumption being investigated. Restrict reads by proven memory bounds, pointer validity and immediate safety requirements; retain safely captured raw values and context when semantic interpretation is unknown.

Place an observer at the earliest common point that sees the suspect states. Record initialization, first real callback, stable object identity, before/after state and the result of the operation. Throttle repeated identical failures while preserving the first useful context. Define count invariants where possible, such as eligible = changed + remaining, and explain exceptions.

Match the native metric, signedness and comparison edge. A substitute Manhattan/Euclidean formula, a different overflow width or `<` changed to `<=` can make an apparently reasonable diagnostic misleading. Use independent expected values for boundary checks.

Keep original invocation, optional correction and capture/logging in separate failure paths. A logging exception must not suppress the original call. A correction failure must not make diagnostics claim success. Unless the audited hook explicitly supports suppression, invoke the original exactly once.

Before interpreting a run, mechanically check expected markers, callback errors, invariants and stable identities across repeated operations. An install-success line is not a live event; an event is not terminal success. Unknown static contracts remain open and motivate a focused observation plan.

## Hook ownership, span and lifetime

This section records reusable review questions from Stronghold. Its RedBird implementation sizes, CLR/Unity cleanup behavior and APIs are not Anno backend contracts. Audit the actual Anno hook host/backend separately.

1. Identify the target as a function entry or an instruction site. A call instruction is not its callee. Resolve branches/RIP-relative targets only from validated complete instructions and check module/section boundaries.
2. Determine the backend's real overwrite span, rounded to full instructions. Retain original bytes, instruction boundaries, continuation, relocation requirements and incoming edges. A direct or indirect entry into the interior can invalidate a placement.
3. Record live-in/out registers, flags/SIMD, stack and all outgoing paths. A callback register mask does not automatically prove every required machine state survives.
4. Check disk identity and live bytes separately. Another mod can patch an unchanged executable in memory. Publish ownership/ranges and reject overlapping claims without overwriting foreign code.
5. Validate every part of a feature before publication. A failed unpublished candidate can roll back. After another thread can enter a callback/trampoline, lifetime and quiescence become separate proof obligations.
6. Prefer logical disabling through a published callback whose inactive path preserves Vanilla semantics. Safe removal requires proof that no executing or future-returning thread can reach freed code and that dependent hooks remain valid.
7. Detect later foreign overwrites without attempting an unproven automatic restore. A shared host can coordinate one interception and multiple typed observers, but must document ordering, exceptions, mutation rules and event-data lifetime.

Hook installation, subscription acceptance and observed event delivery are separate outcomes. The [Anno shared-hook discussion](../README.md#shared-native-hooks) records actual Anno evidence and its test limits. A Stronghold hook test never certifies an Anno target or backend.

A matching signature does not establish field offsets or semantic identity across builds. Recovering a changed layout needs independently supported anchors and a second check; otherwise keep the feature bound to the reviewed hash. Cache entries are lookup aids that require validation, not a bypass for unsupported builds.

## Freshness, updates and reproducibility

A complete manifest identifies the binary, extracted artifacts, tool versions/configuration, semantic source snapshots, analysis generation and validation results. Several freshness dimensions can diverge:

- A different native hash invalidates address-bound use until the new build is audited.
- An unchanged native hash with changed wrappers/headers/hook sources leaves native machine facts useful but can invalidate current interop or hook-ownership claims.
- A changed decoder/decompiler/backend requires its dependent extraction or machine checks to be refreshed.
- An edited topic summary does not retroactively change the historical bytes or certainty of its audit evidence.

Stronghold explicitly retains historical source hashes and can resolve changed evidence through source history. Never replace a pin merely to make validation pass. Distinguish the captured statement from a current source snapshot and link a correction to its predecessor.

Build a new generation in a separate candidate location. Verify source identities, complete export records, instruction-byte agreement, referential integrity and coverage before switching the selected manifest. A tool returning zero is insufficient if compilation/export failed silently or some requested functions are missing. Checkpoints may be reused only when the machine profile and relevant inputs match.

When multiple writers are possible, capture the manifest/source inventory, use a publication lock and compare identities before replacement. New files count as source drift as well as edited files. A conflict should preserve the candidate for review/retry rather than overwrite concurrent knowledge. This is future pipeline guidance; it does not claim the initial Anno index has a Stronghold-style publication transaction.

Keep raw baseline and historical acceptance records unchanged. Treat SQLite, compiler caches, temporary checkpoints and game files as local artifacts; promote reviewed facts deliberately. Restoration should reconstruct an absent search index from retained exports without rewriting its historical reference manifest.

### Cross-version comparison

Names, signatures and structural similarities can propose a match. Verify candidate entry identity, callers, relevant branches, parameter conversions, fields and side effects on the new binary. A migrated name is not a migrated contract. A matched function can retain its bytes while a caller, global layout or queue consumer changes.

The Stronghold IDB migration guide itself requires manual checking after automatic name transfer and warns that repository projects/headers can be stale. Do not import its original managed signatures or offsets into Anno. For Anno, retain old/new hashes, match method/confidence, changed dependencies and unverified boundaries.

### Coverage numbers are not knowledge completeness

The inspected Stronghold manifest reports 4,478 analysis functions and 150 feature dossiers, while its query architecture supports many deeper analyses. It also reports zero general API-contract rows. The presence of an API-contract table or command is not populated coverage.

Its prose reports 79,775 reconstructed memory accesses while the inspected manifest records 81,350 analysis-memory rows. These may reflect different revisions or scopes; this transfer did not reconcile them. Treat each count as a dated, scoped report rather than silently updating historical documentation. The general lesson is to publish measured extraction status, reviewed contract status and runtime acceptance separately.

## A practical continuation checklist

For each new Anno feature, read its topic summary and known discrepancies, verify the current executable/data identity, and query the relevant address/discovery records. Then close the feature-specific schema/asset/binding/native/control/data/state chain before proposing behavior changes. Record unknowns where the evidence ends.

Retain the audit as evidence, add the current explanation to the owning topic and update structured contracts only with their stated confidence. Add mod integration and tests in their own scope. Validate links, encodings, machine-readable references and any generated identity records without rewriting historical receipts. Report source review, structural checks, offline execution, game/save and multiplayer outcomes separately.

This produces a baseline that grows through reviewed features rather than a large collection of unexplained addresses. Deep decompiler data, slices and automatic memory models can be added later with the explicit limits described above.

## Additional cross-system lessons from the wider Stronghold project

A second pass read the remaining reverse-engineering-related instruction topics and the small import/export/conversion tools in the Script Extender's `ReverseEngineering` directory. The transfer register records their individual hashes and actual scopes. This extends the reviewed method; it does not claim a complete audit of the game-specific headers, large `EngineInterface.cs`, compressed native archive, historical ReClass projects or hundreds of gameplay dossiers.

### Wrapper scope and creation completeness

An API wrapper can have a narrower or broader scope than its name suggests. Stronghold's instructions document type-wide pathfinding switches that do not rebuild existing paths, a raw object-creation API that omits surrounding registrations, a helper that only bypasses one predicate, and a large interop structure that must remain a view rather than a copied value. These are comparison examples, not Anno API contracts.

For an Anno wrapper audit, record whether a parameter is local to one invocation, object, participant, session, asset type or process; whether a change affects already-created state; and which checks remain after a bypass. Distinguish allocating a core object from registering it with managers, tiles, rendering, UI, interaction, persistence and networking. Determine the real initialization states and do not force a guessed terminal state to make verification pass.

Correlate a creation return, synchronous callbacks and final object state through a stable invocation identity. Match current object identity, owner, type and position where those are meaningful; a reused slot alone is insufficient. Verify header layout against the actually consumed compiled interface. A checked-in reverse-engineering header, installed wrapper and native instructions can disagree even when compilation succeeds.

Keep the installed component, source checkout and analysis snapshot identities separate. Check actual methods/fields/signatures and visibility at the boundary. An update number, absent changelog entry or successful build does not prove a known runtime issue was repaired. Refresh only dependent annotations/contracts when their source changes; do not casually regenerate an unchanged historical raw analysis.

### Lifecycle is a state machine, not one start event

Stronghold's mission-lifecycle instructions distinguish early initialization phases, successful managed return, native loading, render data readiness, first state snapshot, running multiplayer simulation, failed attempts, replacement and genuine end. They also document delayed actions being replaced by later save restoration. None of those concrete Stronghold callbacks is an Anno callback.

The transferable baseline contract should identify each actual Anno entry path: new world, load, editor, scenario, restart and delayed network participant where applicable. Name the readiness condition needed by the consumer instead of equating every post-hook with a fully usable world. Preserve an attempt/session generation, start kind, highest reached phase and end reason. Reject stale queued work after replacement, and clean up session data even if a feature became disabled before end.

Late subscription replay is different from a new game event. State whether replay exists, what context it carries and whether a consumer may repeat one-time world changes. New-game initialization must not accidentally rerun on save restore or a late observer. A timer record should distinguish scheduled, retained after load, executed, canceled and obsolete-generation states. Scheduling success alone does not establish execution.

### Network authority and execution phase

The wider Stronghold sources distinguish asynchronous control-plane packet callbacks from tick-synchronous simulation commands. They report that callback threads can vary and overlap. The general Anno lesson is to audit the actual transport and receiver context, rather than infer a thread guarantee from one observed thread ID or a convenient event abstraction.

For asynchronous observations, copy callback-scoped payload/context before returning and marshal only through a validated destination context. Revalidate session/generation, operation, sender authority and relevant current state after dispatch; pre-enqueue validation can become stale. Queue ordering, nonblocking delivery, coalescing and lost-wakeup handling are part of the adapter contract. For simulation mutations, preserve the game's audited deterministic execution path instead of moving it arbitrarily to a UI queue.

Identify authority from transport provenance and session membership. A sender field inside the payload is a claim, not independent authority. Distinguish host-controlled settings, personal per-player data and locally derived presentation. Do not send a received authoritative value back as a second local change. Deep-copy mutable data whose owner may later change it.

A command sent through a queue can also be delivered to its sender. Determine whether the correct behavior is apply-once in the common receiver rather than preapply locally and receive again. Explicit target state and stable object identity are generally easier to reconcile than toggles and local slots, but their correctness still requires the actual Anno protocol audit. Record serialization framing, payload limits, backend fallback, registration timing and ordering constraints. A successful return from a native void queue means acceptance/enqueue at most; it does not prove delivery, execution or agreement on all peers.

Networked-state structures, lobby lists and local skirmish placeholders are not universally reliable multiplayer predicates. Confirm actual peer participation and loaded world context for a multiplayer claim. Settings synchronization, join, departure, slot reuse, save restoration and lobby/world transitions are distinct test cases. Stronghold's numeric limits, packet IDs and APIShared mechanisms are not transferred to Anno.

### Desync evidence and first divergent writer

Compare recordings from the same world, participant set and binary/mod inputs. Match simulation tick and phase rather than local wall clock, installation path or locally assigned session ID. Explicitly report missing/duplicate checkpoints, buffer loss and incomplete coverage.

Locate the last regular matching checkpoint and first differing checkpoint, then narrow category -> object identity -> field -> writer. Keep ordinary checkpoints separate from repair-phase snapshots. Repair shows what was reconciled and may erase the original evidence; the source peer chosen for repair is not automatically the correct original state. Preserve the pre-repair window before buffer rotation and compare repaired state separately.

Separate command creation, encoded bytes, queued tick, actual execution and resulting world mutation. Identical command bytes/ticks establish common input to that handler, not equal result. Temporal proximity is a lead, not causation. A missing observer record proves missing coverage unless its presence was independently guaranteed. A zero result before a downstream lookup differs from a zero result after a failed lookup.

Do not assume local camera, selection or UI state can never influence synchronized data. Stronghold contains concrete counterexamples, but Anno needs its own writer/consumer proof. Capture local inputs as possible triggers while comparing only the intended shared world state. Reevaluate each run from its current identities and ticks rather than hard-coding the IDs implicated in an earlier incident.

Start with bounded passive probes. Keep native state, random inputs and transport order unchanged. Record diagnostic cost, drops and phase transitions; increase depth only around a useful window. A proposed correction needs the formerly differing field and several subsequent shared checkpoints to agree, with independent reproduction and regression controls. Prefer offline fixtures from captured inputs for a confirmed path, then verify the in-game context separately.

### Performance evidence and observer effects

An interception can be expensive even when its callback body is empty. Measure transitions, register/flag preservation, allocation, contention and cache effects as well as application code. A mod can also increase a costly Vanilla fallback without spending much time in its own callback. Trace the downstream native work and compare counters, failed searches, repair attempts and repeated operations before optimizing the visible wrapper.

Use controlled inputs, fixed relevant scene settings, repeated alternating variants and the same measurement tooling. Separate base game, required infrastructure and optional feature layers. Whole-run throughput can change because a feature changes simulation behavior; it is not automatically pure overhead. Measure pauses, startup, first post-load work and steady-state simulation separately. Frames, calls into a run loop and actual world ticks can advance differently, so one smooth graph cannot exclude a stalled simulation.

Stack presence is not time ownership. Distinguish inclusive stack membership, innermost application frame, native self time, wrapper/trampoline time and unassigned samples. A wrapper enclosing a Vanilla call can carry all of that call's time. Truncated top-N reports omit the long tail; retain denominators and sampling coverage before comparing totals. Map generated stubs using their actual logged bounds, not a broad address window that captures neighbors.

A sampler that suspends a thread can deadlock if it subsequently calls code requiring a lock held by that thread. Audit symbol lookup, unwind, allocation, JIT/import binding and logging in the suspended interval. Stronghold-specific sampler fixes are evidence about that implementation only; the general requirement is a noninterfering, bounded observation path and explicit observer-cost controls.

Before adding per-frame UI work, follow locks through indirect helpers. Requesting a held global game lock can stall UI even with an empty protected body. A cheap, threadsafe demand check can avoid idle work, but guarded state must still be validated under the proper ownership. Snapshotting or nonblocking retry is appropriate only where the actual consumer contract permits it. Do not remove necessary synchronization under the label of optimization.

Caches require a proven validity interval. A nominal tick event can be conditional or use a different counter than a native pass. Record the actual no-write interval, invalidation triggers and fallback outside it; in diagnostics compare reused results with fresh evaluation. Move work between startup and gameplay only with an explicit performance tradeoff, and verify the actual loaded artifact hash so a failed build or parked plugin does not make the measurement describe old code.

Optimization checks should compare behavior/invariants against an independent reference, not exact old source wording. A decoded machine stub still needs a suitable harness for register, flags/SIMD, stack and control-flow behavior where those contracts matter. Confirm that the test actually executes in the build; discovered test files are not proof of test coverage.

### Counter-evidence, external ownership and proportionate gates

The root and review instructions require a concrete failing input/state and an active attempt to disprove each candidate finding. Follow guards, caller ordering, lifetime, thread context and existing shared/external handling before reporting a defect. Deliberately permanent hooks, intentional Vanilla behavior and accepted limits are not automatically bugs. Apply the same scrutiny to a proposed correction, including outside-case behavior, later state consumers and save/editor/multiplayer effects.

Keep confirmed findings, plausible unresolved leads and design suggestions distinct. No minimum finding count is useful. A baseline can truthfully report no confirmed defect within the reviewed scope. A static risky-looking path is not a reproduced game-breaking outcome.

Attribute a defect to the owning component and retain that component's identity. Local workaround placement, author-report preferences and accepted risk decisions belong to integration policy, not Vanilla facts. Stronghold-specific decisions about modifying external components, branches, reports, JSON libraries or release tooling do not become Anno rules merely because the source was read.

Each blocking validation should prevent an identified error or secure a required contract. State the valid cases it must preserve, including restart/recovery and already-existing state. Avoid speculative restrictions and stale state snapshots as permanent gates. This does not weaken necessary native hash/span/permission checks. Historical evidence remains dated, while current operational instructions use verified current configuration.

### Import/export tools: useful discovery, limited authority

The Script Extender directory was fully inventoried. Its small converters, IDA toolkit loader, function-table renamer, nine import/export modules, name-diff utility and Kaitai schema were read as source; none was executed for this transfer. Large source/header/project/archive artifacts remain inventory-only.

- The function exporter emits named `c_game_` entries using decompiler, stored or guessed type information. The definition importer matches current names and copies parameter names while preserving current argument types, return type and calling convention; it reports count mismatch. Therefore an exported signature and a completed import are different evidence, and guessed types need their own authority label.
- The C# argument importer applies names only when the parsed declaration count matches the current native argument count. This assists naming but does not independently prove a native ABI or meaning.
- Simple globals import exact saved addresses. Contextual globals use an ordinal memory reference within an already-named function. Pattern globals score mnemonic/operand context, then permit a lower-score or offset-proximity fallback. These are migration candidates; require binary identity, unique structural corroboration and actual target/dataflow review before using the result as an Anno address contract. Do not turn an importer label such as OK into semantic confirmation.
- The function-table renamer maps slot number through a parsed C# enum and may force names. Preserve table identity, aliases/shared targets, parser limits and existing analyst annotations. A table-derived label is a role hypothesis until the table/slot/function relation is audited.
- The C#-to-C converter handles fixed buffers, explicit offsets/padding and dependency ordering, and rejects some unsupported overlap/layout cases. The enum converter changes declaration form and ignores explicit C# base types. The ReClass converter has a default node type for unknown types and basic nesting. Generated presentation therefore needs checked sizes, offsets, signedness and unsupported-case reporting before memory use; it is not independent native-layout evidence.
- The name-diff utility compares first-column names, not control/data flow. XAML extraction and the little-endian Kaitai DAT schema describe Stronghold resources, with unresolved fields retained as unknown. They illustrate format identity and length/padding documentation; their byte layout and extraction tools are not Anno resource formats.

Keep these historical migration aids separate from the newer hash-bound semantic pipeline. Import into a controlled semantic copy, review the candidate changes and preserve raw annotations. No converter, automatic name match or format parser replaces the feature-specific Vanilla audit.
