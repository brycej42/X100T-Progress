# X100T M80 — the mod on build 9 (Track C)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Experimental loader (`experimental/m63_loader/run.py`, stage G), M80 supervisor. Each job was run on builds 4 and 9 with the same inputs. Emulator only. **Classification: PARTIAL.**

* Install, a shot, playback and RAW CONVERSION are VERIFIED (emulator) on build 9, identical to build 4.
* AUTO POWER OFF handling is not (X100T_M80_BUILD9_RUNNER.md).

## 1. Install

Plan `reports/m80-prov/plan-m80` is the default M80 build: 313,204 code bytes, 136 rows, 125 install writes, 81 install reads.

| | Build 4 | Build 9 |
|---|---|---|
| Install writes / bytes / reads | 125 / 356,614 / 81 | 125 / 356,614 / 81 |
| Stock words checked before writing | 80, 0 mismatches | 80, 0 mismatches |
| Image readback SHA-256 | `aee7c4cb…28904893` | `aee7c4cb…28904893` (identical) |
| REC reached at | 98.90 M instructions | 98.95 M instructions |

## 2. Workflows

| Job | Steps | Build 4 | Build 9 |
|---|---|---|---|
| `m80-g-shot-b4/b9` | install, shot, card save, playback | JPEG SHA-256 `7aa19566cbeddee9…` | **identical** |
| `m80-g-conv6524-b4/b9` (plan `plan-m80-playback`) | L 65:24 FINE+RAW card from the approved runner; PLAYBACK MENU → RAW CONVERSION → Q → wait for the pass → OK (STORE) | DSCF0002 4896×3264, `b1d8b828e0a5984b…` | **identical** |
| `m80-g-resize6524-m-b4/b9` (hooks on) | RESIZE of L 65:24 to M | stalls at "RESIZE OK?" | the same stall (B-21) |

All jobs declared AUTO POWER OFF 2MIN, finished before it, and ended `completed`.

## 3. Not covered

* AUTO POWER OFF on build 9: a blocker (X100T_M80_BUILD9_RUNNER.md).
* The full effect matrix on build 9. The approved regression uses the approved emulator only.
* Wireless with the mod: X100T_M80_PC_AUTO_SAVE.md.

Build 9 stays opt-in.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
