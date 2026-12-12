# X100T M70 — HIGHLIGHT and SHADOW TONE: stock characterization, representation, extended values

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A. Experimental emulator, sensor-side scenes (X100T_M70_SENSOR_SCENE_VALIDATION.md). Data:
`reports/m70-prov/measure/tone-1of125.json`, `tone-1of500.json`, `isp-words.json`.

**Result: stock tone is fully characterized and traced to its first processing representation. Extended half steps are
NOT implemented:** FujiMod's definition of −1.5, −0.5, +0.5 and +1.5 is not documented in any source read, and the
stock representation does not define it.

## 1. Stock rendering (m70-tone, PROVIA, 1/125 f/8, G channel of the 21-step wedge)

Wedge inputs (sRGB): 0, 12.75, 25.5, …, 255. The cell field reads back for every run (HL at 0xca2d34, SH at 0xca2d38:
enum 0 = +2 … 4 = −2).

| Setting | Output, steps 0–15 (16–20 are 255 in every run) |
|---|---|
| HL −2 | 0 4 21 49 83 113 138 157 171 186 202 218 232 242 248 254 |
| HL −1 | 0 4 21 49 83 113 138 160 178 195 212 226 238 246 250 254 |
| HL 0 | 0 4 21 49 83 113 139 164 186 204 220 232 242 248 252 255 |
| HL +1 | 0 4 21 49 83 113 139 169 195 213 227 238 245 250 253 255 |
| HL +2 | 0 4 21 49 83 113 140 175 204 222 234 242 248 252 254 255 |
| SH −2 | 0 11 40 69 94 114 139 164 186 204 220 232 242 248 252 255 |
| SH −1 | 0 7 30 60 89 114 139 164 186 204 220 232 242 248 252 255 |
| SH +1 | 0 3 14 38 75 112 139 164 186 204 220 232 242 248 252 255 |
| SH +2 | 0 1 9 27 65 110 139 164 186 204 220 232 242 248 252 255 |

* **HIGHLIGHT TONE** changes only the segment above output ≈ 139: positive is harder, so whites are reached sooner.
* **SHADOW TONE** changes only the segment below it: positive deepens shadows, negative lifts them.
* The 1/125 frame clips 46–53 % (scene white about two stops over).
* At 1/500 (white at output ≈ 130) HIGHLIGHT TONE has no visible effect and SHADOW TONE still does. So the split is in the signal domain, not at an output level.
* The composed scene (m70-nature) agrees: the gray card goes 174 → 192 → 210 from HL −2 to +2 (it lies above the split at 1/125), and SH ±2 leaves it unchanged.
* Repeatability: m70-t-hl0-repeat is byte-identical to m70-t-hl+0.

## 2. Conversion path

* **Setters store only the enum.** The HL setter 0x903a4c compares, logs (0x918008) and stores r4 at ui_input + 0x630 (0xca2d34). The SH setter 0x903abc does the same at + 0x634. 0x8a1600 only calls 0x8b51c0.
* **The cache holds the enum too.** The event-0x50 cache (0x107df0c → 0x152f3f4 / 0x152f420, M68) holds the enum as well.
* **The DRAM-dump diff was inconclusive.** Diffing full DRAM (five 512 MiB dumps per setting, `trace.py`, qual70x) gave 1,352 HL and 2,431 SH candidate words. Almost all were menu and heap churn, and the method alone did not isolate a derived table. The run is kept as a failed method.
* **The representation was read from the still engine.** The still processor's register file after each shot (qual70i/j, `isp_words.py`) gave the answer.

## 3. First verified processing representation: the still gain table

Only FFF44108–FFF44130 change with HIGHLIGHT or SHADOW TONE. No other still-engine register changes. These are ten words, twenty 16-bit control values. They match the X70's documented still gain table (`FFF44104`–`130`, control `FFF44100`), which the X70 research names as where highlight and shadow tone act.

| Value | FFF44108 | 10C | 110 | 114 | 118 | 11C | 120 | 124 | 128 | 12C | 130 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base (0/0) | 02fe026c | 0362033e | 037c0374 | 037e037e | 036a0372 | 034e0356 | 03240340 | 03000312 | 02d602dc | 02a002c8 | 0200022e |
| HL −2 | = | = | = | = | = | = | 03040340 | 028602a8 | 02360234 | 02620242 | 02000214 |
| HL −1 | = | = | = | = | = | = | 03140340 | 02bc02d4 | 02840280 | 028a0286 | 02000222 |
| HL +1 | = | = | = | = | = | = | 03360340 | 03560366 | 0324034a | 02b00304 | 02000236 |
| HL +2 | 02ea026c | = | = | = | = | = | 03540340 | 03c203d0 | 036803c4 | 02be0338 | 0200023c |
| SH −2 | 05c40548 | 05c405e4 | 05560590 | 049e0518 | 03f0043c | 0346035e | = | = | = | = | = |
| SH −1 | 04160386 | 04740468 | 045e0470 | 04160446 | 03b203dc | 034a035a | = | = | = | = | = |
| SH +1 | 0204019e | 02840258 | 02b402a0 | 02e402c4 | 031402fc | 0356034e | = | = | = | = | = |
| SH +2 | 014e010c | 01d801a6 | 020c01f4 | 02460220 | 02b4027e | 03660338 | = | = | = | = | = |

FFF44100 = 1 and FFF44104 = 0x000c0e06 in every run. NR runs leave the table at base.

The emulator's film law consumes these as Bézier control points (`emulator-imaging/src/film.rs`, group 0x304 × 11 in the live-bank layout). That is why the images respond.

## 4. Extended values (−1.5, −0.5, +0.5, +1.5)

**Not implemented.** The reasons:

* FujiMod's TONE page states only that these values exist (reading notes `reports/m66-prov/fujimod-manual-notes.md`). No source read defines how they are rendered. the private upstream repository at `<private rev>` has no tone-extension mod or research note defining them.
* The stock control values step unevenly. FFF44124's low half moves 0x2c, 0x3e, 0x54 and 0x6a per level from −2 to +2. So no unique "half step" follows from the stock tables, and a midpoint or any other interpolation would be our invention.
* The constraints forbid forcing values into stock enums, and forbid representing a global contrast change as FujiMod extended tone.

**What a port needs:**
1. FujiMod's definition of the half steps (source or documentation, with permission).
2. A hook at the X100T's still-engine word upload. Its writer is not located (X100T_M70_NOISE_REDUCTION.md §4).
3. Native rows for the four values in SHOOTING MENU, Q, recipes and RAW CONVERSION.

Highlight and shadow would succeed or fail separately; both are blocked on item 1.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
