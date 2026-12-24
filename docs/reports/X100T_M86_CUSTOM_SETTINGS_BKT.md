# X100T M86 — CUSTOM SETTINGS BKT: one press, three custom settings

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **Development only** (`X100T_CUSTOM_BKT=1`, 1,164 bytes, not in the proposed default). It answers the question B-27 blocked: can
one exposure become three JPEGs, each with its own C1–C7 setting?

## 1. How it works

* It uses stock's FILM SIMULATION BKT. One press makes **one exposure** and three developments.
* Before anything is developed, stock copies the photo's record twice, one per frame. The mod writes a custom setting into each copy.
* Each frame's mod effects come from the same custom setting, through the photo record (X100T_M86_DEVELOPMENT_IDENTITY.md).
* The live settings are never changed, so there is nothing to put back, even if the press is interrupted.

## 2. What varies

| From the custom setting | Offset in the photo's record |
|---|---|
| Film simulation, added films included | +0x50c |
| COLOR | +0x508 |
| SHARPNESS | +0x504 |
| HIGHLIGHT TONE | +0x600 |
| SHADOW TONE | +0x604 |
| NOISE REDUCTION | +0x528 |
| Mod effects | the mod's own saved profile |

Each offset was found by changing one setting between shots (`m86-stg-dump-settings`). Upstream's design (Jake Teton-Landis; X100T port by
itsties, a private upstream change) and a private upstream change were studied; no code was copied.

**What cannot vary:** exposure, ISO, DYNAMIC RANGE and WHITE BALANCE. They belong to the one exposure. This is not an exposure bracket.

## 3. Result

C1 was ASTIA with COLOR +2 and strong grain. C2 was Velvia with SHARPNESS +1, NOISE REDUCTION -1 and both Color Chrome effects. C3 was
ETERNA, an added film, with HIGHLIGHT -2, SHADOW -1, weak grain and weak Color Chrome. The camera itself stayed on PROVIA, effects off.

| Photo | Compared with | Pixels that differ |
|---|---|---:|
| Frame 1 (C1) | a single photo with C1 selected | **0** |
| Frame 2 (C2) | a single photo with C2 selected | **0** |
| Frame 3 (C3) | a single photo with C3 selected | **0** |
| The next single photo after leaving the bracket | a camera that never bracketed | **0** |
| Second press, frame 2 | first press, frame 2 | **0** |
| Second press, frames 1 and 3 | first press, frames 1 and 3 | new grain only |

Grain changes with every photo by design, so frames 1 and 3 of a second press cannot repeat exactly. What differs is grain: the average
brightness moves by less than 0.001 of 255, and the pattern has the grain layer's own texture (X100T_M86_GRAIN.md). The film and tone tags
in the files agree in every pair. The image data is identical where 0 is shown; the files still differ in recorded time.

## 4. Rules

* Exactly three frames. Slots default to C1, C2 and C3; others can be named.
* A setting the slot does not hold, or holds with an unusable value, keeps the exposure's own value, and is counted.
* The build refuses to exist without the photo record.

## 5. Not done

* **No DRIVE menu entry.** In this build, FILM SIMULATION BKT itself becomes the custom bracket. A separate entry, a slot picker and warnings
  need a native screen.
* Not run with RAW+JPEG, card films, or with an interrupted press.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
