# X100T shutter capture trace

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Result: **stock X100T completes a shutter capture and saves a JPEG in the emulator.**
The fix is a missing sensor-frame source, not a release flag. Nothing was forced or bypassed.

## Method

- Control: Jake's X70 `record-picture` walkthrough, with `physical_shutter` replaced by a sampled sequence.
- Both firmwares received the same synthetic scene. X100T's addresses came from code references:
  UI packet `0xCAC0B8` (X70 `0xCB05D8`, 5,087 sites) and REC machines `0x162C0D8` (X70 `0x1624240`, 1,032 sites).
- Evidence: `reports/x70-release-trace.json`, `x100t-release-trace.json`, `x100t-release-trace-s2.json`.

## First divergence

After S2, both firmwares match through M20, M21, M48, M51, M52, M58, M3, M30 and the `0x83C`/`0x83B` notification.
X70 then clears M48/M51/M52 and moves M20 2→10. **X100T stayed at M48=1, M51=3, M52=1 indefinitely.**

Status: **Verified.**

## Comparison

| Area | X70 | X100T before fix | Result |
|---|---|---|---|
| Key events | S1 `0x7`, S2 `0x8` | Same; scanner bits set | Same |
| S1 to S2 | M21 8→0, M20 0→2 | Same | Same |
| Release eligibility | Passed: M48/51/52 entered | Same | Same |
| Lens and shutter feedback | Not the blocker | Not the blocker | No divergence reached it |
| AE/AF completion | `0x816`, M21→8 | Same; 4" / f2.0 | Same |
| Recording messages | `0x83E`, `0x84C`, `0x84D`, `0x840` | Stopped after `0x83B` | **Diverges** |
| Scheduling and interrupts | Second burst at +53 ms | No burst; `FFF10140` ended at +34 ms | **Diverges** |
| Storage and file allocation | Later stage | Never reached | Not the cause |
| First still-engine operation | `FFF1A020` family | Never reached | After the fix: `FFF1A020` at PC `0x93FA60` |

X70's M48 timing was +276 ms; fixed X100T's was +3,461 ms, matching its 4-second metered exposure (Inferred).

## Cause

**Verified:** X100T's `imaging` block has no `sensor_capture`, so nothing delivers capture frames to the input controller.
Stock code programs the input channel and waits. Adding a frame source lets M48/M51/M52 clear by themselves.

## Correction, local only

`src/x100t_dev/capture_profile.py`, in memory. Catalog files are unchanged.

| Stage | Addition | Source | Effect |
|---|---|---|---|
| 1 | `sensor_capture`, `capture_color`, `sensor_frame_clock=periodic` | X-E2 body | Release advances; stops at `FFF1A020` |
| 2 | Prefilter, statistics, still processor, scaler, warp, JPEG, readback | X-E2 graph | Full sequence; JPEG saved |

These are shared EXR2 models with **borrowed, unmeasured X-E2 data**. CFA phase, sensor response and exposure are not X100T measurements.

## Result

| Item | Value |
|---|---|
| File | `/DCIM/100_FUJI/DSCF0001.JPG`, 4896×3264, 1,382,435 bytes |
| EXIF | FUJIFILM, X100T, `Digital Camera X100T Ver1.11`, 23 mm |
| Exposure | 4 s, f/2.0, ISO 200, program AE: equals the half-press metering |
| REC machines after S2 | Same multiset of transitions as X70 |
| Return state | UI 3 / system 1 |

The image content is a model output from a synthetic scene, overexposed at 4 s. It is not a statement about real X100T images.

## Rendering pipeline (Priority 4)

Why live video ignored film:

- **Not stale, not ignored by the renderer.** `radiometric::Renderer` reads the live bank and keys its cache on film words.
- **Verified cause:** `set_scene_rgb` uses that renderer only if the body has `radiometry`. X100T does not, so scenes go to `set_live_rgb`, which is injected after the ISP stage.
- **Not corrected for live view:** adding X70 radiometry fails with `duplicate or self native dependency`. Wiring needs an X100T exposure and aperture connection, which needs a real X100T lens model.

Proof that two stock films differ, with no host rendering:

| Film | fsim | File | First patch R, G, B |
|---|---:|---|---|
| PROVIA | 0 | DSCF0001 | 255, 45.9, 113.2 |
| Velvia | 3 | DSCF0002 | 255, 37.5, 117.7 |
| ASTIA | 1 | DSCF0003 | 255, 23.6, 133.3 |
| Classic Chrome | 13 | DSCF0004 | 243.5, 75.1, 109.8 |

Same scene, native menu selection, stock release. Four different JPEGs: `reports/film-capture-1/`. Red clips, so tests compare unclipped channels. No photographic accuracy is claimed.

## Windows notes

Running Jake's walkthrough here needed in-process stubs for progress recording, `SIGPROF`, the default RAF scene and X70 screen labels. See `control_walkthrough.py`. The X70 corpus is not on this machine.
