# X100T M86 — Framing: BLACK becomes the proposed default

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. The six added ratios can show their real crop in live view, with black outside it. M86 decides whether that is ready to be
the default.

## 1. Decision

| Display | Decision | Reason |
|---|---|---|
| LCD | **BLACK is on in the proposed default** | Every ratio matches the saved crop on builds 10 and 11, and nothing else changes |
| Electronic viewfinder | **BLACK is on in the proposed default** | The same, measured separately at the finder's own size |
| Optical viewfinder | **No claim** | The emulator has no optical path; the bright frame's behavior is unknown |

`X100T_FRAMING=0` builds the image without it. This is the default *proposed for emulator work*. No camera image is made.

## 2. Evidence

Eighteen framing runs and eighteen without, on builds 10 and 11 (`reports/m86_tools/framing_matrix.py`,
`reports/m86-prov/framing/matrix.json`). Boxes are x, y, width, height of the live area.

| Ratio | LCD expected | LCD measured | Finder expected | Finder measured |
|---|---|---|---|---|
| 3:2 (stock) | (0, 0, 720, 480) | (2, 2, 716, 476) | (0, 43, 1024, 682) | (3, 46, 1018, 676) |
| 16:9 (stock) | (0, 37, 720, 405) | (2, 37, 716, 405) | (0, 96, 1024, 576) | (3, 96, 1018, 576) |
| 1:1 (stock) | (120, 0, 480, 480) | (120, 2, 480, 476) | (128, 0, 768, 768) | (128, 3, 768, 762) |
| 65:24 | (0, 107, 720, 266) | (2, 107, 716, 266) | (0, 194, 1024, 379) | (3, 194, 1018, 379) |
| 4:3 | (40, 0, 640, 480) | (40, 2, 640, 476) | (57, 43, 910, 682) | (57, 46, 910, 676) |
| 5:4 | (60, 0, 600, 480) | (60, 2, 600, 476) | (85, 43, 853, 682) | (85, 46, 853, 676) |
| 17:6 | (0, 112, 720, 255) | (2, 112, 716, 255) | (0, 203, 1024, 362) | (3, 203, 1018, 362) |
| 2.35:1 | (0, 86, 720, 307) | (2, 86, 716, 307) | (0, 166, 1024, 436) | (3, 166, 1018, 436) |
| 7:6 | (80, 0, 560, 480) | (80, 2, 560, 476) | (114, 43, 796, 682) | (114, 46, 796, 676) |

* Stock's own picture has a 2-pixel edge on the LCD and a 3-pixel edge in the finder. The added ratios keep the same edge.
* In every pair, the JPEG and RAF are byte-identical with framing on and off, and playback shows the same picture.
* A half-press keeps the area. The finder's half-press picture is inset a further 1 to 3 pixels, in stock ratios too.
* Without framing, all six added ratios show stock's whole 3:2 field.
* The -Oz image gives the same screens in all eighteen comparisons.

## 3. OFF, BLACK, LINE and SEMI-TRANSPARENT

| Mode | State |
|---|---|
| OFF | Works (a build choice today) |
| BLACK | Works, LCD and finder |
| LINE | **DEFERRED** |
| SEMI-TRANSPARENT | **DEFERRED** |

BLACK uses a stock window that can only show or hide the live picture. A line or a dimmed border has to be drawn on the display layer, and
no drawing path that appears on this screen has been found (B-15). A menu choice between modes waits for that.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
