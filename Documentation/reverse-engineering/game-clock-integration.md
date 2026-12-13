# Clock samples, frame interpolation and simulation steps

This static follow-up closes the numerical boundary left by the [pause/speed audit](simulation-clock.md): stored clock factors -> physical-time sample -> candidate frame delta -> accepted interpolation progress -> fixed-step decision/commit -> context-aware time query. It also distinguishes a second, direct GameClock speed-level API from PauseManager's state enum. It does not reconstruct every scheduler, world-update consumer, save serializer or multiplayer transport.

## Identity and evidence boundary

The current PC `Anno1800.exe` was independently hashed as SHA-256 `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`, matching the previously recorded build. All addresses below are RVAs. Analysis used pefile, Capstone, the existing raw index and targeted Rizin/Ghidra exports. The [new receipt](baseline/evidence/game-clock-integration-20261213.json) retains exact instruction/data anchors and source fingerprints. Descriptive names are analyst labels, except `rdgs::CGameClock::TryToStep`, which has a native diagnostic string.

Full selected timer/getter/decision/consumer routines and split-function fragments were read. For outer routine `0xE39C0`, the audited scope is its numerical sampling, state-decision call sites, accumulation and history writes; its other scheduling jobs and synchronization branches are outside semantic closure. `0x3DC1D0` and `0x3DC400` remain world-readiness/world-operation boundaries whose return values are observed here, rather than a complete audit of every subsystem they update. No live call, patch, debugger attachment, save reload or multiplayer session was run.

## Timer origin and units

Clock construction `0x720B00` initializes its timer subobject at clock `+8` through thunk `0x1F76CC0`. That thunk jumps to `0x72187E0`; treating the bytes after the thunk's jump as executed constructor code would be incorrect. The actual constructor calls the imported `QueryPerformanceFrequency` slot at `0x19A40880` and, on success, stores the 64-bit frequency at timer-subobject `+0x18`.

Reader `0x1F76D30` obtains a counter through the name-backed original import entry for `QueryPerformanceCounter`, converts the 64-bit counter and stored frequency to doubles, and divides them. Its high-bit conversion branches reconstruct unsigned 64-bit values rather than treating a sign-bit-set counter as a negative elapsed time. The result is a floating-point seconds sample on the normal Windows counter/frequency contract. API failure, frequency initialization failure and hardware/runtime timing behavior were not exercised.

Clock elapsed reads select either the timer's stored frozen sample when clock `+0x18` is set or a fresh seconds sample otherwise. They subtract clock `+8`, multiply by the checked double constant `1000.0` and use `cvttsd2si` to truncate to a signed 64-bit millisecond value. This supplies a code-level unit chain; the name "time" alone is not the evidence.

## From raw elapsed time to a frame candidate

The numerical sample stage in `0xE39C0` loads the clock global `0x62B6F68`. Two alternatives feed clock `+0x48`:

| Condition | Candidate computation |
| --- | --- |
| Clock DWORD `+0x90` is zero | Sample elapsed milliseconds; subtract previous absolute elapsed value `+0x40`; retain that raw signed64 delta at `+0x58`; convert delta to float32, multiply by float32 `+0x88` and independent float32 `+0x8C`; truncate the product to signed64. |
| Clock DWORD `+0x90` is nonzero | Unsigned integer division `1000 / value`; use the quotient as the candidate. This branch bypasses the normal sampling/scaling sequence. |

Consequently, a PauseManager write to factor `+0x88` is only one input. An independent multiplier `+0x8C`, integer truncation, the fixed-denominator branch, and later limiting can change observed progress. The constructor gives `+0x8C=1.0` and `+0x90=0`, but their complete writer/public-control lifecycle remains open. This audit does not name `+0x90` a user-visible FPS option merely from its arithmetic.

The sample stage appears before the inspected PauseManager commit call at `0xE404E` in this routine. A factor changed at that later call is not a recomputation of an already stored candidate. Other scheduling paths must still be inspected before asserting a universal one-frame latency.

