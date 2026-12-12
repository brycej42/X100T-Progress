# X100T M72 — native half-step HIGHLIGHT TONE and SHADOW TONE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priorities B and D. Emulator and host only. No camera, no commits, no upstream contact.

## Result

HIGHLIGHT TONE and SHADOW TONE accept −2, −1.5, −1, −0.5, 0, +0.5, +1, +1.5 and +2 in the emulator mod.

* The values are chosen in stock's own pickers.
* They are stored in stock's settings plus two new mod values.
* They are applied by intercepting stock's tone-grid lookup.
* Integer values are byte-identical to stock.

The half-step mathematics are **an original, independent definition**. They are built from stock's own grid and blend rule. FujiMod's half-step definition is not known, and this is **not** presented as FujiMod's.

## Stock facts used (X100T 1.11; M70 and M71)

| Fact | Address | Evidence |
|---|---|---|
| Tone grid: 236 entries {u32 key, 22 × u16 gain, 9 fractional bits} | 0xb6289c, count word 0xb654e4 | M71 `gain_grid.py`; `tests/test_m71_gain_grid.py` |
| Keys 0–99 = HL index × 20 + SH index × 4 + variant; index order (0, −1, −2, +1, +2) | — | M71: every M70 still-engine word set equals one entry |
| Keys 100–199: a second block with the same layout (key − 100); PROVIA, CLASSIC CHROME and ACROS shoot from keys 0–99, Velvia from 100–199 | — | M72 batch 5: Velvia HL +1 / +2 = keys 161 / 181; `test_the_second_block_has_the_first_blocks_layout` |
| Keys 200–224 = 200 + HL index × 5 + SH index, each equal to key 100 + 4 × (key − 200); 7 lookups per shot use them. Keys 225–235 are not tone-indexed | — | M72: `test_keys_200_to_224_copy_the_second_blocks_variant_0`; plan-c report word 7: 215 at HL +1, 205 at HL −1, 202 at SH −2 |
| Lookup routine: linear search, unknown key copies entry 0 | 0x93b4cc | M71 disassembly |
| Lookup call sites (8 BL) | 0x109bf38, 0x109bf48, 0x109c0bc, 0x109c0d8, 0x109c1f0, 0x109c5c4, 0x109c5f0, 0x109c774 | M72 `xrefs.py`; each verified by the installer |
| Stock blend: `out = a + (((b − a)·t + 0x40) >> 7)`, 16-bit store | 0x109bf18 | M71 |
| Gain table registers, 11 words, 2 × 13-bit fields | FFF44108–130 (mirror FFF19304–32C) | M70/M71 bus watches |
| HIGHLIGHT / SHADOW setting IDs; stored input = 2 − level | 0x1a6 / 0x1a7 | M70 |
| Picker nodes (shooting menu, EDIT/SAVE CUSTOM SETTING, Q) | HL 0xa9da40, 0xa9e1a8, 0xaa3f88; SH 0xaa8a88, 0xa8853c, 0xaa5d18 | M72 `fx_menu.tone_choices` verification |
| Value-row table (key, 0x7ffffffe, input, value × 10) | 0xb58580 + 4 × setting | M58 precedent |

## Definition (independent)

A level L in half steps is split into:

* its **anchor**: the lower integer neighbor, which stock stores;
* a **half value**: 1 to 4 for −1.5, −0.5, +0.5 and +1.5, or 0 for an integer.

| Level | Stock input stored | Half value | Mixes |
|---|---|---|---|
| −1.5 | 4 (−2) | 1 | entries at −2 and −1 |
| −0.5 | 3 (−1) | 2 | −1 and 0 |
| +0.5 | 2 (0) | 3 | 0 and +1 |
| +1.5 | 1 (+1) | 4 | +1 and +2 |

* **One control at a half step:** each of the 22 fields is stock's blend at t = 64 (the halfway weight of its 7-bit scale) between the anchor's entry and the next level's entry. The variant and the other control's level stay the same.
* **Both controls at half steps:** the HL mix is taken at the anchor SH and at the next SH level, then those two are mixed (bilinear).
* The other order (SH first) differs from this by at most 1 LSB in any field, over all 16 combinations and 4 variants (`test_bilinear_order_differs_from_the_other_order_by_at_most_one`).
* **Packed words are not interpolated as integers.** The mix acts on the 22 u16 grid fields before stock encodes them (encoder 0x93d93c), so reserved bits and the 13-bit packing remain stock's.

## Implementation (emulator mod)

| Part | File | What it does |
|---|---|---|
| Values | `mod/x100t_fx_settings.h` | `FX_TONE_HL` (20), `FX_TONE_SH` (21), limit 5 each; carried by format-3 sets (C1–C7 and current), recipes, RESET, compare |
| Pickers | `src/x100t_dev/fx_menu.py` `tone_choices` | Verifies all six stock nodes (setting, children 0–4, terminators) and the two value tables; inserts keys 5–8 between their neighbors (+2, +1.5, +1, +0.5, 0, −0.5, −1, −1.5, −2); Q records (glyph IDs) get text labels styled like the shooting menu's |
| Value rows | same | Each added key gets its anchor's row, so stock stores the anchor integer |
| Apply | `mod/x100t_still_entry.S` `x100t_apply_entry` → `x100t_fx_tone_chosen` | For 0x1a6 / 0x1a7: keys 5–8 record the half value; stock keys 0–4 clear it |
| Display | `x100t_translate_entry` → `x100t_fx_tone_key` | Shows the half key only while stock holds its anchor; otherwise stock's key |
| Capture | 8 BL sites → `x100t_tone_lookup_entry` → `x100t_fx_tone_after` (`mod/x100t_tone.c`) | After stock's lookup, mixes only if the looked-up key carries the anchor level; keys 0–224 (all three tone-indexed ranges) are mixed; keys ≥ 225 are counted, the last one kept, and left as stock |
| Report | `x100t_fx_tone[8]` | lookups, mixed, last key, last HL / SH step, refused (≥ 225), suspended (RAW development), last refused key |

