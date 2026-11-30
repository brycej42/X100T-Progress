# X100T milestone 12: sixteen-film release gates

*FujiMod, its card film rules and native recipes by Jake Teton-Landis; Grain and Color Chrome by Taylor Chapman; imaging research by Christopher Rudmin and MariMul. X100T research and development by Bryce Joles.*

2026-11-11. Emulator only. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.

## Decision

**All 20 gates pass. Sixteen card films are the default in the emulator-only configuration** (`film_assets.CARD_COUNT`, `FILM_CARDS` in `mod/x100t_film_processing.h`, adapter build `reports/film-processing/build`). Four remains available as a capacity experiment (`X100T_FILM_CARDS=4`, build `build-cards4`). No camera-ready firmware was produced.

Gate 4 was pending human review in the first issue of this report. **2026-11-11, human visual approval:** Bryce Joles reviewed the Q-menu comparison and approved the 3 × 5 block numerals as sufficiently readable, including the difficult pairs 5/6, 8/9 and 15/16, with the original icons kept for slots 1–4. Post-enablement regression: `X100T_M12_DEFAULT_ENABLEMENT.md`.

## Gates

| # | Gate | Status | Evidence |
|---|---|---|---|
| 1 | Sixteen valid films load deterministically | **Pass** | Valid mask `0xffff` in every sixteen-film run on `life16`: `l-save`, `l-boot`, `l-back`, `l-replaced`, `l-reload` (5 reloads, same 16 names), the 16 Q renders and the 16 surface renders; M11 `ic16-*`, `st-*` |
| 2 | All sixteen IDs map correctly | **Pass** | Every film 24–39 chosen and read back in `surfaces-blocks` and `q-blocks` (16 of 16); M11 `st-forward`/`st-reverse` (32 of 32) |
| 3 | Every applicable menu shows the correct icon | **Pass** | 16 distinct icons on each of 7 surfaces (`surfaces-blocks/surfaces.json`); icon follows the chosen film in each render |
| 4 | Icons 5–16 readable at native Q size | **Pass** (human visual approval, Bryce Joles, 2026-11-11) | Measured: closest Q pair differs by a whole 7 × 7 px block (49 px, 30 strong); every pair ≥ 30 strong px. Sheets: `reports/m12-icons/q-compare-native.png`, `q-compare-x3.png`, `surfaces-blocks/surfaces-native.png`, `surfaces-x4.png` |
| 5 | Icons 1–4 compatible | **Pass** | Byte-identical milestone 10 numerals (static test); unchanged in the sheets |
| 6 | C1–C7 recall with the expanded library | **Pass** | `l-save` → `l-boot`: C1=24, C2=29, C3=39, C4=0, C5=14, C6=39 (recipe), C7=27 (recipe) |
| 7 | Missing films fall back | **Pass** | `l-gone`: 205 and 215 removed → C2, C3 = Provia; shot = `cf-provia`, 0 px |
| 8 | Restored files keep saved IDs | **Pass** | `l-back`: C3=39, C2=29, C6=39 again; shot = `cf-203`, 0 px |
| 9 | Corrupt files fail safely | **Pass** | `l-corrupt` (215 truncated → Provia, 0 px); `l-bad2` (not JSON, truncated, unknown base, wrong matrix all rejected) |
| 10 | Duplicate IDs fail deterministically | **Pass** | `l-bad2`: 205, 206, 215 duplicated (`0x8060`) and excluded; host test with four shuffled orders |
| 11 | Reloading leaves no stale references | **Pass** | `l-reload` (5 reloads → shot 0 px); `l-replaced` (new 215 content used, 0 px) |
| 12 | Directory enumeration reliable within limits | **Pass** within the documented limits (1,024 entries, 8.3 names) | `X100T_M12_DIRECTORY_QUALIFICATION.md`; above one cluster BLOCKED by the card tool |
| 13 | Switching stable under checkpoint-based stress | **Pass** | M11 117 switches at sixteen; this milestone `ra0`–`ra6` (7 switches + shot each) and the lifecycle runs, all checkpoint-restored |
| 14 | Uninterrupted crash tracked, not marked fixed | **Pass** | `X100T_M12_HOST_CRASH_INVESTIGATION.md`: controls `sa0`, `sa3` still crash (exit 139); replay tests require that |
| 15 | Stock film rendering correct | **Pass** | Provia fallbacks equal the stock reference at 0 px (`l-gone`, `l-corrupt`); stock-film replay tests in the full suite |
| 16 | Recipe settings functional | **Pass** | C6/C7 native recipes apply film set 39 and 27 (`l-boot`), are skipped when their film is missing (`l-gone`), return with it (`l-back`); recipe replay tests in the suite |
| 17 | Cold-boot persistence | **Pass** | `l-boot`, `l-back` start from media saved by stock power-off |
| 18 | Memory and menu performance measured | **Pass** | Image 270,048 B at sixteen (270,016 at four), 57,632 B free; effect tables `X100T_M12_EFFECT_TABLE_ANALYSIS.md`; menu cost `reports/m12-menu/c4.json`, `c16.json` (below) |
| 19 | Complete test suite passes | **Pass** | 1,314 passed, 0 failed, 0 skipped (`reports/pytest-m12-final.log`); smoke 1,258 passed; `X100T_MILESTONE12_TEST_REPORT.md` |
| 20 | Visual judgment documented | **Pass** | Gate 4's approval recorded here and in `X100T_M12_ICON_VISUAL_QUALIFICATION.md` |

## Menu cost (gate 18)

| Step | Four card films: instructions, virtual s | Sixteen: instructions, virtual s | Difference |
|---|---|---|---|
| 1 s idle (baseline) | 0.210 G, 1.00 | 0.210 G, 1.00 | +0.00 % |
| Pick built-in 14 (from Provia) | 2.872 G, 15.45 | 2.876 G, 15.47 | +0.14 % |
| Pick card film 24 | 3.656 G, 18.84 | 3.664 G, 18.77 | +0.22 % |
| Pick card film 27 | 2.142 G, 11.46 | 2.158 G, 11.48 | +0.75 % |
| Pick card film 39 (sixteen only) | — | 3.312 G, 17.51 | — |
| Pick built-in 14 again | 2.696 G, 14.17 | 2.712 G, 14.16 | +0.59 % |

Same `life16` card in both (the four-film build claims 200–203 and counts 204–215 as beyond). One fresh boot each, uninterrupted. Each pick opens the menu, walks the picker from the current film to the target with 0.5 s per step, chooses it and idles 1 s; the script is timed in virtual seconds. Picks the two builds share cost the same within 0.8 % (the last row starts from a different film in each build: 27 against 39), so the larger picker list adds no measurable guest work. The picker walk itself scales with the number of steps (more card films means more steps to reach a later one), as on stock. Instructions per virtual second (about 186–210 M) do not measure load: the guest's idle loop runs as many instructions as menu work. Physical timing is UNKNOWN. Runs: `reports/m12-menu/c4.json`, `c16.json`; script `reports/m12_menu_cost.py`. A first four-film attempt with a one-film card failed in the runner (`c4-wrongcard`), not in the guest.

## Specific blocker

None for the emulator-only default. Physical use remains blocked (`X100T_PHYSICAL_TEST_READINESS.md`).
