# X100T M86 — Grain: measured, and a proposal for AUTO

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. The grain source is unchanged. M86 measures the layer the mod already makes and records what a better one would need.

## 1. The present layer, measured

Source: RAW CONVERSION JPEGs of one RAF, grain on minus grain off, luma, 4896 × 3264 (`reports/m86_tools/grain_metrics.py`,
`reports/m86-prov/grain/metrics.json`). JPEG rounding is included in every number.

| Setting | Strength (std, 0–255) | Neighbor correlation, 1 px | 2 px | Mean shift | Strongest repeat |
|---|---:|---:|---:|---:|---:|
| WEAK SMALL | 1.15 | 0.30 | 0.03 | −0.02 | 0.05 |
| WEAK LARGE | 1.12 | 0.48 | 0.08 | −0.03 | 0.03 |
| STRONG SMALL | 3.30 | 0.39 | 0.03 | −0.08 | 0.02 |
| STRONG LARGE | 3.27 | 0.59 | 0.11 | −0.08 | 0.02 |
| ACROS, STRONG SMALL | 3.26 | 0.39 | 0.03 | −0.08 | 0.02 |
| ACROS, STRONG LARGE | 3.23 | 0.59 | 0.11 | −0.08 | 0.02 |

* **Strength follows tone.** STRONG is 4.4 in deep shadows (luma 32–63), 3.3 in midtones and 1.9 in highlights.
* **No visible tiling** in a 1,024-pixel window: nothing repeats above 5%.
* **No brightness shift:** at most 0.08 of 255.
* **SMALL and LARGE differ, but modestly.** LARGE is coarser between neighbors; both are gone by 4 pixels. That is the
  weakness worth improving.
* **ACROS gets the same layer** as a color film (within 2%).

## 2. Improvements reviewed

| Upstream | Finding | Decision |
|---|---|---|
| a private upstream change, a private upstream change: SMALL and LARGE from one 256 × 256 store | Would give LARGE a clearly larger cell | **Not adopted:** 101,696 B; about 20,000 B remain in the fixed region |
| a private upstream change: ACROS keeps its own white grain beside LARGE | Measured on X100VI photos: LARGE is added to ACROS's grain, not put in its place | The mod already adds; no change |
| a private upstream change: AUTO | Below | Host proposal only |

## 3. GRAIN AUTO (proposal, HOST-ONLY)

Upstream's owner-approved rule for another body: SIZE stays the photographer's choice; AUTO sets only the strength, by ISO.

| ISO | 100–400 | 800 | 1600 | 3200 | 6400 and above |
|---|---:|---:|---:|---:|---:|
| Share of WEAK | 0 | 0.5 | 0.625 | 1.0 | 1.25 |

On the measured WEAK SMALL layer that is a standard deviation of 0, 0.57, 0.72, 1.15 and 1.44. The rule is not built and **not
verified for the X100T**: the emulator does not model sensor noise or noise reduction (B-02), so no ISO-dependent look can be
judged here.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