Display and capture use one rule: the half step is in effect exactly while stock holds its anchor. So:

* the menu never shows +1 while capture uses +1.5;
* a stock value changed elsewhere (another list, C1–C7, a recipe, RESET) is never overridden;
* choosing a stock integer in either list clears the half step.

**Known limitation:** a half value can stay stored after stock moved to another value. If stock later returns to that anchor by another path, the half step applies again, and the menu shows it then.

* Recipes, C1–C7 and RESET overwrite the mod values together with stock's, so this needs a stock-only change, such as stock's own SHOOTING MENU reset.
* It is consistent (display = capture) but not cleared.

### Install

The approved installer path is unchanged. The plans were recorded by `reports/m63_tools/install_plan.py`:

* `reports/m72-prov/plan-a`: the first M72 plan, used for batch 1;
* `reports/m72-prov/plan-b`: with the RAW CONVERSION suspension (below), used for batches 3–5;
* `reports/m72-prov/plan-c`: also mixes the second key block (below), used for batch 6;
* `reports/m72-prov/plan-d`: **the final M72 plan**. It also mixes keys 200–224 (below), used for batches 7–9.

All three have:

* 130 planned rows: 14 new tone rows, the other 116 as M67;
* 12 hooks;
* 114 install writes, including the 8 lookup BLs, each verified against its stock word first.

| Plan | Image bytes | Image sha256 | vs M71 (306,168) |
|---|---|---|---|
| plan-a | 307,932 | `d5522f2e…68529` | +1,764 |
| plan-b | 307,964 | `57195152…1742a` (plan blob `636a4c6a…`) | +1,796 |
| plan-c | 307,996 | plan blob `4f28369a…` | +1,828 |
| plan-d | 308,156 | `cc9adf19…4666c` (plan blob `a749a5d6…`) | +1,988 |

* All are inside the 327,680-byte card budget. plan-d leaves 19,524 bytes of headroom (X100T_M72_MEMORY_ACCOUNTING.md).
* `memory_layout.py` changed in one place: the recipes state block grew from 0x160 to 0x170 bytes, because 7 recipes of
  52 bytes are 0x16c. The block 0x2560–0x2600 after it was free.
* Every layout check, the loader and all installer validation are unchanged. Spill stays disabled.

### RAW CONVERSION suspension (plan-b)

* A RAF records stock's HIGHLIGHT / SHADOW integer (the anchor) and nothing else.
* In plan-a, RAW CONVERSION's development lookup was mixed with the live half value. So a RAF shot at +1 and converted
  while the menu held +1.5 would be developed at +1.5, a value the file does not record.
* plan-b sets `x100t_fx_tone_suspended` in `x100t_fx_conversion_developing` (M68's marker for a conversion that is
  developing). It clears the flag when the next capture starts in `x100t_fx_start`. While the flag is set,
  `x100t_fx_tone_after` counts the lookup (report word 6) and leaves stock's entry.
* Verified in the emulator: converting a +1.5 RAF gives pixels identical to converting a +1 RAF.
  `m72-ct-hl+1.5`'s counters read 38 lookups, 8 mixed and 1 suspended (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).

### Second key block and keys 200–224 (plan-c, plan-d)

* plan-b mixed only keys 0–99. Batch 5 showed that Velvia shoots from keys 100–199.
* So in plan-b, Velvia at +1.5 was **captured at +1 while the menu showed +1.5**: a silent substitution, the failure
  the brief forbids. `m72-f-velvia-hl+1.5` reports 0 mixed and 15 refused lookups, and its gain table equals key 161.
* plan-c mixes keys 100–199 with the same rule (key − 100 decomposed as in the first block). Batch 6 verifies it.
* plan-c's report then showed that every half-step shot still left **7 lookups with keys 200–224 at the anchor**:
  215 at HL +1.5, 205 at HL −0.5, 202 at SH −1.5. These keys copy the second block's variant 0, indexed
  200 + HL index × 5 + SH index.
* plan-d mixes them by the same contract (HL step 5 keys, SH step 1). In batches 7–9 every half-step shot reports
  **0 refused lookups**. Only keys 225–235, which are not tone-indexed and were never looked up at a shot, are left
  as stock.
* Batches 7–9 verify plan-d (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).

## Host validation (`tests/test_m72_half_step_tone.py`, 21 test functions, 56 cases)

The mod's own C runs on the host with AddressSanitizer and UBSan (`tests/host/tone_host.c`). The stock grid is read from the verified image.

* **All 81 HL × SH combinations, every variant (324 lookups):** equal to the independent Python definition (`reports/m72_tools/half_step.py`). 224 mix; the 100 integer lookups are exact stock entries.
* **Betweenness:** every half-step field lies between its two neighbors.
* **Negative controls:**
  * weights 0, 63, 65 and 128 are detected as wrong;
  * invalid half values 5, 9 and 255 change nothing;
  * keys ≥ 225 and the unknown-key fallback are left as stock and counted, with the last key kept;
  * keys 100–199 mix like keys 0–99 (all 81 combinations × 4 variants against the independent definition);
  * keys 200–224 mix by their own arithmetic (all 81 combinations against the independent definition);
  * keys not at the anchor level are left as stock;
  * the suspension flag leaves every lookup as stock.
* **Menu:** for both settings, every one of the 9 keys × 5 stock values gives the expected stored half value and displayed key.

## Emulator validation

See X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
