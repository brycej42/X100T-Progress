# X100T M45 handoff: stock menu architecture and photographic reliability (2026-11-28)

## Results

1. **Baseline:**
   - `m44-end` 914/914; the 10 differences against `m43-end` are M44's recorded historical writes;
   - M44's baseline freeze (1 input change: its own `test_chart.py`, disclosed) and its final freeze (0) are separate manifests, so the statements agree;
   - 2,289 passed, 0 failed, 0 skipped, 0 input mutations; 79 handled commits, 0 correction activations;
   - firmware, the FujiMod trees and Jake's checkout (HEAD `<private rev>`, 20 modified, 0 untracked) unchanged; `origin/main` still `<private rev>`.
2. **Stock menus** (`X100T_M45_STOCK_UI.md`):
   - Every root is full (SHOOTING 35, SETUP 21), and the tab column holds 8 tabs.
   - The tab registry is node `0xa9f698` (keys `0xca`–`0xd4`). Tab visibility comes from stock's availability lookup for setting 5. A new tab needs a registry entry, an availability row and a collision-free key.
   - Value misalignment: stock values are pre-rendered per-language bitmaps, and our glyph texts get fixed default metrics.
   - Nested values: our groups are popups.
   - **Bryce chose a genuine sixth SHOOTING tab, which becomes the dedicated M46 milestone.** All three M44 menu defects remain until then.
3. **Chart route bounded** (`chart_route.py`): the descriptor comes from stock's request, only active bytes are written, and the bytes outside are observed unchanged. It is correct in JPEG-only and RAW+JPEG and reproduces M44's JPEG-only results exactly.
4. **RAW+JPEG clean:** RAW samples are identical; the preview and the JPEG carry the effects.
5. **Grain seed:** with no fixed seed, it mixes stock's clock (`0xd6ce34`), so the first shot after each power-on differs on a camera. Fixed-seed validation is unchanged.
6. **Halation:** the flooding beside large highlights is the engine's design (the oracle matches the camera within 3 luma, correlation 0.989). ULTRA and SIZE stay BLOCKED. The memory contract is documented; the remaining risks are inferred slot availability and unverified table placement.
7. **Camera-side film scene:** seven films compared and confirmed at the shot. Not an accuracy claim (borrowed X-E2 sensor data).
8. **Inventory:** `reports/m45-prov/feature_inventory.generated.json`, 65 entries, unchanged classes. Grain, halation and Color Chrome stay EMULATOR PARTIAL: Color Chrome only for the menu, the others also for missing parameters.
9. **Regression at close:** 2,312 passed, 0 failed, 0 skipped, exit 0, 466.27 s, run alone on fork `bd5b709e…` with correction `1df1d8e8…` (`reports/m45-prov/final/`); 0 input mutations of 3,001. Native exceptions, separately: 79 handled code-buffer commits, 0 correction activations, 0 unexpected, 0 fatal. Integrity verified.

## Corrections and incidents

91. M44 measured halation's flooding beside large white areas but left it unclassified. The engine's oracle now shows it is design, not an integration defect.
92. The first page-count experiment (`pages6`) failed on my drive. It is kept in `reports/m45-prov/menu/pages6-attempt1/`; the rerun (`pages6b`) is the evidence.
93. Two chart-route attempts refused, correctly writing nothing: one at the warp, one with the wrong counter. Kept.
94. While investigating, I briefly added text-prefix and page-count experiment code to the menu installer. It was removed after both were rejected; only the tab-registry experiment, behind `X100T_MENU_EXPERIMENT=tab6`, remains for M46.

## Next: M46, the dedicated menu architecture

1. A collision-free tab key plus an availability row for a sixth SHOOTING tab; column scrolling; transitions to SETUP.
2. FILM EFFECTS and RECIPES as stock full-page submenus on SHOOTING 6. Remove the four rows from tab 5, restoring stock SHOOTING 5.
3. Right-aligned values through per-string metadata x; current values on the pages; checks after recall, restart, cancel and reset.
4. Then halation SIZE as an original extension, if Bryce wants it.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
