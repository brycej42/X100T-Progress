# X100T milestone 14: overlay and loadable-module lifetimes

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static load map (`firmware/x100t/1.11/sd-boot.json`) plus prior emulated guard traces. Data `reports/m14_overlay_occupancy.json`. **No camera.** Addresses: runtime CPU addresses.

## What is actually an overlay (VERIFIED IN ORIGINAL X100T FIRMWARE)

A copy into RAM is not enough to call a structure an overlay. The load map marks unit 6 `overlay-arena` and lists three **overlay banks** with semaphores and table offsets — those are the dynamically managed modules. Units 2–5 are `resident`/`resident-module` (loaded once, not swapped).

| Bank | Address | End | Size | Semaphore | Table offset | Overlaps candidate? |
|---|---|---|---|---|---|---|
| 0 | `0x1980000` | `0x1c92400` | `0x312400` | 72 | 432 | No |
| 2 | `0x1ca0000` | `0x1cbd360` | `0x1d360` | 74 | 456 | No |
| 3 | `0x1cc0000` | `0x1f3a1e0` | `0x27a1e0` | 75 | 480 | No |

Arena extent `0x1980000`–`0x1f40000`. **The candidate `0x4d0000`–`0x640000` is not in the arena and overlaps no bank.**

## Guard routines, re-examined (VERIFIED IN ORIGINAL X100T FIRMWARE)

The milestone 10/13 interpretation of `0x8a0700`/`0x8a0724` as MPU overlay guards is **supported** by current cross-reference: the caller `0x9dc8ec` builds a subregion mask from an address range, `0x9dc8fc` clears regions 5–7, and guard arguments at `0xdcd8d0` cover the arena ranges (`0x1ca0000` size `0x2a0000`, then `0x1cc0000` size `0x280000`, then `0x1f40000` size 0 at REC). So stock traps access to an arena range while its bank loads, then releases the guard as the bank finishes. The old interpretation is retained because the evidence still fits; it is not assumed.

## Temporal occupancy matrix

| Mode | Arena occupancy | Candidate touched? | Grade |
|---|---|---|---|
| Boot | banks 2/3 load then release; guards active | No | VERIFIED IN EMULATION |
| REC idle | arena resident, guard size 0 | No | VERIFIED IN EMULATION |
| Menu | modeled | No | VERIFIED IN EMULATION |
| Film selection | modeled | No | VERIFIED IN EMULATION |
| Still capture | modeled shot only | No (modeled) | VERIFIED IN EMULATION (partial) |
| RAW path | not represented | UNKNOWN | UNKNOWN |
| Playback | modeled | No | VERIFIED IN EMULATION |
| SD operations | SDHCI modeled | No | VERIFIED IN EMULATION |
| Service / FF80 code | not run | UNKNOWN | UNKNOWN |
| Power management / shutdown | modeled power-off | No | VERIFIED IN EMULATION (partial) |
| Updater / recovery | not modeled | **UNKNOWN** | UNKNOWN |

Modes that cannot be emulated keep **UNKNOWN** occupancy; static evidence does not close them.

## Negative controls (host-only, `reports/m14_initialization_map.py --self-test` family)

- Mis-sizing a bank so it would overlap the candidate is caught by the overlap check (boundary and oversized-length controls pass).
- Swapping an overlay's source/destination interpretation is contradicted by the load-map `address`/`source.dat_offset` fields and the guard-arg ranges.
- An intentionally incomplete bank inventory is detectable because the load map enumerates all three banks with their semaphores.

## Conclusion

No overlay or loadable module occupies, loads into, or sources memory from the candidate in any analyzed main-firmware path. Updater/recovery and RAW modes are UNKNOWN. This is a negative observation; the candidate stays **UNKNOWN PHYSICAL SAFETY**.
