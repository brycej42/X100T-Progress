# X100T M54 handoff: creative effects and native menu reliability (2026-12-02)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M53 record:** `records/m53-end`, all 1,595 files verified. Identity `763bc411…6b078d`. Every older record is preserved.
- **Regression alone** (`reports/m54-prov/baseline/`):
  - 2,748 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,305;
  - 78 handled Unicorn reports at the known sites;
  - 0 correction activations.
- **Integrity:** firmware, emulator, correction, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`, status identical to the seal; `origin/main` `<private rev>` (moved by its owner).

## Results (the 15 requested points)

1. **SET-UP navigation:**
   - The tab cursor reads 9–11 for SET-UP 1–3, in both the mod and the control build.
   - M53's `ROW6` could never be reached, so this was our key sequence, not a regression. `ROW9`–`ROW11` work.
   - All six SHOOTING and three SET-UP tabs are reachable. Detail: `X100T_M54_NATIVE_MENU_RELIABILITY.md`.
2. **Creative features:**
   - LIGHT LEAKS (with EXPIRED) is implemented as an original engine in the still pass and verified in the emulator through a test control.
   - FILM BORDERS and DATE STAMP were defined from FujiMod's documentation but not started.
3. **Screenshots:** `reports/m54-prov/sheet-navigation.png`; SET-UP pages in `reports/custom-run/m54-n-setup*`.
4. **Comparisons:** `reports/m54-prov/sheet-leaks.png` (every setting, color, monochrome, combined).
5. **Settings and defaults (FujiMod):** LEAKS OFF, SUBTLE, STRONG; COLOR WARM, RED, RAINBOW; EXPIRED OFF, ON. Defaults OFF, WARM, OFF.
6. **Processing order:** clarity → Color Chrome and grain → halation → light leaks → (borders) → (date stamp) → encode.
7. **Provenance:** behavior from FujiMod's README; code original; no FujiMod code, tables or assets.
8. **Recipes and persistence:** **not integrated.** No native control, recipe keys or C1–C7 yet. The integration plan is in `X100T_M54_CREATIVE_EFFECTS.md`.
9. **RAW and JPEG:** OFF pixel-identical; RAF CFA unchanged; L 16:9 and S 1:1 windows correct.
10. **Memory:** +10,176 bytes; image 313,060; headroom 14,620; no lease.
11. **Processing:** STRONG 394 M, EXPIRED 226 M, both 627 M board instructions; OFF free.
12. **Inventory:** classes unchanged (8 / 7 / 3 / 15 / 32). LIGHT LEAKS stays NOT IMPLEMENTED (no camera control); borders and date stamp have definitions recorded.
13. **Blockers:** unchanged (recipe EXIF, naming, editing, TEXTURE, smooth skin, extended NR, extended tone, RAW-card restart, F14, uncached bit, spill region, burst, movie, Wi-Fi).
14. **Regression:** 2,779 passed, 0 failed, 0 skipped (`reports/m54-prov/final/`); 0 input mutations of 4,368; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).
15. **Next:** the native LIGHT LEAKS integration (a FILM EFFECTS page, three persisted values, recipe keys `light_leaks*`, C1–C7, reset); then FILM BORDERS.

**Evidence:** 18/18 checks (`reports/m54_tools/check.py`); 31 host and recorded tests (`tests/test_m54_leaks.py`).

## What changed

- `mod/x100t_light_leaks.c`, `.h` (new): the engine.
- `mod/x100t_still_effects.c`:
  - the leak stage after halation (off unless its word is set);
  - the request's output words logged;
  - `x100t_fx` declared at its full 128 words.
- `src/x100t_dev/still_effects.py`: the engine in the build; drive keys `CURSOR` and `LEAKS<n>` (test control).
- `tests/test_m54_leaks.py`, `tests/host/leaks_host.c` (new); `tests/conftest.py`.
- `reports/m54_tools/*`.
- **Not changed:** the menus, settings, recipes, Taylor's engines and the films.

## Corrections and incidents

141. **M53's "SET-UP not reachable" was our key sequence.** The tab cursor skips 6–8.
142. **Three SET-UP runs linked while the engine was being added** (a build race). They are kept in `reports/m54-prov/attempts/` and were rerun.
143. **A JPEG-based "Y never falls" check was wrong for strongly colored leaks.** It was replaced by an exact host test; the JPEG minimum is recorded.
144. **Two host-test expectations were corrected:** the synthetic window's darkest input is 25, not 0; and shots without a leak are identical by design.
145. **`origin/main` moved** to `<private rev>` during the milestone, done by its owner.

**Upstream (read only):** FujiMod's creative mods exist for other bodies:
- `<private rev>`: X-T3 GRAIN, LIGHT LEAKS, FILM BORDERS, DATE STAMP;
- `<private rev>`: X30 light-leak kernels;
- `<private rev>`, `<private rev>`, `<private rev>`: shared passes.

None names X100T. Licensing is the private repository's; nothing was copied.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
