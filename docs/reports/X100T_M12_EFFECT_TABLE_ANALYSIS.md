# X100T milestone 12: effect table analysis

*Grain and Color Chrome by Taylor Chapman; Halation from Christopher Rudmin and MariMul's imaging research as ported in FujiMod; FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Source `mod/x100t_still_effects.c` and the X70 effect library it links; inventory carried from `X100T_M11_BUFFER_LIFETIME_ANALYSIS.md` (unchanged image). Measurements: `X100T_M12_EFFECT_PERFORMANCE.md`.

**Decision: no table was moved or regenerated per shot this milestone.** The image and its output are unchanged (270,016 bytes at four card films, 270,048 at sixteen).

## Ownership and lifetime (VERIFIED IN SOURCE)

| Table | Bytes | Built by | Rebuilt when | Read by | Depends on |
|---|---|---|---|---|---|
| Chrome `tables` (`struct x70_chrome_tables`) | 50,372 | `x70_chrome_prepare` | Chrome effect or blue setting changes | `x70_chrome_rows`, every pass | (effect, blue) |
| `x100t_halo_tables` | 36,168 | `x70_halo_prepare` | Halation strength or color changes | `x70_halo_process` | (strength, color) |
| `x70_grain_patterns` | 32,768 | `build_patterns` | Pair count changes | Every grain apply | `filtered` template |
| `filtered` | 16,384 | `build_template` | Size or seed | `build_patterns` | `canvas` scratch |
| `x70_grain_table` | 8,192 | `build_table` | Strength or pairs | Every grain apply | (strength, pairs) |
| `template_bins` | 4,096 | Template build | With the template | Patterns | Template |
| `canvas` | 30,720 | `build_template` | Scratch, one call | Same call | None kept |
| `lanes[2]` | 12,288 | `x70_grain_apply_rows` | Scratch, one pass | Same pass | None kept |
| Halation planes, columns, accumulators | up to about 2.4 MB | Each pass | Each pass | Same pass | Lease, group `0x22`, released at pass end |

Caches: 148,180 bytes. Scratch: 43,008 bytes. None is written by DMA; the passes run on CPU0.

## Processing dependencies

One pass runs Grain, then Color Chrome, then Halation on the compression task. The caches are only *read* inside a pass. Settings changes mark a cache stale; the next pass rebuilds it before use. A pass can therefore never see a half-built table unless a settings change and a pass overlap, which the observed runs never show (INFERRED; nothing locks them, as recorded in milestone 11).

## Candidates

| # | Strategy | Image bytes saved | Live RAM between shots | Cost | Output | Verdict |
|---|---|---|---|---|---|---|
| 1 | Keep all caches static (current) | 0 | 191,188 B always resident | 0 | Reference | **Kept** |
| 2 | Overlay `canvas` and `lanes` in one static buffer | 12,288 | −12,288 | None measurable (never live together: template build vs apply) | Exact by construction | Worthwhile only if the region is short; it is not (57,664 B free). Needs an edit to Taylor's grain path. **Deferred** |
| 3 | Move `canvas` and `lanes` to the pass lease | 43,008 | −43,008 between passes; same during a pass | One lease per template build | Exact | Template builds happen outside a pass when settings change, where no lease is held. **Not allowed** by the lease contract without a second lease |
| 4 | Rebuild every cache in the lease each pass | 148,180 (+43,008 with 3) | −191,188 between passes | About 31 M guest instructions per pass, about +4.8 % (measured) | Exact if rebuilt from the same settings | Lease head-room is the blocker: group `0x22` is 2,466,592 B and Halation planes already use up to about 2.4 MB, so 191 KB more may not fit at full Halation. **Rejected for now** |
| 5 | Lower table precision (8-bit Chrome entries, smaller grain patterns) | ~25–50 KB | Same | Lower | **Changes output** | **Rejected**: the milestone requires exact output |
| 6 | Share one table between Chrome strengths | ~16 KB | Same | Rebuild on every strength change | Exact | Saves little; the Chrome table is already one entry per setting pair. Not pursued |

## Why nothing changed

The region has 57,664 bytes free with sixteen card films; nothing waits on more space. The one exact strategy that frees real RAM (4) costs a measured 4.8 % of the effects pass and may not fit beside Halation's planes in the same lease; the cheap exact one (2) saves 12 KB that are not needed and edits Taylor's rendering path. The milestone asks to implement only what is validated and worthwhile.

## Film Editor relevance

An on-camera Film Editor (estimated 8–11 KB of code, unverified) fits in the current 57,664 free bytes without any table change. Strategy 2 is the first one to take if the editor needs more.
