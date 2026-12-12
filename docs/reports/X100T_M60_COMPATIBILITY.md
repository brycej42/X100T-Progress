# X100T M60: sealed M58 mod across emulators

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05.

## 1. Experimental emulator (M60 build 3): mod not qualified

- **Stock now reaches REC there and captures** (`X100T_M60_EMULATOR_REPAIR.md`), so M59's precondition is met. The mod was still not run, for two independent reasons:
  1. **Menu input.**
     - Every feature in the representative set needs the native menus: films, recipes, C1–C7, effects, NEGATIVE, DATE STAMP, ULTRAFINE, ULTRAFINE+RAW and RAW+JPEG.
     - MENU/OK, DISP/BACK, the selector and Q are refused there (`ADC calibration bytes are unavailable`).
     - A mod run that cannot open its own menus would only repeat the stock JPEG with effects off. That would not qualify any feature.
     - Writing settings directly would not be native input.
  2. **Runner.**
     - The workspace mod runner is not API-compatible with this binary (M59, `Board.analog_inputs`).
     - Loading the mod there would need a new loader over `Board.open_camera`, outside the approved runner.
     - That is not justified while the menus are unreachable.
- **Effects-off controls and golden comparisons:** unchanged. No golden test was weakened, rerun against, or compared with an experimental result.

## 2. Approved emulator: RAW with the mod

The RAW budget correction (`X100T_M60_RAW_CARD_PERSISTENCE.md`) was exercised with the sealed M58 mod build (`reports/custom-run/build7`, unchanged since `records/m58-end`). It uses the mod's own FINE+RAW route through its native IMAGE QUALITY row.

| Run | Shots | Result |
|---|---|---|
| `m60-m-raw-budget-a` | 2 RAW+JPEG, then stock power-off | **pass**: 2 RAF (33,257,472 bytes) + 2 JPG; mod image loaded; one effect pass per capture; stock power-off; 138,241 retained |
| `m60-m-raw-budget-b` | cold boot from card a, then 1 RAW+JPEG | **pass**: REC with the mod; FINE+RAW persisted without reselection; DSCF0001/0002 RAF and JPG byte-identical; DSCF0003 pair added; mod image 292,116 bytes; one pass; stock power-off; 207,355 retained; revision 26,216 |

## 3. M58 behavior preserved

- No mod source, build, layout or inventory changed in M60.
- The image is still 292,116 of 327,680 bytes (headroom 35,564).
- Spill stays off. No safe region was verified, and no region was scanned.
- All 3,252 approved tests carry M58's checks:
  - NEGATIVE single execution;
  - ULTRAFINE's destination and retry ladder;
  - the effects-off controls.
- The final regression adds only `tests/test_m60_card_budget.py` (7).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
