# X100T cache strategy

*FujiMod by Jake. Grain, Color Chrome and Halation by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence: static reads of stock X100T 1.11, stock calls logged under emulation, and a host cache model. **No cache behavior was measured.** The emulator has no cache; it executes stock's cache calls and does nothing else. **PHYSICAL TESTING NOT READY.**

## Correction

I earlier wrote that stock X100T has no set/way code. **That was wrong.** My scan matched only unconditional instructions, and stock's set/way operations are conditional: `mcreq` at `0x8a064c` (DCCISW) and `0x8a0654` (DCCSW). A second copy sits in the kernel unit.

## Decision

Process the plane through its cached low alias, and call **stock's own whole-cache clean+invalidate** at `0x42634` with `(0, 0)` before and after the effects, followed by DSB. This is `--cache 2` in `still_effects.py`.

- It is the call stock itself makes before starting DMA, including the JPEG encoder.
- It uses the camera's own routine, so nothing of X70's is assumed.
- Its cost does not grow with the plane.
- All effects use one view between the two calls, so a stage never needs maintenance of its own.

All three modes give the same JPEG under emulation, as they must with no cache model. That equality proves nothing about caches. It only shows the code paths run and leave pixels alone.

## Cache and memory facts

| Fact | Evidence | Level |
|---|---|---|
| Stock's routine `0x42660` handles clean+invalidate, clean, invalidate and I-cache, by range or whole cache | Disassembly | Verified statically |
| Entries `0x4262c` I-cache, `0x42634` clean+invalidate, `0x4263c` clean, `0x42644` invalidate. Address or size 0 means whole cache | Disassembly | Verified statically |
| 32-byte lines are assumed by stock: `bic r0, #0x1f`, `add r0, #0x20` | Disassembly | Verified statically |
| Whole clean+invalidate and whole clean use set/way, walking CLIDR levels and reading CCSIDR | Disassembly | Verified statically |
| Whole invalidate is the Cortex-R4 op `c15, c5, 0`, which discards dirty data | Disassembly | Verified statically. **Never use it here** |
| The `0x8a0520` copy has no callers; the kernel copy has about 60 call sites | Branch scan | Verified statically |
| Routine bytes match X70's at `0x8a04c0`–`0x8a0700` | Byte compare | Verified. Not proof of equal hardware |
| Stock's routine ends without DSB | Disassembly | Verified statically |
| Region 0 `0x0`, access `0x303`, write-back cacheable; region 1 `0x40000000`, `0x30c`, non-cacheable shared | Loader table; attribute decode is Jake's note, X70 | Table verified; decode Inferred for X100T |
| Cache size, ways, CLIDR, whether an outer cache exists | Emulator returns 0 for CCSIDR | **Unknown** |
| SCTLR on X100T | X70 measured `0x1005`; X100T loader sets the same bits | Measured on X70 only |
| Emulated identity at the pass | MPIDR `0xc0000000` | Emulated only |

## What stock does at the seam

Every cache call was logged through a shot (`reports/cache/trace3`). Callers are named through unique X70 code matches, so names are Inferred.

```
... whole clean+invalidate   hw_fff020_start_channel_transfer
start   (primary)
begin   (primary)            <- passes run here
submit
whole clean+invalidate       sequence_warp_start
whole clean+invalidate       channel8_submit_request
complete
```

- **Stock already publishes CPU writes before the encoder reads.** Two whole clean+invalidate calls sit between the pass and the encoder, in the same synchronous chain as begin.
- Stock also runs whole-cache maintenance before storage, SD, NAND and image DMA. Range calls never touch the plane: the largest is 14,656 bytes, in control structures.
- Stock gives the encoder the uncached alias, and does no range maintenance of the plane. No cached CPU access to the plane was seen, though that was not traced directly.
- A whole-cache call precedes begin, so stale plane lines are unlikely when the pass starts. Our first call removes that doubt at no real cost.

So the required order is already mostly there:

| Requirement | Who provides it |
|---|---|
| Plane finished by DMA before CPU reads | Stock: begin follows development; plane hash does not change after begin (emulated) |
| No stale cached copy of the plane | Our first call |
| CPU writes reach DRAM before the encoder | Our second call and DSB; stock's two calls follow |
| Encoder not started during the pass | Stock: begin returns first |
| Retries re-read the same plane | Stock; the pass does not run again |

## Comparison with Taylor's approach

| | Taylor's set/way | Stock's entry | Per-line | Uncached alias |
|---|---|---|---|---|
| Runs on X100T's code path | Own copy of the same loop | Stock's | Stock's | No maintenance |
| Level walk | L1 only | Every CLIDR level | n/a | n/a |
| DSB | Yes | Must be added | Must be added | Not needed for the data |
| Operations | Fixed | Fixed | About 1 M each way | None |
| Risk | Assumes L1 only | Whole-cache cost per call unknown | Edge lines; RAW+JPEG's plane starts mid-line | Slow: every access goes to DRAM |

Taylor's routine would work if L1 is the only level. Stock's routine needs no such assumption, so it is the choice.

## Model tests

`src/x100t_dev/cache_model.py` models a write-back L1 beside non-coherent DMA. `tests/test_cache_model.py` covers repeated shots, dirty lines, stale reads, planes larger than the cache, and four deliberately broken orders.

Findings from the model:

- Clean-only and invalidate-only both fail. The orders in the decision pass.
- Mixing cached and uncached views inside one shot corrupts pixels unless a clean sits between them. So effects share one view.
- RAW+JPEG's plane starts 16 bytes into a line. A plain invalidate can lose a neighbor's dirty data, so use clean+invalidate, never invalidate.
- A dirty line straddling the plane **before** DMA cannot be repaired by any maintenance. Only buffer ownership prevents it. That space is padding in stock's buffer (Inferred), and stock does not write it through the cached alias as far as traced.

What these tests cannot prove: real line size, ways, replacement, write-allocate policy, store buffers, speculative fetches, region attributes, DMA behavior, or that the chosen order is sufficient on hardware.

## Multiple effects

Order stays color, grain, halation, inside one maintenance pair. Results were reproduced after the change, with the same hashes: Strong Small, all color and grain together, ACROS with grain, three consecutive shots.

## Unresolved hardware limits

- Actual cache geometry, CLIDR and any outer cache on X100T.
- MPU attributes as the hardware applies them.
- Whole-cache call duration, and whether it is safe to issue here, on hardware. Stock issues the same call in nearby tasks.
- Core 1: its cache is untouched by these calls. A stale dirty line of the plane on core 1 would break any strategy. No evidence of one, and the pass is CPU0-only.
- The pass's core on hardware. Taylor's X70 notes say task `0x1b` runs on CPU0; not shown for X100T.
- Speed of the cached pass on hardware.
- Pass code written at runtime also needs I-cache handling on both cores, which is out of scope here: nothing is being installed on hardware.

## Leased memory

A stock lease does not change cache attributes or aliases. The manager uses the same low cached view as the plane, inside the same maintenance pair: acquire, whole-cache call, work, whole-cache call, DSB, release. So no dirty lease line outlives the lease. Every stage still uses one view. This is logic under emulation; hardware behavior stays unmeasured.
