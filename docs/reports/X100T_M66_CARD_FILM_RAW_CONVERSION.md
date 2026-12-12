# X100T M66: card films and WB SHIFT in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track A. **Status: implemented. Experimental-emulator verified on the final plan: card films 7 of 7, WB SHIFT 24 of 24. Not camera verified.**
- The approved emulator refuses the RAW CONVERSION screen (M62), so this is experimental-emulator evidence only.

## 1. Card films in RAW CONVERSION

M65 offered the nine added films. Card films (FUJIMOD/FILMS/200–215.JSN, values 24–39) were not offered. A card shot's AS SHOT developed PROVIA without saying so, because stock maps the unknown FilmMode to −1.

| Part | Where | What |
|---|---|---|
| Picker rows | `src/x100t_dev/fx_menu.py` `raw_conversion_choices`; `x100t_fx_recipes.c` `publish_rows` | the conversion picker gets a card table (`CARD_TABLE_KEYS_NOT_FILMS`). At each card load the loaded card films are published after the twenty built-in rows, in slot order, with their own icons and names. Each row's key is the card film's value (24 + slot) |
| Commit | `x100t_raw_commit` | a key that is a loaded card slot (`raw_card`, `x100t_film_card_valid`) commits 0x100 \| value |
| Value lookup | `x100t_raw_key` | a code of a loaded card slot answers its key, so the picker reopens on it |
| AS SHOT | `x100t_raw_tag` | a card shot's FilmMode is 0xf10a + slot (0xf100 + value − 14, `film_metadata`). While that slot holds a valid film, AS SHOT develops it. Once the slot is empty or invalid, AS SHOT stays stock's: no answer, PROVIA |
| Labels | `CARD_TEXTS` 6 → 8 (`x100t_fx_recipes.c`, `film_menu.py`) | a card film has seven picker labels plus the conversion picker's. **Before M66 `(text + [0] * 6)[:6]` silently dropped the seventh.** Now all eight are written, and the generator refuses a film with more labels than the code writes |

- **Built-in hiding:** stock hiding reads table keys as film values. The conversion picker's keys are not film values (0–19, then 24–39), so `CARD_TABLE_KEYS_NOT_FILMS` leaves its base rows alone.
- **Metadata:** no tag was added or invented. The converted JPEG's FilmMode is the one `film_metadata` already writes for the developed value (0xf10a + slot), as on a card shot.
- **AS SHOT follows the slot.** The FilmMode names a slot, not a rendering. If the slot's file is replaced after the shot, AS SHOT develops the new film; that is the only answer the RAF supports. When the slot is empty, the result is stock's PROVIA, as before M66.

### Evidence (`reports/m66_tools/card_raw.py`, `checks/card-raw.json`)

- **Setup:** experimental build 4, mod from the install plan. The card holds `reports/recipes/films.json`: 200 BAR NEG, 201 SWAPPED and 203 SKIPS A SLOT (values 24, 25 and 27; slot 2 empty, so the rows follow slot order). Reference scene, FINE+RAW.
- **The RAF** is the same in every run (`433a3fea…`).

| Run | Result |
|---|---|
| conv-24, conv-25, conv-27 (PROVIA shot, card film picked) | commit 0x118 / 0x119 / 0x11b; one development of the value; JPEG pixel-identical to the camera's shot of that card film; FilmMode 0xf10a / 0xf10b / 0xf10d; shooting film still PROVIA |
| conv-14 (control) | the M65 ETERNA conversion pixel-identical on this build: the built-in rows are unchanged by the card table |
| shot-24, shot-25, shot-27 (card film shot, AS SHOT) | AS SHOT answers 0x118 / 0x119 / 0x11b; develops the value once; JPEG pixel-identical to the shot, not PROVIA |

7 of 7 pass on plan-final (`qual66f`, `checks/card-raw-final.json`). The first passes: conv runs on plan-a1; shot runs on plan-a3, after `x100t_raw_tag` gained card slots; their first pass on plan-a1 (`m66-a-shot-V-pass1`) showed stock's unresolved PROVIA.

## 2. WB SHIFT in RAW CONVERSION

- **The row:** WB SHIFT is row 5 of RAW CONVERSION; DYNAMIC RANGE is dimmed.
- **The grid** (run `m66-w-probe`): right is R+, up is B+.
- **The MakerNote:** 0x100a (WB fine tune) records the shift ×20. R 3 B 2 → [60, 40].
- **No mod code** is involved: stock develops the shift for every film, added films included.

### Evidence (`reports/m66_tools/wb_shift.py`, `checks/wb-shift.json`)

- **Runs:** 24, `m66-w-{film}-{shift}`.
- **Films:**
  - PROVIA, as shot;
  - the stock picker's second film (code 0x5);
  - ETERNA (added, 0x10e);
  - ACROS (added, 0x114).
- **Shifts:** neutral, R+3, R−3, B+3, B−3, R+3 B−3.
- **Each run requires:**
  - no error, and the RAF unchanged;
  - a shifted conversion differs from neutral;
  - R/G and B/G move the way the shift names;
  - the MakerNote fine tune equals the shift set, exactly (20 per step);
  - ACROS stays monochrome (chroma < 1.5; measured 0.0 under every shift);
  - an added film's committed code is its own.

| Film | Neutral R/G, B/G | R+3 | R−3 | B+3 | B−3 | R+3 B−3 |
|---|---|---|---|---|---|---|
| PROVIA | 0.993, 0.996 | R/G 1.036 | 0.937 | B/G 1.025 | 0.945 | 1.026, 0.949 |
| second stock film | 0.994, 0.996 | 1.035 | 0.920 | 1.036 | 0.924 | 1.024, 0.931 |
| ETERNA | 0.993, 0.996 | 1.025 | 0.957 | 1.017 | 0.962 | 1.017, 0.959 |
| ACROS | 1, 1 | 1, 1 | 1, 1 | 1, 1 | 1, 1 | 1, 1 |

**Result on plan-final (`qual66fw`, `checks/wb-shift-final.json`): 24 of 24 pass.** The table shows these values.

**The earlier matrices, kept:**
- On plan-a3 (`qual66`, `checks/wb-shift.json`) and plan-final with back-to-back presses (`qual66f`), PROVIA R+3 B−3 recorded fine tune [60, −80].
- Its screens show why: one DOWN press stepped the grid twice (B −1 → −3), so the grid showed R 3 B −4.
- That is a held press (`::4`) repeating on the grid. It is deterministic, and the MakerNote recorded it faithfully.
- Those runs passed the direction checks. The exact fine-tune check was added after this was found, and it fails them (23 of 24).
- The final matrix waits 10 ticks after each grid press. The other 23 runs give the same values in all three matrices.

## 3. Limits

- Experimental emulator only.
- Hidden Neutral (19) is still not offered.
- No camera execution.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
