# X100T M73 — command-dial input (blocker B-11)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track B. Experimental emulator (build 4) only. **Status: B-11 resolved. The command dial was already a modeled device input; the M72 harness did not use it. No emulator or executable was changed.**

## What B-11 said

M72 recorded: "the experimental emulator has no established command-dial input for changing fractional values through the Q menu". So Q half steps were displayed but never selected by dial.

## What exists

* The approved fork's X100T catalog (`fork/fujimod/catalog/bodies/x100t/controls.json`, read only) declares `command_dial`: rear dial, connection `controls-gpio-0-10` for the press, debug keys `CMD_LEFT` / `CMD_RIGHT` / `CMD_PUSH`. Its rotation is a quadrature encoder on `serial_gpio` port 3, pins 8 and 9 (phase 120,000 ticks, rest phase 3), modeled as a `RotaryInput` device.
* The experimental runner already had the step `ROT:control:n` (`experimental/m63_loader/run.py`, line 287). It calls `session.rotate(control, n)`, which queues n Gray-code cycles of four edges on the encoder pins, then runs 60 M instructions.
* This is a genuine device input: the firmware reads the pins as it reads the physical encoder. It is not a synthetic setting-change event, a debug key or a menu bypass.

So **B-11 was a harness-use gap**, not a missing emulator feature. The other bodies' control models were not needed. No new emulator code was written, and the approved and experimental executables are unchanged.

## Contract, as measured (`m73-cd-probe`, `m73-cd-q-hl`)

| Property | Observation |
|---|---|
| Unit | one `ROT` cycle = one detent = one list step |
| Stock Q, SELECT CUSTOM SETTING | right (`ROT:command_dial:1`) → C1, C2; left from BASE wraps to C7 |
| Mod Q, H-Tone tile | each turn moves one step through 0, +0.5, +1, +1.5, +2, then wraps to −2, −1.5, −1, −0.5 (`reports/m73-prov/q/q-hl-dial-cycle.png`) |
| Direction on tone tiles | a left turn (n = −1) raises the level; a right turn lowers it |
| Timing | 20 M instructions between turns (plus the step's own 60 M) were enough: in all 14 dial runs that shot (11 Q, 2 cold boot, 1 custom setting), the captured value equals the value the turn count predicts |
| Wrap | five left turns from 0 give −2 (`m73-c-q-wrap-hl-2`) |

Stock with the plain stage A image steps by whole levels (`m73-c-q-a-hl+1`, `m73-c-q-a-hl-1`).

## Defect seen

The Q tile clips half-step labels at its right edge ("+1.5" shows as "+1. 5" with the 5 cut). The value is readable and equals the captured value. The tile is stock's; its text width was not changed. It is recorded as a cosmetic limitation.

## Fn

No new lead. The X100T's Fn buttons were not reassigned, and Fn1's stock default is unchanged. The dial gives no Fn path to HIGHLIGHT / SHADOW TONE that stock does not already have. Per the brief, the milestone was not spent searching further.

## Tests

The dial is an experimental-runner input; its evidence is the run set (X100T_M73_Q_FN_INTEGRATION.md). The approved regression does not use the experimental emulator (Recommendation B).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
