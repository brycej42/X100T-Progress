# X100T M73 — half-step tone, RAW+JPEG and RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track A. Experimental build 4. **Status: RAW+JPEG re-qualified on plan-d; RAW CONVERSION keeps M72's integer limitation; capability B (explicit fractional selection during development) investigated, not implemented.**

## RAW+JPEG on plan-d

M72 established "RAW samples unchanged" on plan-b, before keys 200–224 were mixed. Group `raw` reran it on plan-d: stage G FINE+RAW at 1/500 s, f/8, ISO 200, scene `m70-tone`, plus a stock stage A shot. Output `reports/m73-prov/raw-pland.txt`; CFA through `reports/m70_tools/shutter.py`.

| Run | CFA sha256 | JPEG vs `m73-q-r-hl+1` |
|---|---|---|
| `m73-q-r-hl+1` | `0756e004…` | — |
| `m73-q-r-hl+1.5` | `0756e004…` | max 6 |
| `m73-q-r-sh-1` / `-sh-1.5` | `0756e004…` | max 29 / 43 |
| `m73-q-r-b-hl+1-sh-1` / `-b-hl+1.5-sh-1.5` | `0756e004…` | max 29 / 43 |
| `m73-q-r-a-hl+1` (stock, stage A) | `0756e004…` | **0** |

* The RAW sensor data is **identical** in all seven: half steps and both tones change only the developed JPEG. The RAF files differ (metadata and the embedded preview), not the CFA.
* The stock and mod JPEGs at integer +1 are byte-identical in pixels.
* All seven gain tables equal the definition (`reports/m73-prov/measure/raw.json`).
* Not covered by this result: the brighter pair `m73-k-raw-pc-b` / `-pd-b`, whose CFA differed in 5.27% of samples between plan-c and plan-d (X100T_M73_TONE_TABLE_VARIANTS.md). That difference is between two plans, not between half steps of one plan, and its mechanism is not isolated.

## A. Capture-time fractional setting

Unchanged from M72: the RAF's maker note records the stock integer (the anchor), and no field holds the half step. RAW CONVERSION AS SHOT therefore develops the anchor. **AS SHOT does not reproduce the fractional-tone JPEG.** No RAF format change was made, and no RAF was modified.

## B. Explicit fractional selection during development (investigated)

* The conversion settings live in the per-conversion block 0xcbf34c, written by stock's commit 0x1074668 (M65). It is temporary state that ends with the conversion, so a conversion-only half value would need no RAF metadata.
* The mod already marks development: `x100t_fx_tone_suspended` is set for RAW development, and the M72 mixer then leaves every lookup at the anchor (`m72-p4-ct-hl+1.5`: 1 suspended, 0 mixed).
* So B is feasible in outline: half rows on RAW CONVERSION's HIGHLIGHT / SHADOW TONE rows, a conversion-only half value that is cleared when the conversion ends, and the mixer reading that value instead of the live one while suspended.
* **Not implemented.** The conversion rows' setting IDs, their commit offsets in 0xcbf34c and the point where the conversion ends were not traced in M73. Live fractional settings are still not applied to development, and shooting settings are untouched.
* **Next experiment:** trace RAW CONVERSION's HIGHLIGHT TONE commit (as M65 did for FILM SIMULATION at 0x2d9), then prototype the conversion-only value in an experimental plan.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
