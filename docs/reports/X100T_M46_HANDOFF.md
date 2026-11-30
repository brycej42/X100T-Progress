# X100T M46 handoff: native menu architecture (2026-11-29)

## Results

1. **Sixth SHOOTING tab** (`X100T_M46_MENU_ARCHITECTURE.md` §1):
   - Key `0xd7` was found by reading stock's availability lookup. It has only the default case and no setting-5 node uses it.
   - It is registered in stock's tab registry with SHOOTING 3–5's availability.
   - The column draws six SHOOTING tabs. The tab-6 icons are stock tab-5 icons with stock's digit "6" in place of the "5", under the fitted stock transform.
   - Nine tabs scroll natively in the eight slots. All original tabs stay reachable.
2. **FILM EFFECTS** as stock pages (§2):
   - FILM EFFECTS → GRAIN EFFECT (ROUGHNESS, SIZE) and HALATION EFFECT (STRENGTH, COLOR), plus COLOR CHROME EFFECT and COLOR CHROME FX BLUE.
   - Pages are MOVIE SET-UP clones with their own menu groups.
   - Stock's per-group and per-page-setting mechanisms (title, screen, drawn group, OK event, row value, translation) are each supplied at one checked site.
3. **SHOOTING 5 is stock again.** M44's rows and the M44 two-level swap code (mod event hook) are removed; there is no overflow route and no duplicate.
4. **No RECIPES page:** there is no native recipe route.
5. **Values:**
   - right-aligned by each text's own metric x, from measured rendered widths (640-wide layout units ×9/8 on the panel); they end within 1–2 px of stock's edge;
   - current values on every page after selection, cancel and cold boot;
   - COLOR order WARM, NEUTRAL, RED, with stored values unchanged.
6. **Photographic behavior after relocation:** values set through the pages give a JPEG with 0 differing pixels against M44's `persist-a`. A cold boot restores the values and shoots identically. Cancel saves nothing.
7. **Stock behavior on every tab:** SHOOTING 1–5, SETUP 1–3, PLAYBACK 1–3 and SETUP checked by screenshots (`X100T_M46_STOCK_UI.md`).
8. **Inventory** (`reports/m46-prov/feature_inventory.generated.json`, 65 entries):
   - **COLOR CHROME / FX BLUE → EMULATOR VERIFIED:** the menu defects that held it are resolved.
   - **Grain and halation stay EMULATOR PARTIAL:** TEXTURE; ULTRA and SIZE.
   - **Counts:** NOT IMPLEMENTED 35, BLOCKED 16, HOST ONLY 4, EMULATOR PARTIAL 6, EMULATOR VERIFIED 4.
9. **Tests:** `tests/test_m46_menu_architecture.py`, 35 host checks (stock sites, tab icons, structure, alignment arithmetic, recorded runs). Focused tiers: 213 passed (`reports/m46-prov/focused.log`).
10. **Regression, run alone:**
    - 2,347 passed, 0 failed, 0 skipped, exit 0, 466.23 s;
    - 0 input mutations of 3,507;
    - native exceptions: 78 handled code-buffer commits, 0 correction activations, 0 unexpected, 0 fatal (`reports/m46-prov/final/`).
11. **Integrity verified:**
    - firmware, approved emulator `bd5b709e…`, runtime correction `1df1d8e8…` and both FujiMod trees unchanged;
    - Jake's checkout HEAD `<private rev>`, 20 modified, 0 untracked.

## Corrections and incidents

95. Two early tab runs refused, correctly writing nothing. The availability table loads after planning; the write now waits for the stock word (`reports/m46-prov/attempt1/`, `attempt2/`).
96. Runs killed by session restarts are kept with notes in `reports/m46-prov/killed/`.
97. Diagnostic runs for the seven page failure modes are kept in `reports/m46-prov/diag/`; each is named in the architecture note.
98. My first cold-boot comparison read the card's old `DSCF0001` (copied over from the first boot). The result uses the new shot, `DSCF0002`.
99. `origin/main` in Jake's checkout now reads `<private rev>` (it was `<private rev>` through M45). This session ran no fetch and only read-only git commands, so I can't say how it changed. HEAD and the working tree are unchanged.

## Not done or not exercised

- C1–C7 recall through the pages: same setting IDs as M43–M44, not re-run.
- Stock SETUP RESET: our values are not stock settings, so not exercised.
- Movie and Wi-Fi.
- Halation SIZE as an original extension: it now has a page to live on, if Bryce wants it.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
