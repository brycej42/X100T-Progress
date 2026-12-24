# X100T M86 — Recipes and custom settings C1–C7

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Approved emulator, native keys, a card with a partial recipe: Velvia, vignette weak, rolloff strong, nothing else. M85 covered
C1, C3 and C7. M86 adds **C2, C4, C5 and C6**, saving over a favorite, and cold starts.

## 1. Results

| Slot | Recall after VIGNETTE was turned OFF | After EDIT/SAVE with VIGNETTE MEDIUM | After a cold start |
|---|---|---|---|
| C2 | Velvia, WEAK | Velvia, WEAK | Velvia, WEAK |
| C4 | Velvia, WEAK | Velvia, WEAK | Velvia, WEAK |
| C5 | Velvia, WEAK | Velvia, WEAK | Velvia, WEAK |
| C6 | Velvia, WEAK | Velvia, WEAK | Velvia, WEAK |

Runs `m86-rcp-fav`, `-edit`, `-save` and `-cold` with the slot number; `reports/m86-prov/recipes/summary.json`. The saved
cards came from M85's default image and were started cold on the M86 proposed default, so the change of image is covered as well.

## 2. A favorite stays in charge of its slot

The middle column may surprise. A favorite is a **link** to a recipe (since M24). EDIT/SAVE CUSTOM SETTING stores the new values, but the
link still wins at the next recall. **REMOVE FROM C2** in FAVORITE RECIPES ends that. Nothing is lost, but the camera gives no hint.
Recommended later: a note when saving over a linked slot.

## 3. The seven partial-recipe workflows

List, apply, duplicate, duplicate then cold start, compare, favorite and update were run natively in M83 and their host tests pass in the
final regression. Missing, OFF, zero, default, unsupported and malformed values, duplicate names and older files are told apart by those
host tests. RENAME of a partial recipe is still host-tested only.

## 4. Names for C1–C7

**HOST-ONLY.** Settings format 3 has no room for names (B-17). The prototype keeps them in a separate 160-byte card file with a checksum:
seven names, plain characters, and a damaged or missing file simply shows C1–C7 (`reports/m86_tools/custom_names.py`,
`tests/test_m86_menu_models.py`). Typing a name on the camera waits for the text entry screen (B-04).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
