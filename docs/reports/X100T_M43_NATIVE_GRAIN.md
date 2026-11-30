# X100T M43: native grain in the emulated camera (2026-11-28)

**Classification:** emulator-native processing. The grain is applied by ARM code inside the emulated camera, on the still plane, before stock's JPEG encoder; it is not host post-processing. Nothing is hardware-verified.

**Algorithm:** Taylor Chapman's grain (`adapted/taylor/grain/`, built in unmodified at build time), used with Bryce's permission (M43). It is neither Fujifilm's algorithm nor ours. The M40 host grain (`src/x100t_dev/host_grain.py`) is a separate, original host effect on decoded copies and does not touch the camera JPEG.

## 1. Runtime correction: boundary review and a defect found

The `visible` and `full` shutdown variants complete normal power-off with the correction: exit 0, supply off at second 106. Each first passed with M42's version, and both were rerun on the final version (`m43-crash-fixed3-*`; the `fixed2` attempt was killed by a session restart, `reports/m43-prov/killed/`).

Review of `src/x100t_dev/code_buffer_commit.py`:
- It commits from the faulting page to the allocation end, and only when Unicorn's 4 MiB request would overrun.
- Faults outside the reservation, non-writes, committed pages and other protections pass on.
- A failed commit passes on.
- Installation is idempotent; each allocation, and so each core, is queried separately.

**Defect found in M43:**
- M42's gate required the faulting instruction to be in `_native.pyd`.
- The first S 3:2 run, and two diagnostic reruns under the fault recorder, died at the code-buffer end.
- The recorder showed the crossing write came from `ucrtbase.dll` (offset `0xee3e0`, the C runtime's memory copy) (`m43-size-S-3x2-rerun2.av.jsonl`), so the gate refused it.

**The fix:** the gate now identifies the allocation, not the code, as Unicorn's own handler does. It must be a private, exactly 128 MiB, `PAGE_EXECUTE_READWRITE` reservation whose first page is committed. With it, `m43-size-S-3x2-rerun3` completes: one commit "by other code", 0 unexpected faults.

**Runtime identity:** every run records the emulator hash and the correction's source hash (`run.json` `runtime`). The final source is the one hashed in `records/m43-end`.

## 2. The grain pass

| Item | Fact |
|---|---|
| Where | stock's still-pass begin slot, CPU0, before the primary encode (`mod/x100t_still_effects.c`) |
| Input | the developed Y0 Y1 Cb Cr plane; width, height, pitch and pointer read from stock's request on every shot |
| Validation | refuses odd or zero width, width > 4896, height > 3264, pitch < 2·width or > 9888, an unaligned or null plane. Burst frames and repeat encodes are skipped |
| Channels | luma only; chroma bytes and row padding are never written |
| Strength | ROUGHNESS OFF / WEAK / STRONG → engine strength 0 / 1 / 3 |
| Size | SIZE SMALL / LARGE → kernel 1 / 2 |
| Randomness | a seeded template; the seed is fixed per run plus 40503 × the pass count, or (`seed mode 1`) from the stock tick, so normal photographs get a new pattern each time. All M43 measurements used the fixed seed |
| Persistence | the mod's settings file (C1–C7 plus current, 512 bytes), existing since earlier milestones; recipes carry `grain_roughness` and `grain_size` (no schema change) |

**Settings:** the GRAIN group on the mod's effects menu tab (native menu rows, settings `0x3e0` and up, the mod's own range). Default OFF. Set by native keys in every M43 run.

## 3. Results (`reports/m43-prov/grain.json`; crops in `reports/m43-prov/images/`)

All runs: L 3:2 unless named, PROVIA unless named, fixed seed, compared with the matching grain-OFF run.

| Run | Luma difference SD | Mean luma change | Chroma mean abs (Cb, Cr) | Neighbor correlation (horizontal) | Pass time, emulated |
|---|---|---|---|---|---|
| WEAK SMALL | 1.03 | −0.02 | 0.20, 0.16 | 0.36 | 1.02 s (OFF 0.73 s) |
| STRONG SMALL | 3.26 | −0.08 | 0.71, 0.61 | 0.41 | 1.02 s |
| STRONG LARGE | 3.23 | −0.08 | 0.70, 0.60 | **0.60** | 1.02 s |
| STRONG, M 16:9 | 3.27 | −0.08 | 0.66, 0.59 | 0.25 | 1.02 s |
| STRONG, S 1:1 | 3.07 | −0.08 | 0.65, 0.60 | 0.05 | 1.02 s |
| ETERNA + STRONG vs ETERNA | 3.44 | +0.01 | 0.66, 0.61 | 0.41 | 0.96 s |
| ACROS + STRONG vs ACROS | 4.37 | −0.11 | **0, 0** | 0.41 | 0.63 s |
| Card film 200 + STRONG vs card film 200 | 3.72 | +0.04 | 0.65, 0.50 | | |

**What these show:**
- **Levels:** STRONG gives about 3.2 times the noise of WEAK.
- **Size:** LARGE grain is coarser (correlation 0.60 against 0.41).
- **Output size:** at smaller output sizes the resize after the pass decorrelates the grain.
- **Chroma:** the small changes on color films are JPEG chroma subsampling and quantization reacting to changed luma; ACROS shows exactly 0.
- **Metadata:** unchanged apart from timestamps.
- **Artifacts:** no row bands. The largest jump in noise between adjacent rows is the same for WEAK and STRONG (0.22–0.23 of the mean).
- **Clipping:** black-clipped pixels fall slightly (0.751 → 0.745) as grain lifts some zeros; white clipping is unchanged.

**Limit of the test scene:** about 75% of it is clipped black (lamps on dark ground), so clipping and tonal spread are only partly tested.

**Repeatability and baseline:**
- OFF reproduces the baseline exactly (`m43-size-L-3x2-repeat`, pixel-identical).
- STRONG with the fixed seed repeats exactly.

**Persistence:**
- STRONG LARGE set, then power-off, then a cold restart from the saved media with no grain keys pressed: the shot is pixel-identical to the live STRONG LARGE shot.
- Recalling C1 applies its Velvia, STRONG and LARGE.

## 4. Interactions

| Check | Result |
|---|---|
| Film and grain independent | ETERNA, ACROS and the card film: grain adds the same luma texture and leaves the film's look (mean, chroma) unchanged |
| Card-film fallback | card film 200 decodes pixel-identical to ETERNA, its base |
| Stock films, controlled | PROVIA, Velvia and ASTIA confirmed at the shot (`fsim` 0, 3, 1). Mean luma change against PROVIA: Velvia +4.74, ASTIA +1.38; chroma mean abs 8.19/7.28 and 5.96/2.41 |
| Normal power-off | completes with grain STRONG LARGE armed (`m43-restart-set`) and in both crash variants |
| Not re-run in M43 | hidden-film handling, film-bracket selection and slot icons. Their M37–M42 tests run in the regression; grain does not touch their code paths (the pass reads only plane bytes) |

**Not claimed:** Fujifilm grain equivalence, accuracy against any reference, or hardware behavior.
