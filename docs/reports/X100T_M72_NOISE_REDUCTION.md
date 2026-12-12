# X100T M72 — noise reduction model (bounded)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority F. **Status: no named NR mode is implemented or exposed.** The evidence below narrows what stock NOISE REDUCTION programs. It does not establish pixel behavior.

## New evidence: the three prepared M71 watches (run in M72)

The runs are in experimental build 4, stage A (stock X100T 1.11), scene `m70-tone`, 1/500 s f/8, ISO 200. Each bus transaction watch covers the still engine (FFF44000–FFF46100) and the live-view bank (FFF19000–FFF1A000). All three returned rc 0, with 0 transactions omitted. The comparisons were made with `reports/m72_tools/bus_diff.py`; the outputs are in `reports/m72-prov/m71-prepared/`.

| Comparison | Transactions | Addresses differing | What differs |
|---|---|---|---|
| shot NR 0 → NR +2 (`m71-w-shot-base` vs `m71-w-shot-nr+2`) | 1,897 / 1,897 | **3** | FFF44010 0x00960096 → 0x00fd00fd; FFF44014 0x00180096 → 0x001800fd; FFF44300 0x00010101 → 0x00000101 (bit 16 cleared). All from pc 0x97e034 |
| shot SH 0 → SH −2 | 1,897 / 1,897 | 12 | gain table FFF44108–11C (fields 0–11) and their live-view mirror FFF19304–318 |
| shot HL 0 → HL +2 | 1,897 / 1,897 | 12 | FFF44108, FFF44120–130 and mirror FFF19304, FFF1931C–32C |
| setting change NR +2 vs HL +2 (`m71-w-chg-*`) | 0 / 170 | — | **an NR change writes nothing** to either bank until the shot; an HL change rewrites the live-view bank at once |

Findings:

1. At the shot, stock NR (0 → +2) changes exactly three still-engine words: the two NR strength halfwords at FFF44010/14, and one enable bit in FFF44300. No other still-engine or live-view word changes. This confirms M70 on a second scene and exposure, with all transactions captured.
2. NR is applied **at shot time only**. Unlike HIGHLIGHT / SHADOW TONE, it has no live-view representation, so live view cannot preview it.
3. The live-view bank FFF19304–32C mirrors the gain table at the shot. The tone grid therefore drives both, and a half-step tone also changes live view after the next shot programming (observed in M72: `m72-*` runs, X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).

## Why no mode

* The emulator retains the still-engine spatial filter configuration but **does not apply it** (M71, `still.rs`: "Spatial filtering remains unmodeled"). An NR mode built on FFF44010/14/300 would change no emulator pixel, so its behavior cannot be established here.
* "LUMA NR OFF", "COLOR NR LOW", "SPECKLE NR ONLY" and "NR OFF" have register mappings that look plausible. By the brief, plausibility alone does not expose a mode, and none is exposed in the default mod.
* No generic blur is substituted for native noise reduction.
* The experimental emulator is not modified.

## What would establish one

* A camera capture pair, or an emulator model of the spatial filter, whose pixels follow FFF44010/14.
* The upstream source of 0x96 and 0xfd (the strength per NR level) in the firmware: still not found (M71).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
