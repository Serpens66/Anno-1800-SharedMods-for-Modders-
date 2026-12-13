# NativeModBase development instructions

These instructions apply to this directory and its descendants, including future native fix and observer modules.

- Before reviewing, planning or changing native code, read [native safety and release gates](../Documentation/reverse-engineering/native-safety.md) and the [native baseline](../Documentation/reverse-engineering/baseline/README.md). The safety chapter is the maintained checklist; do not copy it into a second handbook.
- Complete the existing feature-specific Vanilla audit before game-dependent decisions. A signature hit, simulation or historical dossier does not replace the target-build parameter/state/consumer audit.
- Preserve the exact executable identity gate and loaded-byte checks. Supporting another build requires its own audited profile; never relax the gate because signatures match.
- Use the existing hook library and review its pinned implementation and failure behavior. Do not introduce a handwritten trampoline, thread-suspension loop or memory writer without an explicit design review and user approval for a broad replacement.
- Keep the current API observational. Mutating arguments, skipping original calls or adding gameplay fixes requires an explicitly authorized feature and a separately documented native contract and API design.
- Every native change must address the applicable safety checklist and retain a review record of evidence, tests, unsupported cases and open gates. Mark a gate not applicable only with a reason; unavailable evidence is pending, never passed.
- Do not claim atomic installation, safe unload, save compatibility, multiplayer support or a completed fix from successful loading or model tests alone. Report the exact evidence tier and unresolved failure paths.
- Keep initialization completion distinct from initialization started, publish shared state with synchronization, and define the lifetime/reset of every cache or cooldown. Match every native field's width, signedness and layout; exercise padding in layout tests.
- Preserve existing encoding, CRLF, structure and useful comments. Keep build/research outputs under the configured ignored Documentation output directory. Do not install, commit or publish without authorization.