## Candidate versus accepted interpolation progress

After the step-decision/consumer stages, the outer numerical block at `0xE4244` reads candidate `+0x48`. When fixed-denominator `+0x90` is zero, it:

1. Computes `nextBoundary = clock[+0x78] + 100` and remaining distance `nextBoundary - clock[+0x60]`.
2. Replaces a negative candidate with zero.
3. Limits a nonnegative candidate to the remaining distance with the inspected signed comparison.

It stores the accepted delta at `+0x50`, adds it to `+0x60`, increments DWORD frame counter `+0x70`, and writes the low32 delta into a ten-entry DWORD ring at `+0xA0` indexed by `+0xC8`. The index wraps after entry9. Fixed-denominator mode skips the normal nonnegative/boundary clamp.

These are different quantities: physical delta, scaled candidate, accepted interpolation delta, interpolation accumulator and committed simulation step time. The ring stores observed accepted deltas; no averaging or smoothing algorithm is proved simply by the existence of ten samples. Its full downstream statistical consumers remain open.

## TryToStep returns a decision code

`0x720EF0` returns an integer code consumed as EDX by `0x721230`. The outer call sites are `0xE4058` and `0xE4104`. A nonzero code schedules work, but the codes do not all advance simulation time.

| Code | Decision and consumer behavior inside this boundary |
| --- | --- |
| `0` | No selected step now; consumer returns immediately. Paths include an unmet interpolation boundary or real-time pacing condition. |
| `1` | Ordinary selected step. Consumer samples the real-time marker, invokes `0x3DC400`, and only on its true AL result adds100 to clock `+0x78` and increments `+0x80`. A selected step is not unconditional successful advancement. |
| `2` | Paused/service path. The PauseManager-current-state1/2 branch is paced by elapsed milliseconds and deadline `+0xD0`; another conditional path also returns2. Consumer sets the next real-time deadline, adds100 to `+0xD8`, performs the native world operation and updates pause compensation when enabled. It does not perform the ordinary `+0x78/+0x80` increment. |
| `3` | Separate paced branch whose consumer adds100 to real-time marker `+0xE0` and skips the ordinary world-operation branch. Its broader mode/ownership conditions remain described by their inspected native guards, not an invented public enum name. |

For ordinary decisions, `TryToStep` compares `+0x60 + +0x48` with `+0x78 + 100`. An unmet boundary sets byte `+0x84` and returns0. Its optional as-slow-as-possible control uses `+0x101` and countdown `+0x104`; a native readiness query can reset the countdown to3. These fields are additional gates, not alternate meanings of the speed factor.

The consumer's successful ordinary path can also increment an active context's `+0x508` time and `+0x510` count when that context has internal type4/5. A separate `+0xE8` counter increments on nonzero decisions unless the inspected manager flag `+0x250` blocks it. These stores have distinct bases and meanings; none should be merged into a universal tick counter.

## Pause compensation and the interpolation-time getter

Setter `0x7214D0` takes clock RCX and a byte pause value in DL. It returns when the value equals `+0x100`; entering pause writes the current elapsed millisecond value to both `+0xF0` and `+0xF8`. Leaving pause runs a separate notification/alignment path. The function is split across three unwind extents, which were read together.

On the code2 consumer path, let `elapsed` be the current physical elapsed milliseconds and `gap = elapsed - clock[+0xF8]`. If the clock pause switch is enabled, it adds `max(gap - 100, 0)` to `+0xF0` using signed comparisons, then replaces `+0xF8` with a fresh elapsed sample. This accounts for a paced allowance rather than simply freezing every clock field.

Getter `0x720DA0` takes clock RCX and an output pointer RDX. With `+0x100` clear, it returns clock `+0x60` through that output. With pause enabled, the inspected formula is:

    output = clock[+0x60] + elapsed - clock[+0xF0]
             - max(elapsed - clock[+0xF8] - 100, 0)

