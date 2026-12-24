# X100T M81 — native CROP of 3:2 and 65:24

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Experimental build 4 through the M80 supervisor (`m60/qual80`), stage G, plan `reports/m81-prov/plan-m81` (playback hooks and RAF geometry), every action by native keys, as M78's `m78-c2-crop-*` with the menu rows the M81 hooks give. No camera.

**Classification: VERIFIED in the emulator** for the centered three-step zoom on L 3:2 and L 65:24. Other zoom levels, box positions, M/S sources and the other added aspects are UNEXERCISED.

## 1. Runs

FINE+RAW shot, playback, PLAYBACK MENU (it opens on RAW CONVERSION for both, because the hooks admit the listed 65:24 size), two rows down to CROP, OK, command dial +1 three times (the zoom bar moves), OK (REC OK?), OK, wait for the second JPEG, save.

| Run | Source | Crop screen | Output | Exif |
|---|---|---|---|---|
| `m81-g-crop-32` | 4896×3264 | 3:2 box | DSCF0002 **3456×2304** (M class) | 3456×2304 |
| `m81-g-crop-6524` | 4896×1808 | the 65:24 frame in the navigator with a 3:2 box (s37); "640 REC OK?" (s38) | DSCF0002 **768×512** (640 class) | 768×512 |

M78 could not open CROP on 65:24 at all ("returns to playback without the CROP screen"); with the M81 hooks it opens and completes.

## 2. Pixel correspondence (`reports/m81-prov/crop/measure.json`, `reports/m81_tools/crop_measure.py`)

For each output, source windows of the output's aspect were scaled to it and compared at 1/4 scale:

| Source | Best centered window | PSNR | Free search |
|---|---|---|---|
| 3:2 | (608, 406)–(4288, 2860): 3680×2454, centered | **41.62 dB** | (576, 384)–(4288, 2858), 26.2 dB, center within 16 px |
| 65:24 | (1416, 216)–(3480, 1592): 2064×1376, centered | **39.02 dB** | locked onto a shifted window of the chart's repeating grid (24.4 dB) |

Both crops are centered windows at the dial's zoom, scaled without distortion (the target's circles stay round, `reports/m81-prov/crop/out6524.png`). The 65:24 window is height-limited (1376 of 1808 rows), so stock chose the 640 output class.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
