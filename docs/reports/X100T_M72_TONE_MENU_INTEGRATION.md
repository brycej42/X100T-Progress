# X100T M72 — half-step tone in the native menus, Q, C1–C7, RESET and RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority E. **Emulator and host only.** Screenshots are stock X100T 1.11 menus drawn by the firmware in the
experimental emulator, with the M72 plan installed (stage G).

## Where half steps appear

| Place | Stock node (HL / SH) | Half steps | Evidence |
|---|---|---|---|
| SHOOTING MENU 2, HIGHLIGHT TONE / SHADOW TONE | 0xa9da40 / 0xaa8a88 | selectable | `reports/m72-prov/menu/hl-list-+1.5.png` (2064fc94…), `hl-row-+1.5.png` (82900b40…); every stage-G run selects them here |
| EDIT/SAVE CUSTOM SETTING (C1–C7 editor) | 0xa9e1a8 / 0xa8853c | inserted the same way, verified by `fx_menu.tone_choices` | static and host (`tests/test_m72_half_step_tone.py`); not driven in the emulator |
| Q menu tiles | 0xaa3f88 / 0xaa5d18 | displayed | `reports/m72-prov/q/q-hl+1.5-sh-0.5.png` (bddf80b0…): tiles "+1.5" and "-0.5"; `q-hl+1.png` (0e1c3468…): stock "+1" glyph |
| RAW CONVERSION, HIGHLIGHT / SHADOW rows | — | **not offered** | see below |

* The list order is +2, +1.5, +1, +0.5, 0, −0.5, −1, −1.5, −2. Stock's labels are unchanged, e.g. "(+1) MEDIUM HARD".
* The four half rows read "+1.5", "+0.5", "-0.5" and "-1.5". No helper text is added.
* The Q tiles use the stock glyph for integers and a text label for halves, because stock has no half-step glyph.
* **Changing a value inside Q is not exercised.** The experimental runner has no rear command-dial input, which Q uses
  to step a tile. Q's pickers are the same node type and pass through the same apply hook (`x100t_apply_entry`), but
  that is static evidence only. Q is classified **display verified, selection not executed**.

## One rule for display and capture

The half step is in effect exactly while stock holds its anchor (X100T_M72_HALF_STEP_TONE.md), at every tone-indexed
grid lookup (keys 0–224). From plan-d on, no lookup at a half-step shot is left at the anchor (0 refused lookups).
plan-b broke this for Velvia, which captured +1 while the menu showed +1.5 (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md,
*Failed attempts*):

* the row, list and Q tile show the half value only then;
* capture mixes only when the looked-up grid key carries the anchor level.

So the menu cannot show +1 while capture uses +1.5, and it cannot show +1.5 while capture uses +1.

| Sequence (`m72-s-*`, batch 3, plan-b) | Stock field | Half values | Menu row | Photograph |
|---|---|---|---|---|
| +1.5, then +1 in the same list | 1 (+1) | 0, 0 (cleared) | "+1" (`menu/hl-row-then+1.png`) | identical to a plain +1 shot (`m72-hl+1`, max difference 0) |
| +1.5, menu closed and reopened | 1 | 4, 0 | "+1.5" | identical to a plain +1.5 shot (`m72-hl+1.5`, max difference 0) |
| HL +0.5, then SH −1 | HL 2 (0), SH 3 (−1) | 3, 0 | not captured | gain table equals the definition for HL +0.5 / SH −1 |

## Stale fractional state

| Path | What happens | Evidence |
|---|---|---|
| Stock integer chosen in the same list | half value cleared at once (`x100t_fx_tone_chosen`, keys 0–4) | `m72-s-hl+1.5-then+1`; host menu test, 9 keys × 5 stock values |
| Recipe applied (M50/M64) | stock gets the anchor input and the mod gets the half value together; an integer or absent key clears it | X100T_M72_TONE_RECIPE_COMPATIBILITY.md |
| C1–C7 load / save (M57 format 3) | the anchor and the half value travel together in one set | `x100t_fx_profiles.c` copies all `FX_EFFECT_COUNT` values; host tests |
| FILM EFFECTS RESET | clears both half values | `FX_EFFECT_COUNT` loop; host tests |
| Stock value changed by another path that leaves the mod value (stock's own shooting-menu reset) | the half value stays stored but **has no effect, and is not shown**, until stock returns to that anchor | known limitation, X100T_M72_HALF_STEP_TONE.md; display = capture throughout |

## RAW CONVERSION

* RAW CONVERSION develops a RAF with the RAF's recorded HIGHLIGHT / SHADOW, which are stock integers (the anchor).
* **The half step is suspended during development (plan-b on; rechecked on plan-d, `m72-p4-ct-hl+1.5`).** The converted JPEG of a +1.5 shot is identical to that of a +1
  shot, and `m72-ct-hl+1.5` reports 1 suspended and 0 mixed development lookups
  (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).
* Half steps are **not added** to RAW CONVERSION's own HIGHLIGHT / SHADOW rows. A converted half value would need a
  field to be recorded in, and none exists. The M68 conversion contract records only stock fields.
  * Classification: **not implemented; contract not established.**
  * The brief allows implementing it only if the contract is established.

## Old settings and recipes

* Integer recipes and format-3 files load exactly as before, with half values 0 (X100T_M72_TONE_RECIPE_COMPATIBILITY.md).
* No stock value is reinterpreted, nothing is silently truncated, and future-version refusal is kept.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
