# X100T grain research

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Emulator only. X70 research was a guide; every address below was traced on X100T.

## X100T still path

Traced on stock X100T under emulation (`reports/bracket-film/s-nf/mmio.json`, `plane_probe.py`).

| Step | Register | Value | Grade |
|---|---|---|---|
| Still engine output address | `0xfff40058` | `0x46a0e7c0` | Verified under emulation |
| Output size | `0xfff40038` | `0x13200cc0`: 4896 × 3264 | Verified under emulation |
| Output pitch | `0xfff40048` | `0x1350` halfwords: 9,888 bytes | Verified under emulation |
| Warp source (preview scaling) | `0xfff65010` | `0x6a0e7c0` | Verified under emulation |
| JPEG encoder source | `0xfff62100` | `0x46a0e7c0` | Verified under emulation |

- **Format:** packed Y0 Y1 Cb Cr, read from emulated memory (`1d 1d 79 a5`). This agrees with Jake's X70 finding but was checked here.
- **Size:** 9,888 × 3,264 = 32,274,432 bytes.
- **Addresses:** `0x46a0e7c0` is the uncached alias of `0x06a0e7c0` (loader MPU region 1).

Jake found that a real X70 shot streams through image_warp into the encoder, with no stored encoder input. On X100T under this emulator the encoder register holds the plane itself, but the emulator's warp and encoder are models.

| Question | Answer |
|---|---|
| Stable, writable plane before encoding | Yes under emulation. **Unknown on hardware** |
| Buffer lifetime and owner | Unknown beyond this one sequence |
| CPU races with hardware | Unknown |
| Cache coherency | Unknown; the alias suggests uncached access |
| Encoder completion path | Not traced |

The time between development and encoding in these runs comes from model timing, so it says nothing about hardware.

## Seam

X70's grain work hooks `metadata_begin_compression`, not submit, because a JPEG retry re-enters submit. X100T has both by code match: begin `0x1cb57a4`, submit `0x1cb553c`, retry `0x1cb55e4` (Verified statically; behavior not traced). Warp and encoder are both programmed for the plane 27 ticks apart, so a shot probably streams through warp as on X70.

## Terms

Jake's research shows `FFF44300` bit 16 is a 3-bit rounding dither at the 14 to 8-bit conversion. That is dither, not grain. Sensor noise, noise-reduction residue, dither and film grain stay separate here. EXR II has no known grain stage, so a software step is required.

## heytchap's X70 engine

Taylor Chapman's grain work is **not merged**. Branches: a private branch, a private branch (`<private rev>`), a private branch (`<private rev>`), a private branch (`<private rev>`, the newest look). Notes: `research/film-simulation/grain.md` on those branches. No license file is at the repository root, so this was studied and measured only. **No code was copied into this workspace's source.** Taylor credits spektrafilm and the AV1 film grain paper. Taylor's model ran from a scratch copy, with coefficients read from the branch at run time.

| Topic | X70 engine (`-core1`) | Ours |
|---|---|---|
| Noise | AR lag-3 64×64 template, lognormal amplitude and clumping | Counter hash, separable binomial filter |
| Layout | 32×32 seeded blocks with blended edges | Whole-plane field, no tiling |
| Sizes | Coefficients fit to spektrafilm at 1.5, 2, 2.5× | Two hand-picked kernels |
| Strength | Hand-tuned, about 1.16 × value levels at mid-gray | Hand-picked 2 and 4 levels |
| Luminance | sqrt(L(1−L)) in linear light, zero at both ends | Parabola with a floor, hypothesis |
| ISO | Not used | Not used |
| Retries | Guarded; one pass per encode | Not applicable: injected once |
| JPEG size | Acceptance bound raised 12% | Not handled |
| Continuous drive | Skipped | Not tested |
| ARM cost | About 4.3 instructions per sample | No ARM version |

Same flat-field measurement, `reports/grain/compare-taylor.json`:

| Field | Lag 1 | Lag 2 | Lag 3 | Lag 4 | Kurtosis | 32-px energy |
|---|---|---|---|---|---|---|
| Ours Small | 0.67 | 0.17 | 0.00 | 0.00 | 2.70 | 1.00 |
| Taylor SMALL | 0.78 | 0.40 | 0.14 | 0.05 | 4.40 | 1.80 |
| Ours Large | 0.89 | 0.63 | 0.35 | 0.14 | 2.93 | 0.97 |
| Taylor MEDIUM (UI Large) | 0.87 | 0.59 | 0.30 | 0.09 | 5.32 | 1.97 |
| Taylor LARGE (not offered) | 0.92 | 0.74 | 0.52 | 0.31 | 3.51 | 1.90 |

Relative grain by luma (1.0 at 136):

| Luma | 24 | 72 | 136 | 200 | 232 |
|---|---|---|---|---|---|
| Taylor | 1.37 | 1.19 | 1.00 | 0.72 | 0.47 |
| Ours | 0.51 | 0.86 | 1.00 | 0.76 | 0.50 |

Readings:

- Taylor's table design is far better suited to embedded use. It has real X70 camera timing behind it, and ours has none.
- Taylor's luminance law has a physical basis; mine is a guess. Neither is fit to X100VI.
- Ours has no tiling energy and Gaussian-like tails. Taylor's heavier tails may look more like grain. Visual quality was **not** judged here.
- Taylor's newest branch softens both strength and pattern after camera review, which suggests my strengths are also too high. Measured here on `-core1`, not `-soft`.

**X70 camera evidence, not X100T:** 0.40–0.45 s per frame on two cores, memory-bound at about 155 MB/s, 16 KiB L1 data cache. It was a real X70 result, so full-frame CPU grain is at least plausible on this family. X100T itself is unmeasured.

## Core 1

`lib/core1-job` (a private upstream change, head `<private rev>`, unmerged) runs bounded jobs on the second core with a strict rule: a job never writes storage the encoder reads, because a stalled job could resume later.

| Assumption | X100T | Grade |
|---|---|---|
| Cortex-R4F, EXR II | Same family | Inferred from `firmware.json` |
| Two kernel images | `0x40000`, `0xd0000` | Verified statically |
| Stock submitter | `cpu_submit_async` shape at `0x95477c` | Matched by code |
| Poll, slot and completion routines | Not located | **Unknown** |
| Second core runs jobs in emulation | Not checked | **Unknown** |
| Memory bandwidth | Not measured | **Unknown** |

Nothing was adapted. The design rule is worth keeping for any X100T port.

## Dependencies on luminance, ISO and film

**Unknown.** No X100VI grain reference images are available. The engine's luminance curve is a hypothesis. See `X100T_GRAIN_REFERENCE_COMPARISON.md`.

## Evidence levels

| Level | Status |
|---|---|
| 1. Standalone host model | **Works** |
| 2. Emulator host image processing | **Works**: host-computed grain written to the plane |
| 3. Emulated ARM execution | **Not done** |
| 4. Stock JPEG path under emulation | **Works for encoding only**: stock encodes the grained plane, but no firmware code runs grain |
| Physical camera | **Not shown**, and no claim made |
