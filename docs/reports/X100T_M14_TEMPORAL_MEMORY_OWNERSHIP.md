# X100T milestone 14: temporal memory ownership

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Merges Phases B–F into one database. Data `reports/m14_memory_timeline.json`. Method: INTERVAL × TIME × OWNER × ACCESS MECHANISM × EVIDENCE. **No flat address map substituted. Addresses are runtime CPU addresses; MMIO rows are device space. No camera.**

## Interval ownership (14 intervals)

| Interval | Owner | CPU | DMA | Overlay | MPU / cache | Emulator coverage | Grade |
|---|---|---|---|---|---|---|---|
| `0x0`–`0x40000` | loader + vectors | R/E | none known | — | region 0 `0x303` (XN clear) | partial (loader not in units) | VERIFIED IN FIRMWARE |
| `0x40000`–`0xde520` | kernels | R/E | none | — | region 0 | yes | VERIFIED |
| `0x130000`–`0x4c3a98` | resident unit 2 | R/W/E | none | — | — | yes | VERIFIED |
| **`0x4d0000`–`0x640000`** | **UNCLAIMED (candidate; mod region)** | none by stock; mod R/W/E | **POSSIBLE (NAND caller-supplied)**; SD/imaging UNKNOWN | none | no stock XN; hardware UNKNOWN; **no cache model** | sentinels clean (modeled modes) | **UNKNOWN PHYSICAL SAFETY** |
| `0x640000`–`0x6c0e54` | resident unit 3 | R/W/E | — | — | — | yes | VERIFIED |
| `0x7c0000`–`0x840000` | language fonts (zh-TW) | R/W | UNKNOWN | — | — | written in zh-TW | **REJECTED** |
| `0x8a0400`–`0xbde520` | resident unit 4; NAND state table `0xc9fe58` | R/W/E | — | — | — | yes | VERIFIED |
| `0xbde520`–`0xf52b00` | startup zero region / heap | R/W | — | — | — | yes | VERIFIED / UPSTREAM |
| `0xf52b00`–`0x1526160` | resident unit 5 | R/W/E | — | — | — | yes | VERIFIED |
| `0x152e2e0`–`0x1977800` | startup zero region | W | — | — | — | — | UPSTREAM SOURCE FACT |
| `0x1980000`–`0x1f40000` | overlay arena (banks 0,2,3; guards 5–7) | R/E demand | NAND load | yes | guarded | yes | VERIFIED |
| `0x039c4000`–`0x1ff4aa60` | resource manager / lease (`0x180f700`) | R/W | imaging likely | — | cacheable | lease modeled | VERIFIED / EMULATION |
| `0x40000000`+ | uncached RAM alias (region 1 `0x30c`) | device view | device buffers | — | non-cacheable | — | VERIFIED (region) |
| `0xfff00000`+ | MMIO (NAND `0xfff52000`, DRAM `0xfff99000`, clock `0xfff88000`) | device | — | — | device | — | VERIFIED |

## Adversarial review of `0x4d0000`–`0x640000`

| Adversarial question | Answer |
|---|---|
| What evidence says it is unused? | No stock clear/copy loop into it (Phase B); no constructed pointer into it (Phase B); no allocator reaches it (Phase C); no overlay occupies or sources it (Phase D); no modeled-device write (sentinels). |
| What could falsify that? | A runtime-derived (register-computed, not movw/movt) destination into it; a caller-supplied NAND buffer placed in it; an unmodeled DMA master; service/updater/RAW modes; early boot before install. |
| Which hardware masters remain unknown? | SD DMA, JPEG/imaging DMA, sensor readout, display scanout, USB bulk. |
| Which periods are invisible for lack of an X100T ROM? | Everything before the loader's first instruction. |
| Which operating modes are untested? | Service/FF80 on hardware, updater/recovery, RAW, movie, Wi-Fi/USB. |
| What cache behavior is unmodeled? | All of it — the emulator has no physical cache. |

**Verdict: NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS.** Not SAFE. The verdict is one of the four allowed values (REJECTED / CONFLICT OBSERVED / NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS / UNKNOWN PHYSICAL SAFETY); SAFE is not used.

`0x7c0000`–`0x840000` remains **REJECTED** (Traditional Chinese font storage); no new evidence overturns the prior reason.
