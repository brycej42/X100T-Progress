# X100T M74 — fractional tone across power cycles, and C1–C7

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track A. Experimental build 4, plan-f (unchanged), manual focus, `m70-tone` scene. Runs in `m59-experimental/m60/qual74`; summary `reports/m74-prov/persist-evidence.json` (`reports/m74_tools/evidence.py`).

**Status: VERIFIED in the emulator.**

* Half-step HIGHLIGHT and SHADOW survive a cold power cycle through stock's own power-off.
* CUSTOM slots save and recall half steps.
* A native change after the restore takes precedence.

M73's "persistence PARTIAL" was a harness limitation. No tone engine or mod code was changed.

## Why M73 saw a limitation

* **New process, fresh NAND.** M73 "cold boot" runs started a new emulator process with the FXSETS record on the card and fresh NAND.
* **Stock only writes at power-off.** Stock writes its shooting settings to NAND only during its power-off sequence (X100T_M53_PERSISTENCE.md). The stock anchor was therefore never saved, and the restored mod half met a default anchor.
* **Power-cycling in one process.** `S:power_switch:OFF` repeated until stock releases the power hold (`supply off: power hold FFF88084 bit 0 released`), then `PO`.
* **What `board.power_on` keeps.** It reopens the camera with fresh RAM and keeps only the NAND and the card. The mod is installed again by the boot-install replay, which reads FXSETS as at any boot.

Two harness corrections were needed and are in the runner (X100T_M74_EMULATOR_CAPABILITIES.md):

* the scene is applied again after `PO`;
* physical control positions are re-asserted after `PO`.

The flat-field pilot (`m74-p-*-flat`) and the undialed runs (`m74-p2-*-undialed`) are kept.

## Results

Each cycled run has an uncycled twin with the same steps minus the cycle.

| Run | Setting before the cycle | Fields after the cycle (stock 0xca2d34, mod half) | Photograph vs uncycled twin |
|---|---|---|---|
| `m74-p2-a-hl+1` (stock) | HIGHLIGHT +1 | 1 (= +1), mod absent | **0** max difference |
| `m74-p2-g-hl+1.5` | HIGHLIGHT +1.5 | 1, 4 | **0** |
| `m74-p2-g-sh-0.5` (1/125 s) | SHADOW −0.5 | SHADOW anchor and half restored | **0** |
| `m74-p2-g-hl+1.5-up` | +1.5, then one native HIGHLIGHT step up after the restore | anchor moves, half cleared | **0** against an uncycled +2 |

Controls:

* `m74-p2-g-hl+1.5-nocycle` vs stock `m74-p2-a-hl+1-nocycle`: max 11. The half step is visible.
* `m74-p2-a-hl+1-undialed` vs its twin: max 145. This is the harness defect, now corrected.

### Ownership policy

**Stock owns the anchor; the mod's half applies only while stock's restored key carries that anchor.** This is the existing anchor rule in `mod/x100t_tone.c` (`anchor_index`), confirmed here after a cold boot:

* The restored stock value is never overwritten by the stored fraction. Stock restores its anchor from NAND, and the mod restores its half from FXSETS. The half is effective only because the anchor matches.
* A native change after the restore wins (`-up`): one step up from +1.5 gives exactly +2.

## C1–C7

Path in SHOOTING MENU 3, from `m74-x-tabs`, `m74-x-editsave2`, `m74-x-save-c2` and `m74-c3-c2`:

* **Saving.** Row 2, EDIT/SAVE CUSTOM SETTING, lists CUSTOM 1–7. Each slot's page starts with SAVE CURRENT SETTINGS. **OK, then BACK, raises the SAVE CUSTOM SETTING dialog**, which opens on CANCEL; UP, then OK, confirms. M55's `save()` used the same order.
* **Selecting.** Row 1, SELECT CUSTOM SETTING.

The slot page natively shows **HIGHLIGHT TONE +1.5** for a slot saved at +1.5.

| Run | Steps | Photographs (max difference to +1.5 / +2 / 0 references) |
|---|---|---|
| `m74-c4-c2` | HL +1.5 → save CUSTOM 2 → photo 1 → HL set to 0 through SHOOTING MENU 2 → photo 2 → select CUSTOM 2 → photo 3 → power cycle → photo 4 | 1: **0** to +1.5 · 2: **0** to 0 · 3: **0** to +1.5 · 4: **0** to +1.5 |
| `m74-c-c7-unsaved` | HL +1.5, then select never-saved CUSTOM 7 | **0** to 0: the slot's stock default, half cleared |

Peeks in `m74-c4-c2`:

| Point | Stock anchor 0xca2d34 | Mod half |
|---|---|---|
| After save | 1 | 4 |
| After reset | 2 | 0 |
| After select | 1 | 4 |
| After the cycle | 1 | 4 |

Each slot stores its own half (`struct fx_set`, 22 values including FX_TONE_HL / FX_TONE_SH), as M73 read from the source. M74 photographs it.

**Kept failed attempts** (harness, not product):

| Run | What went wrong |
|---|---|
| `m74-c-c2` | presses too close together |
| `m74-c2-c2` | 150 M settles; the dialog never opened |
| `m74-c3-c2` | 1.2 G-instruction settles; UP reached RESET |

None of them saved CUSTOM 2. Their photographs 3–4 equal HIGHLIGHT 0. They are kept, unlabeled as success.

## Not covered

* **Recipes, card swap and older FXSETS records after a cold boot.** Not photographed in M74. The restore path is the same FXSETS read that M73 verified for recipes and older records.
* **C1, C3–C6.** The same code path as C2 and C7; only C2 and C7 were photographed.
* **Several values on both axes at once across a cycle.** Not run. HIGHLIGHT and SHADOW were cycled separately.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
