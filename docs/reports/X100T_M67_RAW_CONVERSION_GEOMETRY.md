# X100T M67 — RAW CONVERSION geometry for every image size

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A of M67. Emulator only (experimental runner, build 4, `experimental/m63_loader/run.py`); no camera.

## Result

Stock X100T 1.11 RAW CONVERSION has no IMAGE SIZE row, and its main encode is always 4896 × 3264 (L 3:2), whatever
IMAGE SIZE the RAF was shot at. The M66 pass, which processes only the measured 4896 × 3264 geometry and counts
any other as skipped, therefore covers every conversion stock can make. No size was fabricated; the skip branch stays
as a bounds guard and was never taken.

| run | IMAGE SIZE of the shot | shot JPEG | shot main request (+0xa0 × +0xa4) | conversion JPEG | conversion request | marked / passes / skipped |
|---|---|---|---|---|---|---|
| m67-g-ctl | L 3:2 | 4896 × 3264 | 0x1320 × 0xcc0 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size1b | L 16:9 | 4896 × 2760 | 0x1320 × 0xac8 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size2b | L 1:1 | 3264 × 3264 | 0xcc0 × 0xcc0 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size3b | M 3:2 | 3456 × 2304 | 0xd80 × 0x900 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size4b | M 16:9 | 3456 × 1944 | 0xd80 × 0x798 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size5b | M 1:1 | 2304 × 2304 | 0x900 × 0x900 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size6b | S 3:2 | 2496 × 1664 | 0x9c0 × 0x680 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size7b | S 16:9 | 2496 × 1408 | 0x9c0 × 0x580 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |
| m67-g-size8b | S 1:1 | 1664 × 1664 | 0x680 × 0x680 | 4896 × 3264 | 0x1320 × 0xcc0 | 1 / 1 / 0 |

Evidence: `reports/m67-prov/checks/geometry.txt`, from `python reports/m67_tools/geometry.py RUN...` over the runs in
`m59-experimental/m60/qual67/`. Every conversion's begin log has the kind-1 start with request word 0xc0 = 0 and
width 4896; its plane is request + 0xa8 = 0x4b552280 in every run. The shot's packet (kind 1, request 0xc0 = 1) is
4896 × 3264 for every size: stock crops the encode through request +0xa0/+0xa4, not the sensor readout.

Plan: `reports/m67-prov/plan-beginlog`, a diagnostic build (`X100T_DIAGNOSTIC_BEGIN_LOG`, begin log at 0x5ddea0 and
begin dump at 0x5ddfa4). It is not the default build and is not shipped; the default plan has no diagnostic arrays.

## Failed attempts, kept

`m67-g-size1` … `m67-g-size8` waited R:400 after the conversion trigger; the emulated camera powered itself off
(NativeError: supply off: power hold FFF88084 bit 0 released for 100000 ticks) before SAVE. The `b` runs use R:300,
as M65/M66 did. The failed runs are kept under their own names.

## What this does not establish

* A converted JPEG's EXIF and preview were not compared with stock beyond pixel size.
* The camera has not run any of this. NO CAMERA EXECUTION.
