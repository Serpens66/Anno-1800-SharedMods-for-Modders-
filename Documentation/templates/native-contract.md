# Native function, parameter and state audit worksheet

Use with the [native baseline](../reverse-engineering/baseline/README.md) and [feature audit](../foundations/vanilla-research.md). A filled worksheet is evidence for its stated scope, not automatic approval to call or patch native code. Temporary observations belong in ignored outputPath; promote reusable conclusions into the owning chapter.

## Identity and scope

- Feature/question, owning topic and explicit exclusions:
- Module name, complete SHA-256, storefront/build and extraction identity:
- Analysis tool/backend versions, extractor revision/hash and selected generation:
- Source identities/hashes, source locations and previous finding IDs:
- Proposed analyst name and origin (symbol / diagnostic / analyst inference):
- Entry RVA, containing unwind ranges, chained/split ranges and code hashes:
- Identity confidence / semantic confidence / ABI confidence (independent):
- Original raw evidence retained at:

## Function contract

| Item | Required observation |
| --- | --- |
| Inputs | Implicit object, hidden result pointer, ordinal, register/stack slot, native width/type and nullable/optional conditions. |
| Representation | Signedness, enum vs index vs GUID/OID, ID basis, coordinate/reference frame, clock/unit and sentinel values. |
| Ownership | Manager/pointer base, allocation owner, lifetime, thread, re-entry and invalidation events. |
| Transformations | Conversions, truncation, clamping, masking, scaling, normalization and defaults in execution order. |
| Results | Register return, hidden/out values, success/error discriminants and caller's interpretation. |
| Effects | Fields written/read, callbacks, deferred work, message submission, asset lookup and persistence. |
| Boundaries | Alternative/error/empty/fallback paths, all relevant callers and later consumers. |

## Parameter path

Create one row per relevant parameter or result. Preserve unknown columns rather than guessing.

| Origin/source | Entry and location | Native representation | Transformation/branch | Next consumer | Evidence/unknown |
| --- | --- | --- | --- | --- | --- |
| XML/default, Lua argument, message or state field | RVA + ordinal/register/stack offset | Type, width, signedness, domain, unit, basis | RVA, exact comparison and conversion | RVA + owning object/context | Source/hash, confidence, remaining gap |

## Field binding

- Stable field identity and competing/historical interpretations:
- Pointer origin and explicit equation to effective address:
- Offset, scalar width, array extent/stride, record size and alignment:
- Independent layout evidence (including second anchor where required):
- Upstream writer/initializer and downstream reader/normalizer/serializer:
- Meaning confidence separately from verified storage/read permission:
- Pointer validity, snapshot consistency, lifetime and access thread:
- Supported binary hash and rejected/unresolved layouts:

A displacement alone does not establish an object layout. A read-only process snapshot can mix tick phases. Schema names do not grant memory access. Unknown extent or origin remains unknown.

## Control and state flow

- Entry points and dispatch/context guards:
- Relevant direct and indirect callers/callees, call-site RVAs:
- Branch matrix including invalid, null, empty, rejected and fallback cases:
- State before, immediate write, later update/normalization and terminal state:
- Time source, scheduling, queued callbacks and cancellation/reset behavior:
- Save/session/participant transitions and serialization consumers:
- Multiplayer source, sender count, message identity/receiver and effective target:
- Closed paths and unresolved frontier (including static-analysis limits):

Call reachability does not prove parameter propagation. A state assignment does not prove successful completion. A condition result does not prove an object-list handoff. A message submission does not prove its effect.

## Diagnosis and validation

- Why the observation point sees all suspect states:
- Exact raw values retained and only proven safe-read bounds applied:
- Baseline/control cases and independent expected results:
- Initialization, first callback, errors and count-invariant markers:
- Instruction/data assertions and their actual results:
- Decompiler reconstruction versus independent instruction evidence:
- Runtime/save/reload/MP observations, each with original conditions:
- Not performed / unavailable / contradictions:

For hooks additionally retain target/overwrite spans, incoming control edges, relocated instructions, live registers/flags/SIMD, original-call count, ownership conflicts, transaction rollback and callback lifetime/quiescence. Disabling a feature is not proof that its executable hook can be safely unloaded.

## Outcome before an implementation

- Audit complete for the stated feature boundary, or the exact blocking unknown:
- Short user-facing summary: binary hash, functions/RVAs/confidence, parameter/state flow, branches and remaining uncertainty:
- Smallest change justified by this evidence, only after closure:
- Knowledge chapter/catalogue/coverage/discrepancy updates:

If later evidence exposes an omitted relevant path, reopen the audit before the next fix. Preserve prior evidence and explain the correction.