It returns the output pointer in RAX. The clamp and compensation are observable machine operations, not a claim that every possible input makes this value monotonic. Reset `0x721660` accepts a 32-bit counter in EDX and a 64-bit time in R8, resets selected accumulators/deltas, restores factor1.0 and aligns pause timestamps when required. Which save/session operations call that reset is not certified here.

## CorporationTime is a context-aware next-boundary query

The exact GameClock dispatcher is `0x16AED40`; alias `CorporationTime` has CRC32 `0x5500C923` and requires no expression arguments. Its query body reads the current TLS context at `+0x1580`:

- For a nonnull context satisfying `type == 7 || (type != 4 && type != 5)`, it reads that context's signed64 `+0x518`.
- Otherwise it returns the global clock's `+0x78 + 100`.

The standalone leaf getter `0x720E40` implements the same selection. Its companion `0x720EA0` selects context DWORD `+0x520` or clock `+0x80 + 1`. Both leaves lack ordinary unwind records and were read from actual entry to all local returns. The field relation shows next-boundary/next-index semantics for the fallback; it does not prove that context `+0x518` is initialized from context `+0x508` in every mode.

The Lua `GetCorporationTime` wrapper at `0x16AEB80` requires zero explicit arguments and pushes one integer-tagged result after its generated expression bridge. A context-dependent read cannot be substituted with arbitrary local clock `+0x60` just because both are times.

## Direct GameClock levels are not PauseManager states

The same dispatcher handles the native `SetGameSpeed` alias (CRC `0xF23E0AC3`), surfaced in the captured Lua registry as `SetSetGameSpeed`. It evaluates one expression argument, converts it to integer, clamps it to 0..5 and calls leaf `0x721580`. This call writes factor `+0x88`; it does not call the inspected PauseManager request/vote path or update pending/current/remembered PauseManager fields.

| Direct level | Inspected factor table value |
| --- | --- |
| `0` | `0.25` |
| `1` | `0.25` |
| `2` | Mutable slowdown value, initially `0.5` and initialized through the previously audited feature asset. |
| `3` | `1.0` |
| `4` | `2.0` |
| `5` | `5.0` |

The direct setter still clamps a selected factor to 0.1..5. Its classifier `0x721600` compares current factor with this table's thresholds; IncreaseGameSpeed/DecreaseGameSpeed classify then adjust that direct level. That is a different enum and route from PauseManager's internal normal0/pause1/second-pause2/fast3/fastest4/slow5 states. Passing the same integer through the two APIs can select different behavior.

In particular, direct level1 does not mean PauseManager paused state1. With equal inspected thresholds at direct levels0/1, classification need not invert the selected level uniquely. The mutable slowdown global can also change classification. No multiplayer synchronization or authority is established for this direct field-write route by its name.

The older source chapter mentions an alternate factor write at `0xF9D52D`. This follow-up does not identify that other dispatcher as the exact CGameClockTextSource interface solely because it writes the same global clock. The exact receiver/CRC association above is independently established from the captured binding wrapper, generated alias and dispatcher.

## Closed chains and remaining frontiers

Closed for this static boundary: factor/independent multiplier -> sampled raw milliseconds -> float32 candidate -> signed64 accepted interpolation delta -> 100 ms decision/commit counters -> fallback/context-aware getter; pause timestamps -> consumer compensation -> getter formula; direct speed-level argument -> level table -> factor write and level classification.

Still open: all producers of independent multiplier/fixed-denominator mode, complete world-step/scheduler effects, all context time initializers and `+0x508`/`+0x518` coupling, actual ring consumers/smoothing, save serialization, timer API failure behavior, all alternate replay/cheat writers, runtime/MP acceptance and safe live-memory/call contracts. Current relevant XML/default/template/asset fingerprints are retained, but this pass does not invent an authorable field for native-only counters or direct level enums.
