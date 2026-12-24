# X100T M85 — Photographic review: films, chroma and grain PRs

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. Upstream records were read through the read-only GitHub API and saved under `reports/m85-prov/upstream/`
(`prNNNN.json`). No upstream code was copied into the X100T mod in M85.

## 1. Films

**The 20 films are preserved.** M85 changed no film source, table or film-processing file. The final regression's film
suites pass on the frozen default (X100T_M85_FINAL_REGRESSION.md).

**a private upstream change (merged 2026-12-16, 1a7dee77) is NOT applied, as instructed.** Its (Cr 0.88, Cb 0.84) correction is keyed by the
upstream registry and acts on the live (sRGB) recipe only: live view and movie. Its stills use the working layout
unscaled. Calibration on X-E2S is not X100T evidence.

## 2. Grain PRs, each evaluated separately

| PR | State | What it does | X100T decision |
|---|---|---|---|
| a private upstream change (8fc58b86) | merged 2026-12-17 | LARGE from a 256×256 store, 128-px regions, 4-px seams; one planned buffer of 101,696 B held while LARGE is chosen; core-1 renewal | **Not adopted.** 101,696 B is more than the 21,252 B of headroom in the fixed 327,680-byte allocation, and a planned buffer would be a new memory region. |
| a private upstream change (00841c55) | open | SMALL and LARGE both from the store; kernels refit from X-E2S camera sittings ("tuned3"); the X70 keeps its own taps | **Not adopted.** Stacked on a private upstream change (leases), which M85 does not adopt, and calibrated on X-E2S and X70, not the X100T. |
| a private upstream change (fc562b65) | open | ACROS keeps its built-in white grain beside LARGE, from X100VI conversions | **Not adopted.** Stacked on a private upstream change and on the store. The X100VI finding is reference only. |
| a private upstream change (473d1252) | open | GRAIN EFFECT AUTO as an ISO-keyed strength at the menu's SIZE | **Not adopted.** Stacked on a private upstream change. |

**OFF output is unchanged.** No grain source changed in M85, and the regression's grain OFF checks pass on the frozen
default.

## 3. SMOOTH SKIN

SMOOTH SKIN stays **UNEXERCISED** on natural portraits. M85 has no legitimate natural portrait input, and synthetic
faces are not evidence for it.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
