# X100T M47 handoff: advanced photographic effects (2026-11-30)

## Results

1. **Baseline:**
   - `m46-end` 1,353/1,353;
   - 2,347 passed, 0 failed, 0 skipped, 0 input mutations (`reports/m47-prov/baseline/`);
   - 78 handled commits, 0 activations;
   - integrity verified.
2. **Halation SIZE** (REALISTIC, MEDIUM, LARGE), an original extension in our mod (`X100T_M47_ADVANCED_EFFECTS.md` §2):
   - REALISTIC is the engine's own configuration, pixel-identical to M45;
   - glow radius 245/333/426 px, with the near field falling and the far field rising (spreading, not brightening);
   - lease unchanged at 503,168 bytes; cost +23% at LARGE.
3. **Halation ULTRA**, an original extension (STRONG's gain × 25/16, continuing the engine's ~1.6× step): +25% ring luma over STRONG, 0 new clipping.
4. **Grain TEXTURE: BLOCKED.** The FujiMod manual lists no options and the engine has no texture parameter; no names were invented.
5. **CLARITY** (+5 … −5), an original approximation (`mod/x100t_clarity.c`):
   - broad structure (64 px grating ×1.315 at +5, ×0.693 at −5) while 2–32 px detail is unchanged;
   - luma only; highlights and shadows protected;
   - 0 is bit-identical to OFF;
   - 377,088 bytes from the same lease, so the peak is unchanged;
   - about 1.04 billion emulated instructions per shot.
6. **Smooth skin:** not implemented. The manual has no page for it, and there is no engine.
7. **Native menus:**
   - HALATION EFFECT page: STRENGTH (with ULTRA), COLOR, SIZE;
   - FILM EFFECTS page: a CLARITY row;
   - every new value right-aligned within 1–3 px of stock's edge.
8. **All nine IMAGE SIZEs** for LARGE and for clarity; **RAW+JPEG** at L 3:2 and S 1:1: CFA data identical, preview and JPEG carry the effects.
9. **C1–C7** recall every film and all eight effect values, and the pages show the recalled values. Persistence and cold boot are pixel-identical. Cancel saves nothing.
10. **SHOOTING MENU RESET** resets stock settings and leaves FILM EFFECTS and its saved sets untouched. A FILM EFFECTS reset row is proposed, not implemented.
11. **Recipes:**
    - `halation_size`, `Ultra` and integer `clarity` are parsed by the mod and written by the host editor;
    - recipes without them keep REALISTIC and 0;
    - both styles recall in the emulator.
12. **Inventory** (`reports/m47-prov/feature_inventory.generated.json`, 65 entries):

    | Class | Count | Change |
    |---|---|---|
    | EMULATOR VERIFIED | 8 | + halation, SIZE, ULTRA, clarity |
    | EMULATOR PARTIAL | 6 | halation size in recipes/EXIF |
    | BLOCKED | 14 | + TEXTURE |
    | NOT IMPLEMENTED | 33 | |
    | HOST ONLY | 4 | |
13. **Tests:**
    - `tests/test_m47_effects.py` (41);
    - `test_parser_host.py` updated for clarity (4 new cases);
    - `test_m38_gates.py`'s M37 pin now undoes exactly M47's five documented recipe-parser hunks, so any other change still fails;
    - the M44–M46 catalog tests updated for ULTRA, SIZE and CLARITY.
14. **Regression, run alone** (`reports/m47-prov/final/`):
    - 2,392 passed, 0 failed, 0 skipped, exit 0, 510.36 s;
    - 0 input mutations of 3,660;
    - native exceptions: 79 handled code-buffer commits at M46's three innermost sites, 0 correction activations, 0 unexpected, 0 fatal.
15. **Integrity verified:**
    - firmware, approved emulator `bd5b709e…`, correction `1df1d8e8…`, both FujiMod trees and Taylor's sources unchanged;
    - Jake's checkout HEAD `<private rev>`, 20 modified, 0 untracked;
    - Jake's `origin/main` tracking ref moved externally from `<private rev>` (M47 start) to `<private rev>`; this work ran only read-only git commands.

## Corrections and incidents

100. **First regression** (`reports/m47-prov/final-attempt1/`, kept): 2 failed. The M37 recipe-source pin and the host parser's "clarity only 0" expectation both pre-dated M47's documented changes. Both tests were updated to M47's behavior, the pin without loosening it, and the rerun passed.
101. **`custom_run.effects()` exited from inside the FILM EFFECTS page.** Stock reopens the menu there, so the next tab navigation failed. It now backs out to the SHOOTING list first.
102. **The tab column's cursor doesn't count past the SHOOTING tabs,** so `ROW6` never reaches SETUP 1. Navigate with `ROW5` then `DOWN`. Attempts are kept in `reports/m47-prov/attempts/`.
103. **The first RAW+JPEG stage set IMAGE QUALITY after the effects;** `FILMROW` then failed. It was rerun with quality first, as in M45 (`attempts/raw-order/`).
104. **Chroma artifact in my analysis:** decoding JPEGs through PIL's RGB round trip showed spurious 3–7 chroma changes. Measurements now decode YCbCr directly, and clarity's chroma change is 0.
105. **REALISTIC's ideal −37 px shift isn't reachable in whole layout units;** it lands at −36 (1 px).
106. **The M43–M45 run tools** (`reports/m4[345]_tools/runs.py`) drive M44's menus and are historical. M47's tool is `reports/m47_tools/runs.py`.
107. **SHOOTING MENU RESET exploration needed two corrected attempts** (row navigation, a missing EXIT); kept.

## Not done

- Grain TEXTURE (blocked).
- Smooth skin (undocumented).
- Extended noise reduction and tone (not started).
- Recipe EXIF (host only).
- Making clarity cheaper (1.04 billion emulated instructions).
- A FILM EFFECTS reset row (proposal in the effects note §6).
- Burst and movie: not exercised.

## Next: M48

1. Make clarity cheaper: incremental interpolation across each 16 px cell, without changing its output.
2. The FILM EFFECTS reset row, if Bryce approves the proposal.
3. Noise reduction and tone extensions from the FujiMod manual pages, with authorized or original engines.
4. Recipe EXIF in camera.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
