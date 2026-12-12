# X100T M64: WB SHIFT across films

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. **Status: VERIFIED on the approved emulator (native input, captured photographs). No code was changed: nothing needed correcting.** Classification: **native camera feature, emulator-verified** for every film tested. Not verified on a camera. Upstream `fb4c915358` was not used: it is absent locally, and nothing was fetched.

## 1. Method

**Runs:** `reports/m64_tools/wb_jobs.py`, stage `wb` of `reports/m64_tools/runs.py`. One full boot of the approved emulator per film, `--native`.

**Scene:** the camera-side reference scene (`test_chart.film_scene`, scale 0.67), entering before the film simulation. M63 used a near-white frame, which clipped. This one holds:
- twelve gray steps;
- the 18 patches: skin light, medium and dark; red, green and blue; orange and yellow; sky and cyan; neutral 20, 50 and 80.

**Settings:** each card holds six recipes, all with the film, DR100 and DAYLIGHT white balance. The white balance is fixed so automatic white balance cannot absorb the shift. The recipes differ only in WB SHIFT:

| Recipe | WB0 | WB1 | WB2 | WB3 | WB4 | WB5 |
|---|---|---|---|---|---|---|
| Shift | (0, 0) | R+6 | R−6 | B+6 | B−6 | R+6 B−6 |

Each recipe is applied from the RECIPES list by native keys, and one frame is shot after each. The mod writes the shift to stock's per-white-balance settings (0x1b1 and 0x1b2 for DAYLIGHT).

**Films:**
- Stock controls: PROVIA, ASTIA, CLASSIC CHROME.
- Added films: ETERNA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE.
- A card film: `FUJIMOD/FILMS/200.JSN`, base classic-chrome.
- ACROS.

**Measure:** `reports/m64_tools/wb_check.py`, giving `reports/m64-prov/wb-check.txt` and `.json`.
- Mean RGB in the scene's own regions; the response is ln(R/G) and ln(B/G) relative to the WB0 frame. This separates the shift from each film's own cast and curve.
- Gray is the mean of the seven mid gray steps (3–9).

## 2. Results

**65 of 65 checks pass.** Every run completed with six shots, and every shifted frame differs from WB0.

**Color films, on gray (all nine):**
- R+6 raises R/G and R−6 lowers it, each more than it moves B/G. B±6 does the same for B/G.
- R+6 B−6 raises R/G and lowers B/G.
- Threshold: 2 % (0.02 in ln) in the shift's own direction.

**Response on gray, ln ratio change from WB0:**

| Film | R+6 (R/G) | R−6 (R/G) | B+6 (B/G) | B−6 (B/G) | Relative to PROVIA (R+, R−, B+, B−) |
|---|---|---|---|---|---|
| PROVIA | +0.225 | −0.294 | +0.168 | −0.300 | 1 |
| ASTIA | +0.207 | −0.275 | +0.174 | −0.318 | 0.92, 0.94, 1.04, 1.06 |
| CLASSIC CHROME | +0.185 | −0.236 | +0.119 | −0.188 | 0.82, 0.80, 0.71, 0.63 |
| ETERNA | +0.164 | −0.191 | +0.109 | −0.197 | 0.73, 0.65, 0.65, 0.66 |
| CLASSIC NEG. | +0.171 | −0.223 | +0.088 | −0.158 | 0.76, 0.76, 0.52, 0.53 |
| ETERNA BLEACH BYPASS | +0.104 | −0.115 | +0.064 | −0.112 | 0.46, 0.39, 0.38, 0.37 |
| NOSTALGIC NEG. | +0.200 | −0.274 | +0.142 | −0.263 | 0.89, 0.93, 0.85, 0.88 |
| REALA ACE | +0.214 | −0.263 | +0.176 | −0.303 | 0.95, 0.89, 1.05, 1.01 |
| 200.JSN (base classic-chrome) | +0.185 | −0.236 | +0.119 | −0.188 | 0.82, 0.80, 0.71, 0.63 |

**Reading the magnitudes:**
- The lower-saturation films respond less: ETERNA, CLASSIC NEG. and most of all ETERNA BLEACH BYPASS. This is expected, since the film's color matrix scales the shifted white balance.
- The card film's response equals its base CLASSIC CHROME's to three decimals. Its JPEG files differ in bytes (their recorded film), not in these region means.

**Other scene regions:** skin, cool (sky and cyan), low-key and highlight follow gray's direction for every single-axis shift on every color film. Exceptions:
- **Combined shift on saturated and warm patches:** R+6 B−6 does not move both ratios there on most films, because those patches already sit at a channel's limit, so one ratio cannot move further.
- **CLASSIC CHROME and 200.JSN:** R+6 on saturated patches.
- **NOSTALGIC NEG.:** its saturated and warm patches do not follow on several axes. Its curve compresses strong colors.

These are recorded in the JSON (`agree`). None is a check: the scene's saturated patches clip.

**ACROS:**
- Every shot stays exactly neutral: the largest |Cb−128| and |Cr−128| on any gray step is 0.0.
- The shift changes luma, as a color filter would. Mean mid-gray Y: WB0 122.7; R+6 129.5; R−6 115.3; B+6 123.7; B−6 121.0; R+6 B−6 128.1.
- This differs from M63's ACROS reading (no change), which was taken on a clipped near-white frame.

## 3. Not done

- No camera reference for the magnitudes: the emulator runs stock's own pipeline, but these values were not compared with a camera.
- Films not listed above (Velvia, PRO Neg. Hi and Std, MONOCHROME with filters, SEPIA, the other added films) were not run in M64. PROVIA, ASTIA and CLASSIC CHROME stand for the stock path. Every added film shares the same white-balance route.
- No physical camera run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
