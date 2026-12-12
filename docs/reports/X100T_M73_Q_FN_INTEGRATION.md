# X100T M73 — half-step tone through Q with the command dial

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track B. Experimental build 4, stage G (plan-d), scene `m70-tone`, ISO 200, DR100, 1/500 s f/8 (SHADOW alone at 1/125 s). Input: Q button, selector and `ROT:command_dial:n` (X100T_M73_COMMAND_DIAL.md). **Status: native Q fractional-tone adjustment verified in the experimental emulator.**

## Checks per run

For every run, after leaving Q and before the shot: stock's HIGHLIGHT / SHADOW inputs (0xca2d34 / 0xca2d38) and the mod's half values (`x100t_fx_values[20..21]`, 0x5f2c50). At the shot: the programmed gain table (bus watch FFF44000–FFF46100) against the independent half-step definition for all variants (`reports/m73_tools/measure.py`, `reports/m73-prov/measure/q-settings.json`). Display: the Q tile before exit.

| Run | Dial input | Stock input | Half values | Gain table | Display |
|---|---|---|---|---|---|
| `m73-c-q-hl+1.5` | H-Tone, 3 left | 1 (+1) | 4, 0 | = +1.5 definition | "+1.5" (`reports/m73-prov/q/q-hl+1.5-before-exit.png`) |
| `m73-c-q-hl-0.5` | 1 right | 3 (−1) | 2, 0 | = −0.5 | — |
| `m73-c-q-hl+2` | 4 left | 0 (+2) | 0, 0 | = +2 (integer) | — |
| `m73-c-q-sh-1.5` | S-Tone, 3 right | SH 4 (−2) | 0, 1 | = SH −1.5 | — |
| `m73-c-q-b-hl+1.5-sh-1.5` | both | 1, 4 | 4, 1 | = HL +1.5 / SH −1.5 | both tiles (`q-hl+1.5-sh-1.5-before-exit.png`) |
| `m73-c-q-back-hl+1.5` | 3 left, leave with BACK | 1 | 4, 0 | = +1.5 | BACK leaves Q with the dialed value kept (stock's own BACK behavior on its tiles was not compared) |
| `m73-c-q-from1.5-hl+1` | menu +1.5, then 1 right in Q | 1 | **0**, 0 | = +1 | stale half cleared |
| `m73-c-q-from1-hl+1.5` | menu +1, then 1 left | 1 | 4, 0 | = +1.5 | — |
| `m73-c-q-wrap-hl-2` | 5 left from 0 | 4 (−2) | 0, 0 | = −2 | wrap +2 → −2 |
| `m73-c-q-a-hl+1`, `-a-hl-1` | stage A (stock), 1 step | 1 / 3 | — | = +1 / −1 | stock integer steps |

All 11 gain tables equal the definition at variant 1, block 0. In each run the value shown in Q before exit, the stored state and the captured gain table agree. No displayed value differed from the captured rendering.

## Custom settings and cold boot through Q

| Run | Input | Result |
|---|---|---|
| `m73-s-c1-from1.5-hl0` | menu +1.5, then Q's first tile (SELECT CUSTOM SETTING) one right turn | stock 0, half 0: the recalled custom setting replaced the tone and cleared the half value; gain = 0. The recall shown is the first right step from BASE (the probe saw C1 there) |
| `m73-s-cold-q-hl+1` | cold boot with the M72 FXSETS pair of a +1.5 run, then 2 left turns | stock +1, half 0: the dial's +1 clears the restored half |
| `m73-s-cold-q-hl+1.5` | same card, 3 left turns | stock +1, half 4: +1.5 |
| `m73-s-cold-hl0` | same card, no input | stock 0 (the emulator boots stock settings fresh), half 4 restored from FXSETS: **not in effect** (anchor +1 ≠ 0), gain = 0, nothing shown |

The last row is M72's documented limitation (a stored half value takes effect only while stock holds its anchor). In the emulator, stock's own settings are not carried across boots, so a cold boot here does not reproduce a camera that keeps both.

## Limits

* The dial was exercised on H-Tone, S-Tone and SELECT CUSTOM SETTING only.
* Half labels are clipped at the tile edge (cosmetic).
* Physical dial behavior is not verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
