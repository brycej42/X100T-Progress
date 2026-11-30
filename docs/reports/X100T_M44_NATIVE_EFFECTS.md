# X100T M44: native halation, Color Chrome and FX Blue (2026-11-28)

**Classification:** emulator-native processing. Each effect is applied by ARM code in the emulated camera, on the still plane, before stock's encoder; none of it is host post-processing. Nothing is hardware-verified.

**Inventory status:** EMULATOR PARTIAL for all three, because of the interface defects in §4.

## Sources and permission

| Effect | Engine | Permission |
|---|---|---|
| Halation | Taylor Chapman's halation (`adapted/taylor/halation`) with our X100T adaptation (`adapted/x100t/halation`: RED color, row extraction) | Bryce, M44 |
| Color Chrome, FX Blue | Taylor Chapman's Color Chrome (`adapted/taylor/color-chrome`): tables from decoded X100VI 1.31 profiles | Bryce, M44 |
| Grain | Taylor Chapman's grain (`adapted/taylor/grain`) | Bryce, M43 |

The sources are built into the emulator mod unmodified and are not copied into our sources. Their SHA-256 values are in `records/m44-end`.

**Not claimed:** equivalence to Fujifilm's or FujiMod's processing. Halation's gains are Taylor's artistic settings, not film measurements. Color Chrome's law is fitted to the X100VI, not calibrated for the X100T.

## Controls (native rows, settings `0x3e0` and up, persisted in the mod's settings file)

| Row | Values | FujiMod 0.2.2 manual | Status |
|---|---|---|---|
| HALATION EFFECT > STRENGTH | OFF, WEAK, MEDIUM, STRONG | adds ULTRA | ULTRA **not shown**: the engine defines four strengths. BLOCKED |
| HALATION EFFECT > COLOR | WARM, RED, NEUTRAL | WARM, NEUTRAL, RED | all three work. The order differs from the manual; it is kept so values already saved on cards keep their meaning |
| HALATION SIZE | — | REALISTIC, MEDIUM, LARGE | **not shown**: the engine's radii are fixed, and the documented sizes are not defined in any local authorized source. BLOCKED |
| COLOR CHROME EFFECT | OFF, WEAK, STRONG | same | works |
| COLOR CHROME FX BLUE | OFF, WEAK, STRONG | same | works |

Every default is OFF.

## Results on the reference chart (`reports/m44-prov/effects.json`; crops in `reports/m44-prov/images/`)

Each run is compared with the chart's OFF run (L 3:2, PROVIA, fixed seed, pitch 9888 logged per shot).

**Halation:**
- glow appears only around clipped highlights; disc interiors change by under 3 luma;
- it grows with strength: in the ring 4–40 px beyond the 60 px disc, on dark ground, +63, +86 and +111 luma for WEAK, MEDIUM and STRONG;
- it depends on the surround: on mid gray the same ring gets +10, +16 and +26;
- it extends past 300 px at STRONG on dark ground.

| Color at STRONG | Ring luma | Ring Cb | Ring Cr |
|---|---|---|---|
| WARM | +111 | — | +46 |
| RED | +107 | −47 | +79 |
| NEUTRAL | +76 | 0 | 0 |

**Edges and detail:**
- At the hard white-to-black edge, the black side within 95 px gains **+131 luma** (dark and mid ground alike): a large white area is a large highlight, and its glow floods the adjacent black. The white side is unchanged.
- Fine gratings keep their modulation, so detail is not softened.
- Color Chrome and grain leave the edges unchanged.

**Color Chrome:** it lowers the luma of saturated colors in proportion to saturation, holding chroma and hue (changes ≤ 3 chroma, ≤ 3°). Neutrals and the gray steps are unchanged.

| Patch | WEAK luma change | STRONG luma change |
|---|---|---|
| red | −17 | −31 |
| blue | −19 | −35 |
| magenta | −11 | −22 |
| green | −7 | −14 |
| yellow | 0 | 0 |
| skin dark | −4 | −7 |

**FX Blue:**
- STRONG lowers the luma of blue (−43), magenta (−44), cyan (−33), green (−31) and sky (−27);
- red, yellow, orange, skin, foliage and neutrals are unchanged;
- blue's chroma drops by 7 and its hue moves 6°.

**Combined** (grain STRONG, halation STRONG WARM, Color Chrome STRONG, FX Blue STRONG): all four apply in one pass. The order is Color Chrome, then grain, then halation (`mod/x100t_still_effects.c`); no effect disables another.

**Cost, emulated** (from pass begin to pass end):

| Configuration | Pass time |
|---|---|
| OFF | 0.002 s |
| grain | 0.29 s |
| Color Chrome | 0.45 s |
| FX Blue | 0.40 s |
| halation | 0.68–0.83 s |
| all four | 1.49 s |

**Memory:**
- halation leases a working plane from stock's recording reservation (`lease_status` 0, the existing mechanism; `X100T_MEMORY_LEASE.md`);
- the tables live in the mod region, the unverified candidate region `[0x4D0000, 0x600000)`;
- emulator timing is not camera timing.

**Recall and persistence:**
- C2 (ACROS, halation STRONG RED) and C3 (CLASSIC Neg., Color Chrome and FX Blue STRONG) apply their effects on recall.
- Restart: see the handoff.
- The chart replaces the developed image, so the film from a recall does not show in these comparisons, by design.

## Interface (actual emulator screenshots: `reports/custom-run/m44-menu-screens/`)

**Matches stock:** the rows use stock's own node and record format, font, highlight, row height, icons and submenu arrows. MENU/OK opens; BACK cancels and returns a level; choice lists open on the current value.

**Defects (why these features are EMULATOR PARTIAL):**
1. **Tab overflow.** Stock SHOOTING MENU 5 already holds 7 rows. The four effect rows push HALATION, both COLOR CHROME rows and stock's WIRELESS COMMUNICATION onto a sixth page where no tab is highlighted. A single row would still overflow. A fix needs a placement inside an existing stock submenu, or a tab drawn by stock's renderer.
2. **Value position.** Single-value rows (COLOR CHROME EFFECT, FX BLUE) draw their value right after the label instead of right-aligned. On FX BLUE the value nearly touches the label. The cause lies in the cloned NOISE REDUCTION record and is not established.
3. **Nested pages** (GRAIN EFFECT, HALATION EFFECT) list their rows without current values; the values appear only in the choice list.
