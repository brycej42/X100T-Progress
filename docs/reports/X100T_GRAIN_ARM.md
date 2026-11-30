# X100T grain as emulated ARM

*FujiMod by Jake. Grain engine, still-pass design and Color Chrome by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: **stock firmware under emulation, with pass code as emulated ARM on CPU0.** Nothing ran on a camera, and no camera-ready output exists. **NO SAFE REGION VERIFIED.** The first grain runs used `0x7c0000` as scratch space. **That range is rejected**: Traditional Chinese overwrites it (`X100T_MEMORY_SAFETY.md`). The code now uses scratch at `0x5a0000`, and the same hashes were reproduced there. Scratch is not a claim of safety.

The GRAIN EFFECT menu item stays hidden. No setting, persistence or menu exists; the study driver sets test values.

## Results

| Requirement | Result | Evidence |
|---|---|---|
| CPU0 only | Yes. `core1-job` is not linked | `src/x100t_dev/still_effects.py` |
| Off, Weak, Strong × Small, Large | All run | `reports/grain-arm/` |
| ARM plane against the oracle | **0 differing bytes** in all four settings; chroma and row padding unchanged | `plane-compare.json` |
| ARM JPEG against the host JPEG | **Same SHA-256** in all four settings | `host-*` |
| Off against stock | **Byte-identical** single, bracket (3 frames), RAW+JPEG, and every film tried | below |
| Color Chrome and FX Blue preserved | FX Blue from the new build: same SHA-256 `3265c53e…` | `fxb-only` |
| Three consecutive shots | Three runs, one per shot, three seeds, three files | `seq3` |
| Film bracket | Three frames, one run each; Off matches stock | `bracket2`, `bracket-off`, `bracket-control` |
| RAW+JPEG | Works after adding Taylor's repeat rule; RAF raw data byte-identical | `rj3-*` |
| Retry and overflow | Stock's retries handled every plane tried | below |

### Which reference applies

Two host references exist, and they are different algorithms:

- **Taylor's oracle** (`tools/film_grain/reference.py`) models the ARM engine exactly. `src/x100t_dev/grain_reference.py` is a NumPy port, tested equal to it on all four settings. This is what ARM must match, and it does.
- **My host engine** (`src/x100t_dev/grain_engine.py`) is preserved unchanged. It is a separate design, so a byte match is not expected and was not tested.

### Four settings

Stock JPEG of this flat chart: 1,268,221 bytes.

| Setting | Engine values | Luma change sd | Bytes changed | JPEG bytes | SHA-256 |
|---|---|---|---|---|---|
| Weak Small | strength 1, size 1 | 1.08 | 8,828,560 | 5,260,361 | `be12e0fb…` |
| Weak Large | strength 1, size 2 | 1.08 | 8,636,430 | 4,765,302 | `2a7dc93c…` |
| Strong Small | strength 3, size 1 | 3.25 | 15,979,208 | 8,157,477 | `3ed67a8b…` |
| Strong Large | strength 3, size 2 | 3.26 | 15,979,199 | 7,269,890 | `6d611c09…` |

Strength and size values are Taylor's X70 settings, not X100T calibration.

## Processing cost

Instructions are polled in 0.5 M slices and include anything else the board ran in the window. Virtual time is the emulator's scheduling, **not X100T's CPU time**.

| Pass | Instructions | Virtual ticks |
|---|---|---|
| Off | under 0.5 M | |
| Grain, first shot, includes building tables | 94 M | 3.36 M |
| Grain, later shots | 85 M | 3.08 M |
| Grain, bracket frames after the first | 70 M | |
| FX Blue, first shot, includes tables | 255 M | 8.63 M |
| Color Chrome and FX Blue | 388 M | 12.95 M |
| Both plus grain | 490 M | 16.31 M |

