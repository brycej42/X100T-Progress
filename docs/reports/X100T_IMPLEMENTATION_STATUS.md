# X100T implementation status

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Current status is in `X100T_PROGRESS.md`; this file is the 2026-11-03 snapshot. Nothing here has run on a camera. Nothing was committed or pushed. **NO SAFE REGION VERIFIED.**

## What now works

| Capability | Kind | Code | Evidence |
|---|---|---|---|
| Windows-native emulator build | Real | `env.sh`, shims | Module imports; board runs |
| Strict boot to START MENU | Real execution | `boot_probe.py` | Trace; matches Jake's record |
| First start, cold restart, **UI 3 / system 1** | Real execution | `two_boot.py` | Packet equals Jake's; fresh-boot test |
| Live view with stock overlays | Real execution, synthetic scene | `rec_film.py` | `reports/rec-film-1/provia-panel.png` |
| Native menu and film picker | Real execution | `rec_film.py`, `film_sweep.py` | Screens saved |
| Selecting all 11 films natively | Real execution | `rec_sweep.py` | UI 3 / system 1, per-film checks |
| Stock card format | Real execution | `card_format.py` | Revision 0→9, warning clears, 440 shots shown |
| Half-press AE/AF | Real execution | `shutter_probe.py` | Green frame, 4" / f2.0 |
| **Full stock capture, saved JPEG** | Real execution, borrowed X-E2 sensor and still models | `capture_profile.py`, `shutter_probe.py` | `X100T_CAPTURE_TRACE.md` |
| **Film-specific JPEGs** | Real execution, shared still model | `film_capture.py` | 11 films, 11 distinct JPEGs; Sepia tint not rendered |
| Mod target candidate | Local validation | `mod_candidate.py` | `X100T_MOD_TARGET_CANDIDATE.md` |
| ISP upload | Real execution | `rec_film.py` | 85/85 bank words equal shadow |
| Stock film word model | Software model | `stock_film_model.py` | 30/30 on 7 films; Velvia against the bank |
| Film table locator | Analysis | `film_tables.py` | X70 self-control |
| Input setter audit | Analysis | `input_setters.py`, `setter_comparison.py` | 12 mislabels, 11 corrected; `X100T_SYMBOL_AUDIT.md` |
| Jake's symbol location, run locally | Analysis | `local_generator.py` | 609 same, 0 changed, 44 new |
| Corpus verification | Analysis | `corpus_verify.py` | X100T six units and X70 main complete |
| Function coverage map | Analysis | `function_map.py` | Report only |
| Recovered C | Readable C | `recovered/film_path.c` | Compiled, equals stock tables |
| Bus 1 mode 9 experiment | In-memory profile | `bus1_profile.py` | Refusal moves as predicted |

## Simulated only

- **Scene and sensor.** Scenes are synthetic, and sensor geometry, CFA and color data are borrowed from X-E2.
- **Film rendering in live view.** `film_live.py` renders with Jake's X70-fitted model from bus-observed bank words, then feeds the result in as a declared scene. It shows the parameters taking effect. It is **not** X100T ISP behavior, and no colors are claimed accurate.
- **Added films on X100T:** Classic Negative and the four X100VI recipes are host models only.
- **Golden spiral preview:** a host composite. `reports/framing-preview-rec.png`.

## Research, not implemented

- Routine-level trace between setter and shadow.
- Gain table formula.
- Real X100T sensor data, RAW output, and JPEG color accuracy.
- Any mod running on X100T.
- Any added film running through X100T firmware.
- ACROS, grain and Color Chrome.

## Phase status

| Phase | Result |
|---|---|
| A: environment | Done. Native Windows; WSL2 not installed and needs a system change |
| B: emulator | Real REC, menus, live view, FORMAT and stock capture. No progress records written |
| C: stock film | **Done for parameters**, through the ISP bank. Added-film port not started on firmware |
| D: visible feature | **Not delivered as specified.** Simulated preview only; mod path not exercised |
| E: matrix | Done from recorded symbols; decisions are Inferred |

## Blockers

1. **Mod load path.** film-sims has not been built; a separate processing-only adapter runs in the emulator (`X100T_FILM_PROCESSING_REPORT.md`). `lib/films` assumes X70 layouts, including 36-byte menu nodes; X100T uses 44. See `X100T_MOD_BUILD.md`.
2. **Measured X100T sensor data.** Capture works on borrowed X-E2 values. Real values need camera data, which is out of scope.
3. **Film-aware live view.** The radiometric renderer needs an X100T exposure and aperture connection, which needs a real lens model.
4. **Film references.** Choosing direct or relative matrices needs matched reference images.
5. **Address 10 chip.** Unknown part. Blocks stock shutdown only.
7. **Sepia tint.** Stock uploads it, but the still model ignores it, and its channel order is unmeasured.
6. **Camera cfgdata.** Real calibration needs a camera read, which is out of scope.

## Checkout state

- `fujimod/` at pinned `8ecd0309`, detached; nested Unicorn at pinned `a2dfdfa`. Clean.
- `repos/x-turbo` skipped. Other `repos/` submodules remain uninitialized and show as `m`/`M`.
- LFS files materialized: X100T, X70 and X100VI updates, X70 mapped binaries, boot ROM, X70 cfgdata, X70 Ghidra project.
- Ignored outputs: `.tools/`, `research/corpus-project-snapshots/`, `fujimod/.../_native.pyd`.
- Parent repository tracked files: unchanged. `firmware/x70/1.10/walkthrough.json` shows a stale `M` with LF endings; its hash equals `HEAD`.
- Leftover scratch: `.tools/x100t-dev/cfgtest/`, `cfgtest2/`. A safety check blocked removing them.
