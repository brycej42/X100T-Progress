# X100T grain engine design

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Original design inspired by the X100VI controls. Not a measured Fujifilm algorithm. Source: `src/x100t_dev/grain_engine.py`. Tests: `tests/test_grain.py`.

## Controls

Strength: Off, Weak, Strong. Size: Small, Large. Independent. Off returns the input unchanged.

## Method

1. **Noise.** Counter hash of line, column and seed gives signed 8-bit white noise. Any line band can be made alone, so the output does not depend on how work is split.
2. **Size.** Separable binomial-style integer kernels: `1 2 1` for Small, `1 4 7 9 7 4 1` for Large. No value is replicated across blocks.
3. **Normalize.** A fixed Q-format gain gives both sizes the same variance.
4. **Weight.** 256-entry Q8 table by luma: a parabola with a floor. **Hypothesis only.**
5. **Apply.** `y + (grain × weight × strength) >> 20`, saturated to 0–255. Written to Y0 and Y1 only.

No floating point runs per pixel. The one float calculation is a per-size constant made once at import, which a port would store as a number.

Chroma bytes and line padding are never written. Pitch is explicit. Work runs in 128-line bands.

## Measured on a flat gray plane

| Setting | Std | Lag 1 | Lag 2 | Lag 3 | Lag 4 |
|---|---|---|---|---|---|
| Weak / Small | 2.00 | 0.65 | 0.17 | 0.00 | 0.00 |
| Weak / Large | 2.00 | 0.87 | 0.62 | 0.34 | 0.14 |
| Strong / Small | 3.96 | 0.66 | 0.17 | 0.00 | 0.00 |
| Strong / Large | 3.97 | 0.89 | 0.63 | 0.35 | 0.14 |

## Direction

Keep this engine as the host reference. For any ARM work, Taylor's template-and-table structure is the better design, and it may now be adapted locally. See `X100T_GRAIN_RESEARCH.md`.

## Limits

- Strengths, the luminance curve and kernels are choices, not measurements.
- Grain ignores ISO and film for now.
- Large is smooth filtered noise. Irregular clusters and density are not modeled.
- The Python model is a reference. There is no ARM version yet.
- Noise is keyed by position and seed, so every frame with one seed has the same pattern. A real design needs a per-frame seed.
