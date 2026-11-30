# X100T stock memory leases

*FujiMod by Jake, including `lib/record-memory`. X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, with the manager as emulated ARM. **A lease is temporary data memory. It says nothing about where code can live. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**

## Result

Stock's image-resource manager gives Halation its working memory on the emulated X100T. The collision with the film adapter is gone: Halation no longer uses any fixed working area, and it ran with the adapter on ETERNA, CLASSIC Neg., ASTIA, ACROS and MONOCHROME.

Jake's `record_memory.c` runs **unchanged**, from a private branch at `<private rev>`. Only small header shims and X100T addresses are new.

## Stock functions on X100T

Each routine has one match by normalized code against X70. Table addresses come from X100T's own code literals, and they differ from X70's.

| Role | X70 | X100T |
|---|---|---|
| Group lookup | `0x1164884` | `0x11607b0` |
| Canonical group | `0x1164970` | `0x116089c` |
| Registry append | `0x1165588` | `0x11614b4` |
| Descriptor release | `0x1165954` | `0x1161880` |
| Timed semaphore wait | `0x9c2890` | `0x9c6148` |
| Semaphore signal | `0x9c2928` | `0x9c61e0` (one of two matches, chosen by the same distance from the wait) |
| Nested critical enter, leave | `0x9c1300`, `0x9c13d8` | `0x9c4bb8`, `0x9c4c90` |
| Main groups | `0x13c4170` | `0x13aed24` |
| Extended groups | `0x13c6150` | `0x13b0d3c` |
| Selected set | `0x181d278` | `0x180f700` |
| Bitmaps, counts, records | set +`0x4`, +`0x98e`, +`0x22fc` | Same offsets; confirmed by the survey reading sensible data |

## What the survey shows

`reports/lease/survey1`, read only:

- 60 usable groups. Group `0x22` has 90 slots of 2,466,592 bytes, spanning `0x12857120`–`0x1fc0ca60`.
- During the pass, the registry holds three records: the plane `0x06a0e7c0`, a source at `0x1060c9c0`, and the JPEG output at `0x1f049ac0`. Stock holds 5 of group `0x22`'s slots.
- **At idle the registry has 0 records, yet live view is running.** So the registry does not list everything, and an empty record does not mean free.

So slot choice was tested, not assumed. `lease_sentinel.py` filled all 90 slots and watched a session. Slots 80 and 85 changed during capture, and slot 23 took 36 words in playback. The rest stayed untouched, including slots 0 and 1, the ones the lease uses. Groups `0x1d` and `0x21` sit beside the preview buffers and were avoided.

## The manager

`mod/x100t_fx_memory.c` over `record_memory.c`:

| Requirement | How |
|---|---|
| Verified stock mechanism | Stock semaphore, bitmap, registry and release |
| Capacity, alignment | `fx_memory_take` refuses what does not fit; cache-line aligned |
| No overlap | Stock's registry, plus the plane and JPEG output excluded by address |
| Lifetime | Acquired in begin before the first cache call; released after the last. Never held across a return to stock |
| Other users | CPU0 only; no DMA or core 1 access |
| Reuse | Stage marks rewind, so later stages reuse the space |
| Failure | Halation skipped; the image keeps earlier passes |
| Stock ownership | Bitmap and record count return to their earlier state |

It runs in begin, which is task context on the compression task (Inferred from Taylor's X70 notes). Acquisition never waits: stock's semaphore is polled with timeout 0.

## Tests

| Case | Result |
|---|---|
| Normal, Strong Halation | `0x12857120`, 2,466,592 bytes, 503,168 used. JPEG equal to the earlier fixed-scratch result |
| No eligible slot | Status 1, Halation skipped. JPEG equal to grain-only, `0160cc7b…` |
| Stale handle (injected) | Check -5, Halation skipped, lease still released. JPEG equal to the unprocessed plane, `1ea7bf10…` |
| Second lease held | Separate slot `0x12ab1440`, same image |
| Three shots | Three acquires, three releases |
| RAW+JPEG | One lease, one repeat |
| Film bracket | One lease per frame |
| Then auto power-off | Reached stock's supply-off normally |
| After every run | Group bitmap all clear, 0 records |

The "no slot" and "stale" cases are forced by test modes. The failures are simulated, while the paths that handle them are real stock and pass code.

## Verified, inferred, unknown

| Item | Level |
|---|---|
| Stock's reservation and release work under emulation, on stock's own tables | Verified under emulation |
| Stock waits for begin to return, so the lease cannot outlive the pass | Verified under emulation for these paths |
| Slots 0 and 1 are unused by unregistered stock code during capture | Inferred: emulated sessions only |
| Attributes: lease memory is ordinary RAM, cached at the low alias | Inferred, from the MPU table |
| Group `0x22`'s stock purpose | Unknown. Stock's allocator special-cases it |
| Behavior in movie, Wi-Fi or other group sets | Unknown. The reservation refuses a changed set, and is short-lived, but this was not run |
| Power loss during a lease | Not tested; RAM state is lost, and nothing is persisted |
| Real timing of a lease held for the pass | Unknown |

## Cache

The lease does not change attributes. Jake's API returns the uncached alias; the manager uses the low cached alias for speed, so all access in one pass uses one view. Order: acquire, stock whole-cache call, work, stock whole-cache call, DSB, release. No dirty line of the lease survives release.

## Memory use

| Item | Bytes | Where |
|---|---|---|
| Halation planes and rows | 503,168 | Lease |
| Halation tables | 36,168 | With the code |
| Color Chrome tables | About 50 KB | With the code |
| Grain tables and lanes | About 100 KB | With the code; static in Taylor's source |
| Code | About 80 KB | Scratch at `0x5a0000`. **Not a safe region** |

Tables stay with the code because they survive between shots and building them is costly. Moving grain's would need source changes. A lease also cannot help the code itself.
