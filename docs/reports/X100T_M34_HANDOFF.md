# X100T milestone 34: handoff and M35 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties and andywot. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused; FujiMod's warp rule was re-expressed as data checks with attribution.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M34_BASELINE.md` (with corrections to the M33 audit text)
2. `X100T_M34_PICKER_INTERACTION.md` (Gate 1)
3. `X100T_M34_CARD_FILM_RECIPES.md` (Gate 2)
4. `X100T_M34_UPSTREAM_AND_WIFI.md` (Gates 3–4)
5. `X100T_M34_LOADER_TABLE.md` (Gate 5)
6. `X100T_M34_MOVIE_REFUSAL.md` (Gate 6)
7. `X100T_M34_CORRECTION.md` (entries 37–45)

## Results

| Gate | Result |
|---|---|
| 0 | `m33-end` 503/503; firmware verified; Jake HEAD `<private rev>`; frozen baseline 1,910 passed |
| 1 | Cancel, a direct pick, picking back and Q all behave. **Finding (not fixed):** after a direct pick, a hidden row lingers until the next recall. Fn and custom: NOT-EXERCISED (no checked route) |
| 2 | The editor writes card-film recipes under the mod's rule. A host-only card through `x100t-card-exchange-1` recalls completely in the emulator. Its JPEG is byte-identical to the M33 card-film run |
| 3 | Upstream unchanged since M33. No film, recipe or hide-films mod in itsties' named bundle |
| 4 | **Path B.** The Wi-Fi button needs FujiMod #378 (button input) and #379 (`capability_reply`), and neither is in our pin. Documented; NOT-EXERCISED |
| 5 | **0x8A0000 is the static firmware `section_table`.** F16 → [0x130000, 0x4D0000) and F19 → [0x640000, 0x6E0000) are BOUNDED_STATIC_TABLE under stated assumptions. UNKNOWN flash sites: 12 → **10**. Still zero margin at 0x4D0000 |
| 6 | **Movie refusal labeled:** warp 0x30 = 0x40004 and 0x48 = 0x3E003E0 must be zero in FujiMod's model. NOT-EXERCISED |
| 7 | Regression **1,952 passed, 0 failed, 0 skipped** (957 replay, 811 host, 128 static, 56 boot; 295.79 s, run alone, 1,885 files frozen); `records/m34-end`; tracker unchanged (4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED) |

## Code changed (all emulator or host; nothing installable)

- `src/x100t_dev/recipe_editor.py`, `recipe_exif.py`: card-film recipes (pre-change copies in `reports/m34-prov/*.m33`).
- No mod change.

## M35 plan (ranked)

1. **FujiMod pin decision** (#378 + #379, or main). If approved: fetch, rebuild the native module, full regression, then a watched stock Wi-Fi-button session over the whole candidate.
2. **The lingering hidden row:** rebuild rows on any film change (the profile write hook), not only on recall. That is a mod behavior change, so it needs your decision.
3. **The other 10 UNKNOWN flash sites:** the indirect targets in F03's callees (`0x951ffc`, `0x42190`) and pointer tables for the 5 functions with no direct caller.
4. **Assumption A for F16/F19:** a static census of stores that could reach [0x8A0040, 0x8A016C), to replace "observed unmodified" with a bound.
5. **Movie:** identify what warp 0x30/0x48 encode (stock writers 0x9394d0 and 0x9395a4) before anyone proposes a model change upstream.
6. **The Fn and custom pickers:** a checked route (Fn assignment; the C1–C7 edit film row).

## Stop conditions (unchanged)

Abort on any test failure, any write into the candidate in a stock session, any unverified hardware assumption, any commit, fetch or camera use, or a license breach.

## Constraints (unchanged)

- No camera, USB, FF80 command, service mode, ROM or flash capture, SD boot media, DAT image or RAM payload.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.
