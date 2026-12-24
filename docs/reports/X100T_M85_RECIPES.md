# X100T M85 — Recipes, C1–C7 and partial favorites

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. Approved emulator, proposed default build, native keys, M79's card (read only): A_VIG "Vignette Provia" and
B_ROLL "Rolloff" (Velvia, `tone_effects` "vignette weak, rolloff strong", a partial recipe). Tool:
`reports/m85_tools/recipe_runs.py`. **The recipe format is unchanged; no recipe source changed in M85.**

## 1. New native results (VERIFIED (emulator))

Each job applied B, assigned it to a slot, turned VIGNETTE OFF, and recalled the slot through stock SELECT CUSTOM
SETTING. The shot's film tag and the peek of `x100t_fx_vignette` show what the slot restored.

| Run | Slot | After recall | Film tag | VIGNETTE peek |
|---|---|---|---|---|
| m83-b26-fav (M83, reference) | C2 | — | Velvia 0x200 | `00000000 01000000 2013c00c 01000000` |
| m85-rcp-fav1 | C1 | WEAK again | Velvia 0x200 | identical to M83 |
| m85-rcp-fav7 | C7 | WEAK again | Velvia 0x200 | identical to M83 |
| m85-rcp-favsave | C3 assigned, VIGNETTE OFF, saved | — | (no shot) | all zero (OFF at save) |
| m85-rcp-favcold | C3 after a **cold boot** of the saved card and memory | WEAK again | Velvia 0x200 | identical to M83 |

**A partial favorite persists across a cold boot** (VERIFIED (emulator)). M84 left that question open.

## 2. The seven partial-recipe workflows

The seven are M83's B-26 workflows: list, apply, duplicate, duplicate then cold boot, compare, favorite, and update.
They were exercised natively in M83 (X100T_M83_PARTIAL_RECIPES.md). Their host suites pass in the M85 final regression.
M85 adds C1, C7 and the favorite cold boot above.

## 3. Value states

The parser distinguishes:

* a missing key (partial recipe);
* an explicit zero;
* an explicit OFF;
* default;
* an unsupported key (listed and applied without it);
* a malformed value (refused with its reason).

All of these states are host-tested and pass in the final regression. No missing, OFF or invalid value is treated as
another.

## 4. Still UNEXERCISED natively

* EDIT/SAVE CUSTOM SETTING of a slot holding a partial favorite;
* RENAME of a partial recipe (host-tested only);
* C4–C6 (C1, C2, C3 and C7 are exercised);
* legacy-format cards with partial recipes.

C1–C7 remain the storage; there is no replacement storage system.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
