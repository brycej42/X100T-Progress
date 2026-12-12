# X100T M67 — COMPARE WITH CURRENT

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Approved emulator only; no camera. Tool: `reports/m67_tools/recipe_runs.py`.

## 1. Behavior

COMPARE WITH CURRENT is a native row in CREATIVE EFFECTS (row 44 with a library; setting 0x40b). It opens the recipe
list; choosing a recipe opens stock's confirmation dialog:

* **title:** COMPARE WITH CURRENT;
* **question line:** "SAME AS CURRENT" or "n DIFFERENT" (", m GLOBAL" when SETTING CONTROL groups differ);
* **note:** the differing items by name, "+n" when they do not fit.

Stock's dialog shows OK and CANCEL (CANCEL highlighted first); either closes it. Nothing is applied, written or
selected, and the active recipe is unchanged.

**How the comparison is made.** The live settings are serialized as SAVE CURRENT SETTINGS would write them
(`serialize_titled`, nothing saved), then parsed back with the recipe parser and compared with the chosen recipe:

* **FILM:** the film (built-in or card film by file).
* **ISO, DR, WB, WB SHIFT, HIGHLIGHT, SHADOW, COLOR, SHARPNESS, NR:** stock values the recipe holds. A stock key the
  recipe omits is not compared, because applying the recipe leaves that setting as it is. AUTO ISO is not compared
  (it has no applied form here).
* **GRAIN, HALATION, CHROME, FX BLUE, CLARITY, LEAKS, BORDERS, STAMP, NEGATIVE, MONO:** every effect value. A value
  the recipe omits reads as its default, as applying it does (M57).
* **GLOBAL groups** (SETTING CONTROL): differences are counted separately ("m GLOBAL"), not as different, because
  applying the recipe would not change them. They are still named in the note (m67-r-compare-global:
  "0 DIFFERENT, 1 GLOBAL" / "GRAIN", `drive-82-panel.png`).

**Refusal.** When the card's text buffers are in use (a films load, a manage action, a save or a favorite stage in
progress), the dialog reads "NOT COMPARED / THE CARD IS BUSY" with status −52 (MAN_BUSY) and nothing is compared.

## 2. Acceptance runs (12 of 12 Track B runs pass; the comparison runs)

| Run | Live state | Compared with | Result |
|---|---|---|---|
| m67-r-compare-same | Acros Grain applied | Acros Grain | SAME AS CURRENT; 0 different, 0 GLOBAL (screen `drive-21-panel.png`) |
| m67-r-compare-one | applied, then Color Chrome STRONG | Acros Grain | CHROME only |
| m67-r-compare-many | applied, then grain WEAK SMALL, Color Chrome WEAK, clarity −2 | Acros Grain | GRAIN, CHROME, CLARITY |
| m67-r-compare-film | Acros Grain applied | Classic Chrome Street | FILM, GRAIN, HALATION, CHROME, FX BLUE |
| m67-r-compare-global | grain WEAK SMALL, GRAIN EFFECT GLOBAL, Acros Grain applied (grain kept) | Acros Grain | 0 different; GRAIN counted GLOBAL |

Each run made exactly one comparison (COMPARE block word 50 = 1). The UNSELECT block stayed untouched (done 0,
refused 0), and the active recipe stayed `C_ACROS.JSN`. Readings: x100t_fx_select at 0x5f1800, COMPARE block words
64–127 (48 differing items, 49 GLOBAL items, as bit masks in item order). Check:
`reports/m67-prov/checks/recipe-runs.json`.

The busy refusal is a source path (`tests/test_m67_active_recipe.py` pins the read-only body); no run drove it.

NO CAMERA EXECUTION.