Plane traffic for grain: one 32 MB read and one 32 MB write, as 8.0 M word loads and stores, plus table reads that stay in small tables. That figure is structural, read from the code rather than counted. **Real-camera time is unmeasured**, and it blocks the metadata task while it runs. Taylor's X70 notes expect 0.8–0.9 s for CPU0-only grain on that camera; this is a different body and is not a claim for X100T.

## Output limits

`desired_10`, the byte capacity, is 11,985,408 and the bound `reserved_14` is 10,786,867, the same as X70's. Taylor's notes explain the mechanism and the emulator models it: overflow completes as an encoder error, and stock retries at a coarser quality, up to `attempts_04` = 10.

To force this, the host wrote white luma noise into the plane before the seam as a stand-in for a detailed scene. These planes are harsher than typical photographs, and the JPEG encoder here is the emulator's model.

| Plane | Grain | Bound | Attempts | Quality values | Final bytes |
|---|---|---|---|---|---|
| Noise sd 12 | Off | Stock | 3 | 31, 45, 64 | 10,798,483 |
| Noise sd 12 | Strong Small | Stock | 4 | 31, 45, 66, 76 | 10,559,923 |
| Noise sd 12 | Strong Small | +12% | 3 | 31, 45, 66 | 10,921,719 |
| Noise sd 40 | Strong Small | +12% | 6 | 31 … 211 | 10,776,048 |
| Noise sd 100 | Strong Small | +12% | 8 | 31 … 441 | 10,396,811 |

- Every shot saved a valid file. The pass ran once; retries do not reach begin, so grain is not applied twice.
- Grain costs extra attempts, and each lost attempt lowers JPEG quality. Taylor's 12% raise saved one attempt here: raised from 10,786,867 to 11,745,700, which stays below capacity.
- The worst case still had 2 attempts left. Exhausting all 10 was **not reached**, so stock's final failure path is untested.
- Each extra attempt re-encodes the plane, so shot-to-shot time grows.

Real detailed scenes with Strong grain need a look: the flat chart alone reached 8.16 MB.

## Multiple effects

Order is Taylor's and the X100VI's: color, then grain.

- ARM color then ARM grain differs from the oracle applied to ARM color's plane by **0 bytes**.
- Chroma stays equal to the control in both orders.
- Grain first gives different pixels (6,330,961 bytes) and more luma scatter on saturated colors, 4.11 against 3.53, because Color Chrome then scales the grain. Color first stays the rule.

## RAW+JPEG

The first run exposed a real bug: the pass ran twice on one capture. X100T behaves as Taylor describes for X70. It encodes a 1920-wide RAF preview, then the JPEG, from the same plane, here at `0x46a0e7f0`, 16 bytes in.

Taylor's rule is adapted: the preview runs the passes and records its source; the next encode inside that source is a repeat and leaves the plane alone. A record older than 3 s is dropped.

| Test | Result |
|---|---|
| RAW+JPEG, Strong Small | One run, one repeat. JPEG 8,157,477 bytes |
| RAW+JPEG, Off | JPEG same SHA-256 as control `4c5a3cff…` |
| RAF raw data, 32,909,312 bytes | **Byte-identical** with and without grain |
| RAF embedded preview | Carries grain: 785,807 against 235,260 bytes |
| RAW-only then JPEG | Two fresh runs, no false repeat |

RAW-only shots also run the pass, for the preview alone. That costs time for no JPEG, and a later build should decide whether to skip it.

## Previews

| Output | Source | Shows the pass? | Level |
|---|---|---|---|
| Main JPEG | Plane | Yes | Verified |
| Single-image playback | Main JPEG | **Yes**: the test rectangle appears on screen | Verified under emulation (`reports/jpeg/pass-play`) |
| Embedded 160×120 | Separate small buffer | No | Verified |
| Embedded 320×240 | Separate small buffer | No | Verified |
| Index view, Wi-Fi, PC thumbnails | Probably the embedded images | Unknown | Not traced |

