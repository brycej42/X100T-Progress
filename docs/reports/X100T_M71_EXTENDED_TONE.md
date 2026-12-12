# X100T M71 — extended (half-step) tone

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. **Status: contract defined and checked on decoded fields; not implemented natively; no pixel rendered.**
FujiMod equivalence is not claimed. The half steps below are an original approximation.

## 1. Representation (verified)

* Stock HIGHLIGHT and SHADOW TONE select one entry of the keyed grid at 0xb6289c (`X100T_M71_REGISTER_WRITERS.md`).
* Each entry is **22 unsigned gains** with 9 fractional bits (0x200 = 1.0). The 13-bit packing at FFF44108–130 is
  the encoder's (0x93d93c), not part of the representation.
* SHADOW changes the low fields and HIGHLIGHT the high fields; the boundary moves with the variant. Fields that
  change across the levels of each control:

  | Variant | HIGHLIGHT | SHADOW |
  |---|---|---|
  | 0 | 15–20 | 0–14 |
  | 1 | 1 (at +2 only), 13–20 | 0–11 |
  | 2 | 1 (at +2 only), 10–20 | 0–8 |
  | 3 | 1 (at +2 only), 7–20 | 0–5 |

  Field 21 is 0x200 in every entry.
* Every entry equals, field by field, either its HL projection (that HL with SH 0) or its SH projection (SH with HL
  0); `fields_depending_on_both_controls` is empty for all four variants.
* Field 1 is the only field both controls change: HL +2 alters it (0x2fe -> 0x2ea at variant 1, SH 0), a stock
  property. A combined HL and SH half step must take field 1 from the grid's own HL +2 / SH entries, as stock does.

## 2. Contract (original, M71)

* A half step between adjacent integer levels L and L+1 of one control is defined as:
  * per field, stock's own blend rule 0x109bf18 with t = 64;
  * that is, h[i] = A[i] + (((B[i] − A[i]) · 64 + 64) >> 7);
  * A and B are the grid entries of L and L+1, with the other control and the variant unchanged.
* Decoded fields are blended. Packed register words are never interpolated.
* The rule is Fujifilm's blend arithmetic. Its use for half steps is ours: Fujifilm uses it to mix two keys of one
  setting, not to create intermediate settings. It is **not recovered Fujifilm or FujiMod half-step mathematics**.

## 3. Checks (`reports/m71_tools/gain_grid.py` -> `reports/m71-prov/measure/gain-grid.json`, 81af6d4c…)

| Check | Result |
|---|---|
| Decode matches every recorded M70 still-engine word set (11 runs) | yes, one key each (1, 41, 21, 61, 81, 9, 5, 13, 17; NR runs key 1) |
| Integer settings unchanged (t = 0 gives A, t = 128 gives B exactly) | yes, all 4 variants x 2 controls x 4 intervals |
| Every half value fits 13 bits | yes |
| Every half value lies between its neighbors | yes |
| Monotonic across −2, −1.5 … +2 per field wherever stock is monotonic | yes |
| Stock itself non-monotonic | 2 fields: variant 2 SH field 7 (1760, 1762, 1766, 1766, 1748); variant 3 SH field 5 (3452, 3450, 3446, 3450, 3450) |
| HL +2 changes only the gain words in a real shot | yes (6 of 1,008 still addresses; `qual71w`) |

Variant 1 (the M70 exposure), HIGHLIGHT with SHADOW 0 (field 1 at +2 is not shown):

| HL | Fields 13–21 (hex, 0x200 = 1.0) |
|---|---|
| -2 | 304 2a8 286 234 236 242 262 214 200 |
| -1.5 (M71) | 30c 2be 2a1 25a 25d 264 276 21b 200 |
| -1 | 314 2d4 2bc 280 284 286 28a 222 200 |
| -0.5 (M71) | 31c 2f3 2de 2ae 2ad 2a7 295 228 200 |
| +0 | 324 312 300 2dc 2d6 2c8 2a0 22e 200 |
| +0.5 (M71) | 32d 33c 32b 313 2fd 2e6 2a8 232 200 |
| +1 | 336 366 356 34a 324 304 2b0 236 200 |
| +1.5 (M71) | 345 39b 38c 387 346 31e 2b7 239 200 |
| +2 | 354 3d0 3c2 3c4 368 338 2be 23c 200 |

## 4. Not done, and why

* **Native control.** A mod-owned setting (HIGHLIGHT/SHADOW ±0.5, ±1.5) needs, as the brief lists:
  * native rows, Q, recipes, C1–C7, persistence, reset and RAW CONVERSION;
  * a new settings field;
  * a hook on 0x93b4cc that blends whenever the key's control is at a half level.
  That is a settings-format change across `mod/x100t_fx_settings.c` and `mod/x100t_fx_recipes.c`. It was not started
  in M71.
* **Pixel validation.** The experimental loader only replays installer-recorded plans of the built mod, so there is no
  way to render the contract without building it. The emulator does apply the gain table (`film.rs`: a 4,096-entry
  gain curve from the still offsets), so pixel validation becomes possible once the feature is built.
* **Neutral pixel identity, across films and DR.** Not run. The grid read path was observed with PROVIA, Velvia and
  ACROS (`qual71t`), all reading the same grid.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
