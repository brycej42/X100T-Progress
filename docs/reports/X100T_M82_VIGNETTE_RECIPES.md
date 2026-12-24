# X100T M82 — VIGNETTE recipe workflows

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Track G. Classification: apply, save, COMPARE and custom slot **VERIFIED (emulator, native keys)**;
partial recipe listing **BLOCKED (B-26, pre-existing since M79)**.

Runs: `reports/m82_tools/vignette_recipes.py` (approved emulator, M82 default image 320,412 B with SMOOTH SKIN
linked). Measurements: `reports/m82_tools/vignette_measure.py` → `reports/m82-prov/vignette/runs.json`. M79's card is
used read-only (`reports/m79-prov/vignette/cards/vignette.json`). It holds two recipes. A_VIG.JSN, "Vignette Provia", has
`tone_effects` "vignette medium". B_ROLL.JSN, "Rolloff", has "vignette weak, rolloff strong", which names a tone this
body cannot apply.

| Run | Keys | Live VIGNETTE (value 22) | Current set / sets | Pass report | Result |
|---|---|---|---|---|---|
| m82-v-recipe | RECIPES, apply A | 2 (MEDIUM) | 2 / set 7 only | status 0, grade 2, 4896×3264, 1 pass | JPEG SHA-256 fa24257c… **byte-identical to M79's m79-v-recipe** |
| m82-v-recipe-save | VIGNETTE WEAK, SAVE RECIPE | 1 (WEAK) | 1 | status 0, grade 1, 1 pass | REC00001.JSN on the card: `"tone_effects": "vignette weak"`, `"smooth_skin": "off"` |
| m82-v-compare | apply A, VIGNETTE STRONG, COMPARE WITH CURRENT | 3 (STRONG) | 3 | no shot | screen: "COMPARE WITH CURRENT / 1 DIFFERENT / VIGNETTE" (drive-33-panel.png) |
| m82-v-c3 | apply A, save to C3, VIGNETTE OFF, select C3 | 2 (MEDIUM again) | 2; sets [0,0,2,0,0,0,0,2] | status 0, grade 2, 1 pass | C3 holds MEDIUM and restores it |
| m82-v-recipe-b | RECIPES, apply B | — | — | — | **failed**: "Row 1 not reached" |

## B-26: the partial recipe is not listed

The RECIPES list shows only "Vignette Provia" (`m82-v-recipe-b/drive-06-panel.png`). M79's run of the same card shows
the same list (`m79-v-recipe/drive-06-panel.png`), so this is not an M82 regression. M79's report covers the partial
load only by a host test ("loaded, VIGNETTE OFF, partial 1", X100T_M79_NATIVE_VIGNETTE.md). M79 never applied B
natively, so this run is the first native attempt.

The recipe status words read [0, 0, 0, 1, 0, 0, 0, 0] after apply A, in M79 and M82 alike: one skipped key, with no
count for loaded or refused. Which recipe the skipped key belongs to is not established. The run is preserved in
`m59-experimental/m82/vig-recipe-b-failed-1` (with a README). Opened as blocker B-26; the unblock is a trace of the
native card scan for B_ROLL.JSN.

## SMOOTH SKIN interaction

Every run here uses the default image with SMOOTH SKIN linked and OFF. The saved recipe carries `"smooth_skin": "off"`.
COMPARE lists only VIGNETTE, so the extra item does not report a false difference. The recipe JPEG matches M79
byte for byte, so the native SMOOTH SKIN setting (OFF) leaves the VIGNETTE pass unchanged.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
