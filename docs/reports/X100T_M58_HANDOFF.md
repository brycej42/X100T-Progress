# X100T M58 handoff: NEGATIVE, ULTRAFINE, framing and aspect ratios (2026-12-04)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M57 record:** `records/m57-end` verified before any change. Every older record is preserved.
- **Regression alone** (`reports/m58-prov/baseline/`):
  - 3,146 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,917;
  - 78 handled reports at the baseline sites, 0 activations.
- **Integrity:** firmware, emulator, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`, status identical to the M57 seal. Its `origin/main` was moved by its owner; nothing was fetched here.

## Results (the 15 requested points)

1. **NEGATIVE** (`X100T_M58_NEGATIVE.md`):
   - its own FILM EFFECTS control, as FujiMod defines it: SHOOTING MENU 6 > CREATIVE EFFECTS > NEGATIVE (OFF/ON), default OFF, directly after FILM BORDERS;
   - an original model of an unconverted color negative on an orange base (236, 170, 118), for inverting in Negative Lab Pro or similar; it is not a simple inversion;
   - OFF is byte-identical to M57;
   - borders and holes are drawn as on film, with the 35MM NEGATIVE rebate at clear base; DATE STAMP is drawn last, and its date is the EXIF date;
   - the RAW is unchanged.

2. **Persistence and control:**
   - value 17 (setting 0x3fd) in settings format 3, with no format change;
   - recipe key `negative` (off/on); an invalid value refuses the whole recipe;
   - C1–C7, FILM EFFECTS RESET and cold boot all work.

3. **NEGATIVE coverage:**
   - all nine sizes;
   - all five border styles;
   - RAW+JPEG at L 3:2 and S 1:1;
   - PROVIA and ACROS;
   - every effect together.

4. **A latent M57-era timing bug, found and fixed:**
   - In RAW+JPEG, Taylor's once-per-capture window was measured from the *start* of the RAF preview's pass. NEGATIVE's long pass outlasted it, so the JPEG was negated twice.
   - The window now restarts when the preview's pass ends.
   - Two new checks cover it: one pass per capture, and inversion of the RAW+JPEG JPEG.
   - Physical timing is unknown, so the fix matters for every long pass.

5. **ULTRAFINE / ULTRAFINE+RAW** (`X100T_M58_JPEG_QUALITY.md`):
   - two native choices after RAW in stock IMAGE QUALITY;
   - the main JPEG gets all-ones quantizers when stock FINE's first encode is prepared;
   - the five stock choices are unchanged;
   - **not lossless** (4:2:2, 8-bit).

6. **The picker mechanism, established by traces:**
   - stock's picker refuses values its value table does not list, so M58 adds rows for keys 5 and 6;
   - the key switch's common exit sets FINE's fields through stock's own setters and turns the global mode on;
   - key translation shows the cursor on ULTRAFINE.
   - The first design, which substituted at apply, never saw the keys; that attempt is preserved.

7. **Capacity and bounds:**
   - FINE's primary destination holds 11,985,408 bytes;
   - ULTRAFINE uses it unchanged; when the all-ones encode does not fit, stock's retry ladder continues with stock tables;
   - no unbounded output, and no allocation check is bypassed;
   - the high-entropy noise scene saves byte-for-byte FINE's file.

8. **Quality measurements** (decoded emulator JPEGs, `reports/m58-prov/quality.json`):

   | Scene | FINE bytes | ULTRAFINE bytes | Change |
   |---|---|---|---|
   | Chart | 5,047,960 | 5,804,895 | +15.0 % |
   | Film scene | 8,601,874 | 9,924,180 | +15.4 % |
   | Every effect | 9,045,164 | 10,349,711 | +14.4 % |
   | Noise | 10,791,144 | 10,791,144 | identical |

   - Against ULTRAFINE: FINE is about 54 dB PSNR, NORMAL about 50 dB.
   - Crops: `reports/m58-prov/quality-chart.png`, `quality-scene.png`, `quality-noise.png`.

9. **Framing guidelines** (`X100T_M58_FRAMING_GUIDELINES.md`): deferred. Stock's FRAMING GUIDELINE picker (node 0xa91b44, setting 0xe2, three choices) is located, but the overlay draw path for a new guide is unresolved, so nothing was implemented and no placeholder choice was added.

10. **Aspect ratios, surround view, desqueeze** (`X100T_M58_ASPECT_RATIOS.md`): investigation only. The crop and encoder paths are only partly established, so everything is deferred.
    - Correction: the setter at 0x900e98 that M57's notes called `ui_input_set_aspect` is the RAW-mode setter (+0x68: JPEG, RAW, RAW+JPEG).

11. **Memory** (`X100T_M58_MEMORY_ACCOUNTING.md`, `reports/m58-prov/budget.json`):
    - mod image 292,116 bytes (+2,404), headroom 35,564;
    - mod state +32 bytes, below `.state_bss`;
    - NEGATIVE's table is 768 bytes; neither feature allocates or uses scratch;
    - spill off. No region is verified.

12. **Inventory** (`reports/m58-prov/feature_inventory.generated.json`, 65 entries, denominator unchanged):
    - **COLOR NEGATIVE / NEGATIVE: NOT IMPLEMENTED → EMULATOR VERIFIED**;
    - **ULTRAFINE+RAW / JPEG quality: NOT IMPLEMENTED → EMULATOR VERIFIED**;
    - each carries the six records: implementation, completeness, algorithm equivalence, accuracy, provenance and physical;
    - totals: **13 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 27 NOT IMPLEMENTED**;
    - the requirements delta from the upstream review is reported separately (`X100T_M58_UPSTREAM_RECONCILIATION.md` §6).

13. **Regression:** 3,235 passed (89 more than M57's 3,146; 88 of them in M58's two test files), 0 failed, 0 skipped (`reports/m58-prov/final/`); 0 input mutations of 5,729; 79 handled Unicorn reports, all at the baseline sites (one more than this milestone's baseline: `test_fresh_boot_restores_the_stock_card` gave 11, as in M57's runs, against 10 at the M58 baseline); 0 correction activations; integrity OK; Taylor's 27 files unchanged; Jake's checkout status identical to the M57 seal. The M37 pin, M51 layout and M52 digest checks are among the passing tests.

14. **Blockers and limits:**
    - unchanged from M57;
    - ULTRAFINE: EXIF and MakerNote record FINE; Q and Fn IMAGE QUALITY are not extended; the SHOOTING row shows text;
    - NEGATIVE: not checked against Negative Lab Pro itself;
    - framing and aspect ratios are deferred, as above;
    - hardware: the encoder's behavior with all-ones tables is not established.

15. **Next task (not begun):** see `X100T_NEXT_MILESTONE.md`.

## Evidence

- **Checker:** `reports/m58_tools/check.py` → `reports/m58-prov/check.json`, 61/61.
- **Host tests:** `tests/test_m58_negative.py`, `tests/test_m58_quality.py`.
- **Sheets:**
  - `reports/m58-prov/sheet-negative.png`, `sheet-negative-borders.png`, `sheet-negative-films.png`;
  - `sheet-menu.png` (CREATIVE EFFECTS with NEGATIVE; IMAGE QUALITY with ULTRAFINE);
  - the quality crops.
- **Preserved attempts:** `reports/m58-prov/attempts/`.

## Upstream

Read only (`X100T_M58_UPSTREAM_RECONCILIATION.md`): public FujiMod manual pages and GitHub pages, and local Git objects in the protected checkout. No upstream source, table or asset was copied. Nothing was fetched into a protected repository, and nothing was sent.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
