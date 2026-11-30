# X100T film bracketing, Fn and Q

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. Emulator only.

**Film bracket capture milestone: met in the emulator.** One press of S2 through the original X100T firmware saves three frames using PROVIA, ETERNA and ASTIA, each with the right upload and FilmMode. This depends on two unmeasured models: the provisional charge bank and Jake's declared empty face result. A single shot with the adapter also depends on that result's latency (see below). Nothing here is verified on hardware, and rendering accuracy against X100VI is not claimed.

An earlier version of this report said no exposure started. That was wrong: the still engine runs for about 3.4 s. It also used X70 operation numbers (`0x117`, `0x135c`); X100T's are below.

## Cause of the stall

Continuous-class captures run face detection on the frame, and the frame cannot finish until it reports back.

| Step | Single | FILM BKT |
|---|---|---|
| S2 handler | `0x111f8c8` | `0x111fb98` |
| Request | `0x839 / 0x20e0001` | `0x839 / 0x2030001` |
| Processing class (`0x11a142c` request) | 0 | 1 |
| Flags at `0x15f4564+4` | `0x3ef` | `0x1ef` |
| Engine callback | op `0x108`, message `0x1357` | op `0x114`, message `0x1358` |
| Source of completion `0xd8` | Stage 9 | Operation `0xd7`, face detection |

- Bit 9 is cleared by design for class 1 (`record_current_compute_processing_flags`, inferred from X70 decomp). Stage 9 therefore never runs. I first chased that as the fault, but it is not.
- Bracket dispatches `0xd7`, whose start routine is `0x118c318`. The firmware writes `0xfff14004 = 1` at PC `0x146c1e4`.
- Operation `0x24` needs `0x1`, `0x14` and `0xd8`. The operation bitmap at the stall shows `0x1` and `0x14` complete and `0xd8` missing, so `0x24` is canceled, along with the chain behind it.
- After that write the bracket touches no detector, imaging, JPEG or card device, only housekeeping (`0xfff85000`, `0xfff55000`, `0xfffa0000`, `0xfff02000`).
- Jake's default detector model states that completion and IRQs are unmodeled.

Jake's X-E2 note reports the same symptom. The same cause there is likely but untested.

## Correction

No new model and no firmware change. Jake's emulator already has `face_result_profile='empty'`, used by Jake's own X70 walkthroughs. It declares an empty scene and completes through the result bank and IRQ47. Only the MMIO result words and the interrupt are supplied. Stock does the rest.

`two_boot.face_result_profile` selects it. It is off by default, so earlier runs are unchanged.

### Latency is unmeasured and it matters

**Corrected.** I first said the adapter narrows this race. That was wrong: the same failure happens with **no adapter**, depending on the timing of the release. The adapter only shifted the phase.

Jake's declared latency is 400,000 ticks (33 ms). The fork reads `X100T_FACE_RESULT_TICKS` so this could be swept (`reports/fork_face_latency_patch.py`, local only). Photos saved, by release phase (`reports/race/summary.json`):

| Ticks | Stock, 4 phases | Adapter |
|---|---|---|
| 400,000 (33 ms) | **2 of 4** | Lost a shot in earlier runs |
| 800,000 (67 ms) | **3 of 4** | Lost a shot in earlier runs |
| 1,200,000 (100 ms) | 4 of 4 | 2 of 2, plus 1 earlier |
| 2,400,000 (200 ms) | 4 of 4 | 4 of 4 |

Mechanism (Verified under emulation): a face result posts `0x3f51` ahead of the timeout at `0x1301410`, so event `0x6a` reaches `0x1252980`. That routine needs `1 <= byte [0x17c9890+0x62]`, and the byte is still 0 until the commit path at `0x1252394` runs. So the call does nothing, nothing retries it, and `0xd8` never arrives.

So stock requires the result after that commit. Whether real hardware always satisfies this is **Unknown**, but a camera that lost shots this way would be obvious, so the model is probably too fast (Inferred). The firmware is not changed and no check is bypassed.

**Status: not eliminated, but no longer arbitrary.** Runs use 200 ms, twice the lowest value that passed every phase tried. Only six phase cases were tried at 100 ms. The real fix is a measured latency, which needs hardware.

## Phase 1: stock baseline

No adapter, original media, declared result: three frames with FilmMode `0x0`, `0x200`, `0x120` (PROVIA, Velvia, ASTIA) and tag `0x1101` = 1, 2, 3.

## Phase 2: bracket structure

| Item | X100T | X70 |
|---|---|---|
| Settings | `0x195`, `0x196`, `0x197` | `0x19d`–`0x1a2` (six slots) |
| Conversion slots | `table + setting*4`: `0xb58bd4/8/dc` | Same rule |
| Tables | Three separate: `0xa843a8`, `0xa7e08c`, `0xa83678` | One shared |
| Setters | `0x90326c`, `0x9032dc`, `0x90334c` | One indexed, `0x8fe464` |
| Stored at | `0xca2704 + 0x684 / 0x688 / 0x68c` | `+0x698` array |

