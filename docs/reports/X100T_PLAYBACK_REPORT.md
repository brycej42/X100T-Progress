# X100T native playback

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. Emulator only. **Milestone met:** photos using all six added films open through the native X100T playback interface, metadata handling is verified, and the 11 stock films are unaffected. Playback depends on the provisional charge bank in the local fork. Photographic accuracy is not claimed.

## Phase 1: stock playback

Unmodified board, stock JPEG on the virtual card, no adapter:

| Profile | First result |
|---|---|
| Stock native build | Refused: `write4 at 0xfff85050`, PC `0x94ab00`, value 9, UI already 4 |
| Mode 9 admitted only | Refused: `0xfff85044`, PC `0x94abc0`, value `0x14` |
| Provisional charge bank | Playback opens |

**Cause, from the stack at the refusal, not assumed:**

`0x1cf4fdc` … `0x1cca128` (playback overlay) → `0x96087c` → `0x960f78` → `0x960e1c` → `0x960a50`

`0x960a1c` reads device 8, register 2, high nibble. Device 8 is the USB charge controller. `0xfff85050` is the bus 1 mode register, set to 9 because that device's polarity is 1. The write happens because the playback screen asks for supply status. Inferred: this feeds the battery icon, since values at these registers change only that icon.

**Path observed:** `K_PLAY` → UI 4, with these devices accessed (125,601 MMIO accesses): SD/storage `0xfff50000`, JPEG decoder `0xfff63000` (160), display `0xfff6e000`, and bus 1 at `0xfff85000`. The stock event dispatcher and decode routines were not traced instruction by instruction; the evidence here is the stack, UI mode and device accesses.

**X70 control:** Jake's record `firmware/x70/1.10/progress/stock/playback-picture.json` is a pass. My own rerun stopped at the guide's screenshot gate after recording a picture, before playback, probably because of my screen-label stub. So the control is recorded, not reproduced here.

No new model was needed. The existing provisional bank is the correction.

## Phase 2: added films

| Check | Result |
|---|---|
| 1. File valid | All 17 decode at 4896×3264 |
| 2. Stock interface opens it | All six added and 11 stock |
| 3. Display matches JPEG | Patch error under 1 level of 255 on frames showing the full image (typically 0.04–0.3) |
| 4. Private metadata safe | No crash, refusal or bad screen |
| 5. Return to REC | Film unchanged; 19 after the shoot run, 14 after cold start with adapter |
| 6. Stock films | Screens identical with and without adapter; earlier regressions still pass |

"Matches" compares displayed patch means with JPEG patch means. It does not compare every pixel, and it says nothing about X100VI accuracy. Jake's `decoded_display` provenance tool was not used.

## Phase 3: metadata

MakerNote tag `0x1401` (FilmMode), type SHORT, count 1:

| Film | Value |
|---|---|
| PROVIA / Velvia / ASTIA | `0x0` / `0x200` / `0x120` |
| Classic Chrome / PRO Neg. Std / PRO Neg. Hi | `0x600` / `0x500` / `0x501` |
| Monochrome and Sepia | Tag omitted; `0x1003` carries it instead |
| Added films 14–19 | `0xf100`–`0xf105` |

- Added photos have 46 MakerNote tags, as PROVIA does. Compared with PROVIA, only `0x1401` differs, plus `0x1301` on one photo, a tag stock also varies between shots.
- Private values collide with no stock value. No stock identifier is reused.
- **Display:** stock shows the right icon for all 11 stock films and a **blank** FILM tile for private values. It does not show a wrong film.
- **Fallback photo:** with no adapter, stored 15 produces FilmMode `0x0`, truthful because the image really was processed as PROVIA.
- **Unknown stock selector values:** X100T's selector `0x11c4e70` returns 0 for values outside its table, so the adapter supplies the private value itself.

**Cold start with preserved NAND and card:** with and without the adapter, every screen for all 17 photos is byte-identical. Playback does not use the adapter.

## Phase 4: borrowed charge controller

Status: **provisional and isolated.** It lives only in `.tools/x100t-dev/fork`, is selected by `fork_env.sh`, and uses X70's unmeasured zero defaults.

| Flow | Traffic to address 10 |
|---|---|
| Playback | Reads of registers 2 (three times), 5 and `0x13` |
| Shutdown | Read register `0x0c`, then write it with bit 4 set |

Sensitivity runs with deliberately arbitrary values, not hardware claims:

| Values | Playback | Shutdown | Effect |
|---|---|---|---|
| Zeros | Opens | Completes | Baseline |
| Reg 2 = `0xf0` | Opens | Completes | Stock **writes a charge configuration** (prefixes 7, `0x10`) and `0x0c` becomes `0xf4` |
| Reg 2 = 7, reg `0x13` = 1 | Opens | Completes | **Battery icon only** (pixels 645–674, 453–466) |
| Reg `0x0c` = `0xff`, reg 5 = `0xff` | Opens | Completes | Written value follows |

What our tests depend on: the chip must respond, and reads must return. Playback and shutdown passed with every value set tried. Exact screen comparisons do depend on the values, because the battery icon follows them. Zero also keeps stock off the path that writes a charge configuration; inferred, that is the no-charging state. Four value sets is a small sample, not proof of independence.

**Needed to retire this model:** real X100T register reads, or a body-specific declaration in Jake's catalog.

## Phase 5

`tests/test_playback.py`, plus all earlier tests.

## Unresolved

1. X70 control not reproduced locally.
2. Instruction-level trace of the decode path.
3. Charge chip values and identity.
4. Whether other tools would misread private FilmMode values (`0xf1xx` is ours, not Fuji's).
5. Added film icons and names on the info page: blank by stock design for unknown values.

## Next milestone

See `X100T_NEXT_MILESTONE.md`.
