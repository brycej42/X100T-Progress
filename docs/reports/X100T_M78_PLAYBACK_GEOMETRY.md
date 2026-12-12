# X100T M78 — playback operations after non-3:2 FINE+RAW (Track C, §20-§21; a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only, build 4.

## 1. Result

* **No damage.** On an L 65:24 FINE+RAW frame (JPEG 4896×1808), stock refuses all three operations cleanly:
  * RAW CONVERSION is greyed and skipped by the cursor;
  * RESIZE answers CANNOT EXECUTE;
  * CROP returns to playback.

  Nothing was written and no file changed.
* **3:2 works:** on the same scene in 3:2, RESIZE and CROP complete and write new JPEGs, and RAW CONVERSION completes.
* **No fix made.** The refusal is stock's decision on a size it does not know. The smallest cause was not located, and patching stock's playback edit tables would be new behavior (§21).
* **New emulator finding:** several refusal paths end in a supply-off (§4).

## 2. Operations actually performed

Scene `m75-geometry`. FINE+RAW (`m75.quality(2)`). Card `FXSETS` aspect 1 (65:24) or 0 (3:2). Keys from playback: MENU/OK, then the rows as each frame's menu opens.

| Run | Frame | Keys after PLAYBACK MENU | Screens | Card after |
|---|---|---|---|---|
| m78-c-conv-32 | 3:2 | RAW CONVERSION, M72 conversion keys | conversion completes | `DSCF0002.JPG` 4896×3264 added |
| m78-c2-resize-32 | 3:2 | RESIZE, OK (list opens on S), OK, YES | RESIZE OK? → done (S) | `DSCF0002.JPG` **2496×1664** (748,623 B) added |
| m78-c2-crop-32 | 3:2 | CROP, OK, command dial ×3 (zoom), OK, YES | CROP with box → done | `DSCF0002.JPG` **3456×2304** (1,214,821 B) added |
| m78-c2-conv-6524 | 65:24 | menu opens on **ERASE** (RAW CONVERSION greyed); UP | UP wraps to page 3 WIRELESS COMMUNICATION: RAW CONVERSION cannot be selected | unchanged |
| m78-c2-resize-6524 | 65:24 | RESIZE (ERASE + 2), OK, OK (list opens on S) | **CANNOT EXECUTE** | unchanged, then supply-off |
| m78-c2-crop-6524 | 65:24 | CROP (ERASE + 1), OK | returns to playback without the CROP screen | unchanged, then supply-off after dial and OK |

**First attempt** (`m78-c-*`, kept as evidence): my key counts assumed the 3:2 menu, which opens on RAW CONVERSION. On 65:24, the same counts landed on PROTECT and ERASE. On 3:2, CROP without zoom showed a greyed YES. The corrected runs above replace them.

**JPEG shas:**

| Frame | File | sha256 prefix |
|---|---|---|
| 3:2 source | `DSCF0001.JPG` | `6bb3502b1fed` |
| 65:24 source | `DSCF0001.JPG` | `22b750443cd0` |
| 3:2 RESIZE | `DSCF0002.JPG` | `3f89984a23c3` |
| 3:2 CROP | `DSCF0002.JPG` | `45b2cb3cc1bb` |

The RAF of both frames is stock geometry (`e8d59a251325`, 33,330,176 B), as M75 found.

## 3. Cause (§21)

* **Hypothesis (not located):** stock's playback classifies the displayed JPEG by its pixel size. 4896×1808 is not a size it writes, so its edit functions treat the frame as not editable. RAW CONVERSION follows the JPEG of a FINE+RAW pair, so it is greyed although the RAF is stock geometry.
* **Static location:** where playback decides this was not located in M78.
* **Workaround with present behavior:** shoot RAW only. M75 `m75-q2-raw-6524` shows a RAW-only 65:24 shot writes a stock RAF. RAW CONVERSION of such an RAF was not exercised in M78.
* **Rejected fix:** changing our JPEG to a stock size would undo the aspect feature.

## 4. Supply-off after refusals (new, blocker candidate B-20)

Three runs end with `NativeError: supply off: power hold FFF88084 bit 0 released for 100000 ticks`:

* `m78-c2-resize-6524`: after CANNOT EXECUTE;
* `m78-c2-crop-6524`: OK in playback zoom;
* `m78-c-crop-32`: OK on a greyed YES.

This is the same signature as PC AUTO SAVE (X100T_M78_PC_AUTO_SAVE.md). Whether the camera powers off there is unknown: it is emulator evidence only, and the cause may be an unmodeled power-cycle path. It is recorded as B-20, open.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
