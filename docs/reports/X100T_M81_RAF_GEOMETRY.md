# X100T M81 — RAF geometry preservation for the wide aspects

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15/16. Approved emulator and runner for captures (FINE+RAW, native keys); experimental build 4, stage G, plan `reports/m81-prov/plan-m81` for RAW CONVERSION. Desktop RAW development not exercised. No camera.

**Classification: PARTIAL.**

* The guarded RAFData transform is **VERIFIED in the emulator**: wide added aspects carry stock 16:9's letterbox form, and every other RAF is unchanged.
* **Developed geometry is not retained** in emulator RAW CONVERSION. Stock's own 16:9 RAF develops to 4896×3264 there too, so the emulator cannot show whether the X100T honors RAFData's crop when developing. Desktop and camera development are UNEXERCISED.
* Opt-in: `X100T_RAF_GEOMETRY=1`. The default build does not install it.

## 1. X100T RAFData (measured, `reports/m81_tools/rafdata.py`)

Ten metadata records (0x100, 0x110, 0x111, 0x112, 0x113, 0x130, 0x131, 0x141, 0x9650, 0xC000), 22,096 B. RAFData is the tenth (tag 0xC000, 21,984 B):

| Offset | Field |
|---|---|
| +0 | header 0x01530000 (V1) |
| +4 | sensor 4936, 3296, 4944 (as the X70) |
| +0x10 | seven crop pairs (width, height) |
| +0xd4 | aspect code byte: 1 3:2, 2 16:9, 3 1:1 |
| +0x11e8 | a word that varies by aspect (0xfde5 / 0xfdf4 / 0xfe0f; meaning unknown, left alone) |
| +0x12b0 | time string |
| **+0x1388** | JPEG height, width (the X70 V1 has them at +0x16f8; M80's report was wrong for the X100T) |

* **Stock 16:9** (`m81-raf-l169`): pairs 1, 2, 4, 5, 6 = (4896, 2754); pairs 0 and 3 stay (4896, 3264); JPEG (2760, 4896); code 2.
* **Stock 1:1:** pairs 2, 5, 6 = (3264, 3264); code 3.
* **Before M81**, an added aspect's RAFData was identical to 3:2 except the clock.

## 2. The transform (`mod/x100t_raf_geometry.c`)

* Adapted from a private upstream change (Christopher Rudmin, `aspect-ratio/raf.c` (private source) at `4edb3aab`): the idea of rewriting RAFData in place as stock 16:9 does, with no eleventh record. Addresses, offsets and guards are the X100T's.
* **Hook:** the BL at `0x1cb5d18` in `metadata_write_raf_tags` (`0x1cb5cf8`) to `raf_write_tag_records` (`0x1ca7998`, tag list `0x1cbb5e8`, count 10). The stock word is verified before the write. Stock writes the records, then the hook checks them.
* **Rewrites only when every guard holds:**
  * an added aspect wider than 3:2 is set (`x100t_shape_current`);
  * RAFData is the last record and ends the directory exactly;
  * header V1, length ≥ 0x1390, sensor 4936/3296/4944, code 1, pairs all (4896, 3264), JPEG 3:2;
  * the ratio's JPEG crop (`x100t_shape_bounds`) keeps the JPEG width.
* **Writes:** pairs 1, 2, 4, 5, 6 = (4896, crop height at stock's 2-row step); JPEG height = the JPEG crop height; code 2. Nothing else moves: directory, lengths, preview, thumbnail and sensor data are unchanged.
* **Refusals, in `x100t_raf_report`:** 1 stock or narrower aspect, 2 length or header, 3 sensor, code, frame or JPEG, 4 pairs differ, 5 JPEG crop, 6 crop height, 7 no final RAFData.
* **First version (v1, kept as evidence in `reports/m81-prov/raf/v1`, `m81-raf-v1-*`):** it also required the shape report to show the JPEG already cropped. Every wide capture refused with reason 5: the RAF records are written before the JPEG's crop (v2's report words 4–5 read 0 crops at RAF time). v2 removed that requirement.

## 3. Captures (v2, `m81-raf-*`)

| Aspect | Report (calls, rewrites, refusal) | Pairs 1/2/4/5/6 | JPEG field | Code |
|---|---|---|---|---|
| L 65:24 | 2, 2, 0 | 4896×1808 | 1808, 4896 | 2 |
| L 17:6 | 2, 2, 0 | 4896×1728 | 1728, 4896 | 2 |
| L 2.35:1 | 2, 2, 0 | 4896×2084 | 2080, 4896 | 2 |
| M 65:24 | 2, 2, 0 | 4896×1808 | 1280, 3456 | 2 |
| S 17:6 | 2, 2, 0 | 4896×1728 | 880, 2496 | 2 |
| L 3:2, 4:3, 7:6 | 2, 0, 1 | unchanged | unchanged | 1 |

For 2.35:1 the sensor crop (2084, 2-row step) and the JPEG crop (2080, 8-row step) differ by 4 rows. Stock 16:9 differs the same way (2754 against 2760).

Host tests: `tests/test_m81_raf_geometry.py` (20 tests).

## 4. RAW CONVERSION (stage G, plan-m81)

| Run | RAF | Developed |
|---|---|---|
| `m81-gconv-g-l6524` | rewritten 65:24 | 4896×3264, SHA `b1d8b828…` |
| `m81-gconv-s-l6524` | stock RAFData (v1 capture) | 4896×3264, **identical** |
| `m81-gconv-g-l176`, `-l235`, `-m6524` | rewritten | 4896×3264 |
| `m81-gconv-g-l32` | 3:2 | 4896×3264 |
| `m81-gconv-G-l169` | **stock 16:9** | **4896×3264** |

In the emulator, stock RAW CONVERSION develops the full sensor frame whatever RAFData says, its own 16:9 included. The stage-A twin of the 16:9 run ended in stock supply-off before converting.

The approved runner cannot enter RAW CONVERSION (M62's "JPEG marker prefix is invalid"); its six attempts (`m81-rafc-*`) are kept as evidence of that limit, not as results.

Older RAFs and mixed cards: the transform only changes RAFs it writes, so earlier files are untouched; conversion of mixed cards was not separately run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