**Per-frame apply, observed.** The active film word is never overridden: `fsim` stays 0 in every sample, and the live shadow stays on the selected film. The still pass calls the film translator with context `0x1575c7c` and values 0, `0xe`, 1, running tone, chroma and bands once each. Live view then resumes with the selected film, so no separate restore step was seen. Readers `0x116e288` and `0x116e298` remain the likely source of those values; that link is inferred.

## Phase 4: added films

Slots `[0, 14, 1]`: PROVIA, ETERNA, ASTIA.

| Check | Result | Evidence |
|---|---|---|
| 1. Frames execute | **Pass** | Three still passes from one S2 |
| 2. Correct parameters | **Pass** | Frames decode pixel-identical to single shots of the same film (frame 3 to stock's frame 3) |
| 3. Uploads match | **Pass** | All 353 words: frame 1 = single PROVIA, frame 2 = single ETERNA, frame 3 = stock frame 3; all from PC `0x97e034` |
| 4. FilmMode | **Pass** | `0x0`, `0xf100`, `0x120` |
| 5. Playback | **Pass** | Stock opens all frames and returns to REC |
| 6. Names and counts | **Pass** | `DSCF0001`–`0003`, 4896×3264, hashes in `run.json` |
| 7. State afterward | **Pass** | `fsim` 0, slots unchanged |
| 8. Cold restart | **Pass** | `[0, 14, 1]` |
| 9. Single unchanged | **Pass** | `DSCF0004` is a plain frame, pixel-identical to a single PROVIA |

Check 1 counts development passes. I did not count sensor readouts, so "one exposure, three renderings" is expected but not shown. Check 3 compares each still upload with a single shot of that film. The still bank is not the same 85 words as the live shadow.

Tag `0x1424` is `0x1000` plus the FilmMode on stock frames, but stays `0x1000` on private films, as on a native single ETERNA. Its meaning is unknown.

## Phase 5: comparisons and failure cases

| Comparison | Result |
|---|---|
| Added vs no adapter, frames 1 and 3 | Pixel-identical; 6 metadata bytes differ |
| No adapter with stored 14 | Frame 2 falls back to PROVIA, FilmMode `0x0`: truthful |

| Case | Result |
|---|---|
| 1 MiB free | Stock warns no space, no frames, stays in REC |
| 16 MiB free | No frames, though frames here are about 1 MB. Stock uses its own estimate |
| 40 MiB free | Three frames |
| Write-protected card | Stock's protected-card warning, no frames |
| Half press released | No frames |
| DISP/BACK during save | Sequence still completes, three frames |

Virtual cards are valid FAT32 media with a filler file, and stock measures the space itself. Power loss mid-sequence was not tested. `reports/pytest-bracket.log` has the test output.

## Phase 6: Fn and Q

**Fn: works.** Stock Fn3 is film simulation on the selector's LEFT key. `LEFT`, six `UP`, `OK` selects ETERNA.

**Q: works under emulation with a provisional dial.** X100T's catalog has no dial wiring. Following Jake's X-E2 method (`firmwares/xe2-411/bindings.md` (private source), `emulator/testbed/body_keys.py`), `src/x100t_dev/dial_probe.py` declares an encoder on GPIO 3.8/3.9 as a local overlay. It adds an input device only, and changes no stock code or RAM. Stock answered: the film tile stepped natively, and a Q selection of ETERNA gave `fsim` 14, FilmMode `0xf100` and ETERNA's exact patch values.

Rows `0x2b` and `0x2c` at `0xb66aa0` are the same event numbers as X-E2's CMD_LEFT and CMD_RIGHT (Verified statically). GPIO 3.9 and the direction are supported by stock's response, not by a firmware table or a camera. One emulated detent moves two rows, so X100T's edges per detent differ from X-E2's profile or the model does; odd rows are not reachable with whole detents yet.

## Film editor contracts

`reports/qfn/editor-contracts.json`. Located does not mean verified, and some `lib/resources` entries are expressions, so these counts are approximate.

| Library | Sites | Located | Unlocated |
|---|---|---|---|
| `lib/menu` | 19 | 12 | 7 |
| `lib/resources` | 19 | 13 | 6 |
| `lib/films` | 29 | 15 | 14 |

Still to establish: menu descriptors, text and icon catalog, card films, live preview and recipe refresh.

## Remaining blockers

| Blocker | What would unblock it |
|---|---|
| True face detector latency | A hardware measurement |
| Q dial | Provisional; confirm pins, sign and steps per detent on hardware |