Both embedded images are encoded before the primary's begin, from `0x4584ea80`. No change was made. Applying effects there would mean a second pass at a different scale and needs its own design; grain at that scale may not even be wanted.

## DMA and caches

- **Order:** the warp reads the plane once before the pass, at tick 91,237,847, for the small images. The primary's warp and encoder start on the plane at ticks 94,646,921 and 94,646,948, after the pass, which began at about 91.3 M. Stock does not start the primary encode until begin returns.
- **Other traffic:** during the pass the thumbnail and preview encodes still ran (`0xfff62100` at tick 91,295,130), from their own buffer, and live-view devices kept writing registers. The ARM result still equals the oracle, so nothing modeled wrote the plane.
- **Ownership:** the pass keeps no pointer after begin.
- **Caches are not verified.** The emulator returns 0 for CCSIDR, so maintenance runs but models nothing. My earlier note that stock has no set/way code was wrong; stock does, and it cleans the whole cache before starting the encoder. See `X100T_CACHE_STRATEGY.md`.

## Film compatibility

Each film was selected through the native picker, with the film adapter loaded.

| Film | Value | Off equals control | Grain bytes, Strong Small |
|---|---|---|---|
| ASTIA | 1 | Yes | 8,262,529 |
| PRO Neg. Std | 11 | Yes | 8,141,608 |
| CLASSIC Neg. | 15 | Yes | Weak Large: 4,625,975 |
| REALA ACE | 18 | Yes | 8,103,196 |
| ACROS | 20 | Yes | 7,637,613 |
| ACROS+R FILTER | 22 | Yes | 7,478,769 |
| MONOCHROME | 7 | Not run | Strong Large: 6,739,427 |

Six of 20 films were checked for Off, and seven with grain. The pass touches no film data: it reads the plane after the film stage, and Off leaves it alone. Film IDs and calibration data are unchanged. Plain PROVIA is covered by the main runs.

## Limits

- Not tested: continuous drive (Taylor skips grain there, and this build has no such check), aspect ratios, M and S sizes, panorama, a full card during a grained shot.
- Bracketing with grain used stock films only.
- Fixed seeds were used for comparison. A shipped build needs a per-shot seed source.
- The bound raise applies only when the study driver sets it.
- Strength and size are X70 values. Fujifilm's grain has not been measured against these.
- The film-menu walkthrough does not cover grain, because no menu exists.

## Shared infrastructure

| Feature | Path | Fit | Evidence |
|---|---|---|---|
| Halation | Same seam, color-then-texture chain | **Good.** `lib/halation` lists no stock dependencies, like Color Chrome | Source review; order after grain |
| Custom tone curves (HIGHLIGHT, SHADOW) | Stock settings | **Not this seam.** Taylor's `tone-curve` is a menu over stock values, which X100T already has | Source review |
| RGB tone curves | Possibly this seam | Research. Would address film gaps listed above; route notes only | Not assessed further |
| High-ISO noise reduction | Stock still registers | **Not this seam.** It changes register words before development; X100T words are unchecked | Source review |

What the seam already gives: begin slot, arming, repeat rule, primary test, size bound, retry-safe single run and a fixed pass order. A proper version still needs a pass registry, a real seed source, per-setting storage, and a resolved memory region.

## Later updates

- **Continuous drive:** burst frames now skip all passes, as in Taylor's design, and match stock. X100T's flag is at `ui_input_settings + 0x0c`, not X70's `+0x10`; a state diff found it.
- **Seed:** `--seed-mode 1` seeds from stock's 10 ms tick and the run count. Three shots gave three seeds and three images. The fixed seed stays for comparisons. Pattern repetition across many shots was not measured.
- **Memory:** grain's tables stay static with the code, because they are static in Taylor's source. Only Halation uses a lease so far.
- **Final build:** Strong Small, Off, RAW+JPEG and retries reproduce their earlier hashes.
