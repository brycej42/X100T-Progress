# X100T M84 — Recipes and C1–C7

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **No new native recipe workflow was run in M84. The M83 results are carried; the regression covers the
host and native recipe suites on the new default.**

## 1. Value states

The parser and library (`mod/x100t_fx_recipes.c`, unchanged in M84) distinguish:

| State | Handling |
|---|---|
| missing key | partial recipe (B-26, resolved in M83) |
| explicit zero | a value |
| explicit OFF | a value |
| default | the body's value |
| unsupported key | partial, listed and applied without it |
| malformed | refused with its reason |

These states are covered by the M83 host tests, which pass in the M84 final regression.

## 2. C1–C7 and partial favorites

* **Exercised (M83):** C2 holding a partial recipe was assigned, selected through stock SELECT CUSTOM SETTING and shot
  (m83-b26-fav). The duplicated card's cold boot listed and loaded its partial recipes (m83-b26-dup-cold).
* **UNEXERCISED:**
  * a cold boot with a partial favorite assigned;
  * C1 and C3–C7 holding partial recipes;
  * EDIT/SAVE CUSTOM SETTING of a slot holding a partial favorite;
  * RENAME of a partial recipe (host-tested only).

Whether partial favorites persist across cold boot therefore has no answer yet; it is not claimed. C1–C7 stay the
storage (no replacement storage system).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
