# X100T M86 — Smaller code (-Oz): measured, kept as an option

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. `X100T_OZ_COLD=1` builds the seven files that never touch pixels with `-Oz`. The fixed region is 327,680 bytes.

## 1. Sizes

| Image | Bytes | Free |
|---|---:|---:|
| A. M85 default | 306,428 | 21,252 |
| B. A + BLACK framing | 306,988 | 20,692 |
| C. A + -Oz | 303,704 | 23,976 |
| D. B + -Oz | 304,264 | 23,416 |
| A + playback film icons | 306,664 | 21,016 |
| A + photo record | 306,780 | 20,900 |
| **M86 proposed default** (framing, icons, photo record) | **307,576** | **20,104** |
| M86 proposed default + -Oz | 304,820 | 22,860 |
| M86 proposed default + CUSTOM SETTINGS BKT (development) | 308,740 | 18,940 |
| ARM reference build | 320,700 | 6,980 |

Every size was read from a recorded install plan (`reports/m86-prov/plan-m86-*`), not estimated.

## 2. Does -Oz change anything?

| Comparison | Result |
|---|---|
| C against A and D against B: nine ratios, LCD, finder, half-press, playback | Every screen identical |
| The same photos | Identical, except the capture second in the Exif data of some |
| Every effect on, one capture (M85) | Task 27 stack 1,752 B in both |
| FILM SIMULATION BKT (M85) | Task 27 stack 1,752 B in both |

## 3. Decision

**Not adopted; kept as an option.** The matrix is clean, but -Oz has not had its own full regression, and the 2,756 bytes it saves are not
needed: the proposed default leaves 20,104 bytes. M86's one full regression ran on the image proposed as default. If space becomes
short, -Oz is the first thing to turn on, after a full regression.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
