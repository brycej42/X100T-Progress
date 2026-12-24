# X100T M87 — A coarser LARGE grain, studied

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **The grain in the image did not change.** M86 found that LARGE is only modestly coarser than SMALL. M87 asks, on the computer
only, how much coarser it could be without more memory. Everything in this report is **HOST-ONLY**.

## 1. What was compared

`reports/m87_tools/grain_study.py` runs the grain engine's own random source and filters on a flat gray field and measures how alike
neighboring pixels are. A value nearer 1 means larger clumps.

| Layer | 1 pixel apart | 2 pixels | 3 pixels | Strongest repeat |
|---|---:|---:|---:|---:|
| SMALL, as built | 0.46 | 0.06 | 0 | 0.06 |
| LARGE, as built | 0.65 | 0.16 | 0 | 0.07 |
| LARGE's filter applied twice | **0.78** | **0.38** | 0.10 | 0.08 |
| A wider 3 × 3 filter, once | 0.65 | 0.23 | 0 | 0.07 |
| The wider filter, twice | 0.81 | 0.44 | 0.15 | 0.09 |
| The wider filter, three times | 0.86 | 0.56 | 0.27 | 0.12 |

Upstream measured 0.76 at one pixel on an X100VI (its LARGE). Applying the present filter **twice** comes closest, needs no new table and no
new lasting memory, and shows no repeating tile. The figures differ from M86's because M86 measured finished JPEGs and this study
measures the layer before compression.

Pictures: `reports/m87-prov/grain/sheet.png` (computer-made, not from the emulator).

## 2. Why it is not in the image

* The change belongs in the grain engine, which is Taylor Chapman's work and is kept byte-identical here. A trial build that touched it was
  withdrawn the same day; the engine file again equals its sealed copy, and the withdrawn image is kept in
  `reports/m87-prov/withdrawn`.
* The upstream route to larger grain (a private upstream change, a private upstream change) needs a 101,696-byte store. The free space is about 16,000 bytes.
* Whether a coarser LARGE **looks better** is a judgment for a photographer, not for a correlation figure.

## 3. The other questions

| Question | Answer |
|---|---|
| SMALL | unchanged |
| ACROS's own fine grain | preserved: LARGE is added to it (M86, unchanged code) |
| GRAIN OFF | byte-identical pixels, unchanged |
| GRAIN AUTO | a rule on paper only. The emulator models neither sensor noise nor noise reduction (B-02), so it cannot be judged |
| Upstream a private upstream change chroma change | not applied; measured on another body |

| # | Question | Class |
|---|---|---|
| 76 | Grain improvements adopted? | HOST-ONLY (one workable route found; none adopted) |
| 77 | AUTO grain verified photographically? | BLOCKED (B-02) |
| 78 | ACROS fine grain preserved? | VERIFIED (engine byte-identical) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
