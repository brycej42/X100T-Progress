# X100T boot research

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Offline only. Evidence: `src/x100t_dev/boot_audit.py`, `reports/boot/loader-audit.json`, `firmware/x100t/1.11/sd-boot.json`, and earlier strict-boot runs. Nothing was built for a camera.

## Findings

| Topic | Finding | Grade |
|---|---|---|
| CPU | ARMv7, Cortex-R4F family | Inferred, from `firmware.json` |
| Protection | **MPU, not MMU.** Loader writes MPU region number, base, size and access. There are no page tables to reason about | Verified statically |
| Loader | 256 KiB, SHA-256 `90ecb72c…`, raw in the update at offset `0x4025c` after inversion | Verified |
| Reset vectors | `ldr pc` table at address 0 | Verified statically |
| First code | Entry 0, branch `0x1850` (6224) | Located by Jake's tool |
| CP15 setup | `0x18c4`, then `0x1a58`–`0x1a90`: SCTLR, cache invalidate, MPU. Repeated at `0x118c4`–`0x11a90` | Verified statically |
| Kernels | `0x40000` entry `0x40020`, `0xd0000` entry `0xd0020` | Located |
| Application entries | `0x9413dc` (9704412) and `0x10c1f08` (17571592) | Located |
| Stock boot in emulator | Reaches REC, UI 3 / system 1, strict | Verified under emulation, with borrowed models |
| Boot ROM | No X100T ROM capture. ROM state on entry is unmeasured | **Unknown** |
| Secondary core release | Left to the stock loader; hardware unmodeled | **Unknown** |
| BSS clearing | Unit `bss` fields are 0 in the load map, so clearing happens elsewhere | Inferred; location Unknown |
| Runtime allocation | dlmalloc-style heap, see `X100T_MEMORY_SAFETY.md` | Located; matched to X70 by code |
| Overlays | Unit 6 is an overlay arena at `0x1980000`. Unload and swap behavior not traced | Partly located |
| Cache and DMA | Uncached alias `+0x40000000` is used: the developed plane is `0x46a0e7c0` to devices and `0x6a0e7c0` to warp | Verified under emulation for that plane |

## MPU regions

The loader's table (`reports/boot/mpu-regions.json`), decoded statically from calls to `0x1a7c`.

| Region | Base | Size | Access word | Meaning |
|---|---|---|---|---|
| 0 | `0x0` | 1 GiB | `0x303` | Read-write, executable, cacheable |
| 1 | `0x40000000` | 1 GiB | `0x30c` | Read-write, non-cacheable alias |
| 2 | `0x80000000` | 2 GiB | `0x305` | Read-write, other memory type |
| 3 | `0xfff00000` | Not confirmed | `0x30c` | Device window. My static size decode gave 4 KiB, which looks wrong |
| 4 | `0xffff0000` | 64 KiB | `0x303` | High memory |

These are Verified as the loader's values, but **not** as the final map. Stock also writes the MPU at runtime:

- `0x8a0700` sets a region with access word 3 and a subregion mask. `0x8a0724` clears a region.
- Their caller at `0x9dc8ec` builds the subregion mask from an address range. `0x9dc8fc` clears regions 5, 6 and 7 when given zero.
- Access word 3 has no access bits set, so these look like no-access windows (Inferred).
- The same setup installs abort handlers: vectors `0x2c` and `0x30` read `0x8a073c` and `0x8a07f0` on a booted board (Verified under emulation).

**Purpose: demand loading of overlays (Inferred, strong).** Guard arguments live at `0xdcd8d0`. During boot they read `0x1ca0000` size `0x2a0000`, then `0x1cc0000` size `0x280000`, then `0x1f40000` size 0, which is the end of the overlay arena (`reports/boot/guard1/guard.json`, Verified under emulation). X70's `flashloader_address_is_loaded` and `flashloader_wait_for_address` wait for a section when an address is not yet loaded. So stock appears to trap access to overlay ranges still loading, then release the guard as sections finish. At REC the size is 0.

Consequence: code placed in or near the arena, or anything that reads it early, can meet these aborts.

## Load map

| Unit | X100T address | X100T size | X70 address | X70 size | Role |
|---|---|---|---|---|---|
| 0 | `0x40000` | `0xdba0` | Same | Same | Kernel |
| 1 | `0xd0000` | `0xdb80` | Same | Same | Kernel |
| 2 | `0x130000` | `0x393a98` | Same | `0x2423e4` | Resident module |
| 3 | `0x640000` | `0x80e54` | Same | `0x84294` | Resident |
| 4 | `0x8a0400` | `0x33e148` | Same | `0x340588` | Resident |
| 5 | `0xf52b00` | `0x5d3660` | `0xf586a0` | `0x5bbac0` | Resident |
| 6 | `0x1980000` | Overlay arena | `0x19a0000` | Overlay arena | Overlay |
| 7 | None | | None | | Payload with no RAM destination |

## X70 compared

**Shared (Verified statically):** kernel addresses and sizes, vector form, the CP15 sequence and offsets, MPU use.

**Different (Verified statically):** loader bytes differ in 5,351 of 262,144 positions, application entries differ, units 2 to 6 differ in size or address.

So X70's boot mechanism looks structurally close, but no X70 address can be reused without checking. Shared EXR II family proves nothing on its own.

## Qualification

Jake's tool marks X100T SD boot as **not accepted**, with four stated gaps: storage is not redirected, flash-free emulator equivalence has not passed, blank storage boot is not established, and section payloads without a RAM destination have no transport. X70's own entry is also marked unaccepted by that same field, so this field is a build gate and not a statement about X70 hardware results.

## Next

1. Confirm the abort path by tracing a real guard hit under emulation.
2. Trace BSS clearing and the runtime allocator under emulation.
3. Trace overlay load and unload.
