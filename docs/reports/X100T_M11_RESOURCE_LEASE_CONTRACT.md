# X100T milestone 11: resource lease contract

*Jake Teton-Landis's `lib/record-memory`, used unchanged. X100T research and development by Bryce Joles.*

2026-11-10. Builds on `X100T_MEMORY_LEASE.md` (2026-11-05). A lease is data memory only. **NO SAFE REGION VERIFIED.**

## Mechanism

| Item | Value | Grade |
|---|---|---|
| Acquire | `x70_record_memory_reserve`, over stock's group lookup `0x11607b0`, canonical group `0x116089c`, registry append `0x11614b4` | Routines VERIFIED IN STOCK FIRMWARE by unique code match; behavior VERIFIED THROUGH EMULATION |
| Release | Descriptor release `0x1161880` | Same |
| Locking | Stock semaphore `0x9c6148`/`0x9c61e0`, polled with timeout 0; nested critical sections `0x9c4bb8`/`0x9c4c90` | Same |
| Group | `0x22`: 90 slots of 2,466,592 bytes, `0x12857120`–`0x1fc0ca60` | VERIFIED THROUGH EMULATION (survey) |
| Slots stock used in sessions | 5 during a pass; 80 and 85 changed in capture; 23 in playback | VERIFIED THROUGH EMULATION |
| Alignment | Cache line, 32 bytes, by `fx_memory_take` | Code |
| Memory type | Cached view; the uncached alias is masked off | Code |
| Failure | Reserve status returned; the effect is skipped; earlier passes stand | VERIFIED THROUGH EMULATION (lease modes 1–3 in `X100T_MEMORY_LEASE.md`) |
| Lifetime | Acquired in `begin` before the first cache call, released after the last; never held across a return to stock | Code |
| Contention model | The emulator models the registry and bitmap as stock code runs them; physical contention with unmodeled users is UNKNOWN | |

## What the contract allows

| Use | Allowed? |
|---|---|
| Per-pass scratch (`canvas`, `lanes`, Halation planes) | Yes: same lifetime as the existing Halation use |
| A cache that survives between shots | **No**: a lease ends with its pass. Keeping one would hold a stock slot across stock's own allocations, which nothing here verifies |
| Code | Never |
| DMA-visible buffers | Not used; no contract |

So a cache can live in a lease only if it is rebuilt on every pass. That moves its bytes out of the image but adds the rebuild cost to every shot; the cost was not measured.

## Not established

- Behavior when stock wants slot 0 or 1 during our pass on hardware.
- Interaction with RAW output and continuous shooting: not run.
- Whether physical memory timing changes anything the emulator hides.
