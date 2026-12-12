# X100T M65: MONOCHROMATIC COLOR availability

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track C.

**Status: EMULATOR VERIFIED (approved emulator), 33 of 33 checks** (`reports/m65-prov/checks/avail.json`, `reports/m65_tools/avail_check.py`). Not camera verified.

## 1. Behavior

MONOCHROMATIC COLOR tones only the monochrome films:
- ACROS and its filters: films 20–23;
- MONOCHROME and its filters: films 7–10.

For every other film the row is dimmed, and the cursor skips it, as stock dims RAW CONVERSION's DYNAMIC RANGE. This covers every color film, SEPIA and the added films 14–18. The stored WC and MG values are kept, not cleared. They apply again when a monochrome film is chosen.

## 2. Stock contract

- Stock's row reader 0xf59ee0 asks the row state routine 0x10857a0 for each row, as (r0 the page's setting, r1 the row's key).
- An answer of 2 dims the row and makes the cursor skip it.
- Setting 5's per-key cases sit in the jump table at 0x10864ec (keys 0–0xd8). The mod's settings never reach it.

## 3. Implementation

- **Hook:** 0x10857a0, displaced word 0xe92d49f0 (checked by `still_effects.py`), entry `x100t_row_state_entry`.
- **Rule:** `x100t_fx_row_disabled` answers 2 for each (setting, key) pair listed in `x100t_fx_mono_rows` (STATE + 0x1780, 0x20 bytes). It does so only while the live film word 0xca278c is not a toned film (`fx_mono_toned_film`). Every other row runs stock's routine.
- **Pairs** (`fx_menu`, `TABLE['mono_rows']`):
  - CREATIVE EFFECTS' MONOCHROMATIC COLOR row;
  - every row of the MONOCHROMATIC COLOR page (key `ANY_KEY`).
- **Report:** words 6 and 7 hold the last film asked and the count of disabled answers.

No stored value changes, so recipes, C1–C7 and settings format 3 are unchanged.

## 4. Verification (approved emulator)

The runs are `reports/m65_tools/runs.py avail` (`m65-c-avail-a`, `-b`).
- Each probe sets a film through native keys, opens CREATIVE EFFECTS, and moves two DOWNs from DATE STAMP.
- The cursor reads `[2, 3, 0]` where the row is available and `[2, 0, 1]` where the row is skipped.

| Run | Films probed | Result |
|---|---|---|
| `m65-c-avail-a` | ACROS 20 (values +5 −3 set), PROVIA 0, then 5, then MONOCHROME 7 | 20 and 7 available; 0 and 5 dimmed; report: last film 7, 539 disabled answers; a MONOCHROME shot is toned by the kept +5 −3 (gray patches red above green, green equal to blue) |
| `m65-c-avail-b` | 21, 22, 23, 8, 9, 10, 3, 1, 13, 12, 11, 14, 15, 16, 17, 18 | the six monochrome filters available; the four color stock films, SEPIA and the added films 14–18 dimmed; report last film 18, 1,766 disabled answers |

Screenshots of the dimmed row are in the runs' `drive-*.png`.

**Final-build rerun:** the same runs were repeated on the final build, which adds the RAW CONVERSION hooks. The results are identical: 33 of 33 checks, with the same disabled-answer counts (539 and 1,766). The table above is from the final build. The first pass is kept as `-pass1` (`checks/avail-pass1.json`).

**Host tests:** `tests/test_m65_native_menu.py` covers the row-state entry, its install check and the `mono_rows` line.

## 5. Not done

- RAW CONVERSION is not gated by this rule. MONOCHROMATIC COLOR is not a conversion parameter (`X100T_M65_RAW_CONVERSION.md`).
- Not camera verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
