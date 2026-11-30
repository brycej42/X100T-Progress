# X100T JPEG seam

*FujiMod by Jake. Still-pass design, Color Chrome and grain by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: **stock firmware under emulation, with pass code as emulated ARM.** Nothing here ran on a camera. No camera-ready output exists.

## Result

| Step | Status | Evidence |
|---|---|---|
| Begin slot found | Verified | One pointer to `0x1cb57a4` in the image, at `0x1cbb5dc`. Table `0x1cbb5c0`, the X70 table minus `0x1ffe0` |
| Start callers | Verified statically | Five: `0x1cadb54`, `0x1cadba4`, `0x1cadbd0`, `0x1cafbf0`, `0x1cb523c`. Same five as X70, at exactly `-0x20000`. Taylor hooks four; `0x1cb523c` is unhooked there |
| Request and plane offsets | Verified | X70's offsets read the known X100T plane: 4896×3264, pitch 9888, `0x46a0e7c0` |
| ARM at the slot reaches the JPEG | Verified | White test rectangle at the exact place; 255,255,255 inside; control unchanged (`reports/jpeg/pass1`, `pass0`) |
| Color Chrome as ARM | Verified | **Byte-identical JPEG to the host run**, SHA-256 `6bb4332f…` (`reports/color-chrome/arm-cc`) |
| FX Blue as ARM | Verified | **Byte-identical JPEG to the host run**, SHA-256 `3265c53e…` (`reports/color-chrome/arm-fxb`) |
| Grain as ARM | Verified, CPU0 only | ARM plane equals the oracle and JPEGs match the host in all four settings. See `X100T_GRAIN_ARM.md` |
| Native menu items | **Not done, and not shown** | No setting, persistence or menu exists |

The ARM passes are Taylor's `color_chrome.c`, `setting.c` and `row.S`, unchanged. Stock calls the pass, and stock encodes the result. No host code touches pixels in these runs. The identical hashes show the ARM code matches the host law on this plane. They say nothing about color accuracy: the law is X100VI-fitted and is not calibrated for X100T.

## One shot

From `reports/jpeg/seam4`, single shot, in order:

| Encode | Kind | Sync | Size | Source | Output | Capacity | Bound |
|---|---|---|---|---|---|---|---|
| Thumbnail | 0 | 1 | 160×120 | `0x4584ea80` | `0x5f04a210` | `0x4b00` | `0x2580` |
| Preview | 2 | 0 | 320×240 | `0x4584ea80` | `0x45899a80` | `0x7540` | `0x5dc0` |
| Primary | 1 | 1 | 4896×3264 | `0x46a0e7c0` | `0x5f05c080` | 11,985,408 | 10,786,867 |

- Begin runs for the primary before the encoder is pointed at the plane: begin seen at tick 84,838,393, then `0xfff65010` at 84,838,574 and `0xfff62100` at 84,838,601.
- The plane's hash at begin equals its hash after the shot, so stock does not rewrite it in this window. This is one session.
- The kind and sync test selects the primary. The embedded thumbnail and preview come from a separate buffer, so **a pass here does not reach them**. Single-image playback decodes the main JPEG and does show the pass (`reports/jpeg/pass-play`).
- Field names are X70's inferences. `capacity` and `bound` are Taylor's `desired_10` and `reserved_14`.

## Buffer ownership

| Buffer | Physical | Owner | Level |
|---|---|---|---|
| Primary plane | `0x06a0e7c0` | Still pipeline; read through the uncached alias | Verified address; owner Inferred |
| Small source | `0x0584ea80` | Still pipeline | Verified address; owner Inferred |
| JPEG output | `0x1f05c080` | Metadata request | Verified address; owner Inferred |

All three lie inside the recording reservation `0x039c4000`–`0x1ff4aa60`. Who releases them, and when, is not traced. A pass must finish inside begin, as Taylor's does, and must keep no pointer afterward.

## What each effect needs

| Effect | Stock needs | X100T state | Next step |
|---|---|---|---|
| Color Chrome, FX Blue | None beyond the slot | Runs | Menu and persistence, then a real setting source. Tables are about 50 KiB plus 9 M instructions to build |
| Grain | Bound raise; `cpu-cache` and `core1-job` for speed | Runs on CPU0. Two core-1 helpers still ambiguous | Cache strategy, then menu and persistence |
| Size bound | `desired_10`, `reserved_14` at begin | 11,985,408 and 10,786,867. Stock retries at coarser quality; see `X100T_GRAIN_ARM.md` | Test real detailed scenes |
| Halation | Still passes, core-1 | Not started | After grain |

Cost is estimated from Taylor's row notes (34 instructions per written pair, 11 per skipped): about 180 M for FX Blue here, 270 M for Color Chrome. This is an instruction estimate only. **Real time on X100T's CPU is unmeasured**, and it blocks the shot while begin runs.

## Limits

- The white rectangle and Color Chrome passes used a scratch area at `0x520000`, and the grain work used `0x7c0000`, for convenience. Neither is a claim of safety, and `0x7c0000` is now ruled out. **NO SAFE REGION VERIFIED.**
- Continuous drive, aspect ratios and M and S sizes are untested at this seam. Repeated shots, bracketing and RAW+JPEG now work, with Taylor's arming and repeat rule adapted.
- The begin slot lies in the overlay arena. It held its patch through one shot, but this does not show that stock never reloads it.
- The face-result and charge models from earlier work still apply.
