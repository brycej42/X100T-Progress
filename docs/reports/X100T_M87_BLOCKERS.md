# X100T M87 — Blocker register

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. The register holds **31 records, B-01 to B-31**: M86's 29, none removed or renumbered, one split off and one new in M87. It is generated from
`reports/m87_tools/blockers.json` into X100T_BLOCKER_DATABASE.md and .json, and `tests/test_m85_blocker_database.py` compares them.

## 1. Changed in M87

| ID | Before | Now | Why |
|---|---|---|---|
| B-29 | Open: smaller phone copies lost the added shapes | **RESOLVED** (emulator) | Cause found at 0x1d30bdc; all 27 combinations of ratio and size arrive whole |
| B-17 | Open: no room for C1–C7 names | **RESOLVED** (emulator) | Names live in `SETTINGS.JSN` |
| B-15 | Open: nothing could be drawn over live view | **RESOLVED** (emulator) | LINE and SEMI-TRANSPARENT are drawn on LCD and finder |
| **B-30** | part of B-15 | **OPEN, new** | The optical finder's bright frame is not modeled. Splitting it keeps the electronic finder's result from sounding like a claim about it |
| **B-31** | not known | **OPEN, new** | Emulated playback stops answering at its fifth or sixth visit in one power-on. Stock without the mod does the same, on the approved emulator and on build 12 |
| B-10 | Open: no movie file | **Open, narrowed** | One movie frame in four reaches the encoder; five possible causes ruled out |
| B-28 | Resolved on builds 10 to 12 | the same, **plus** the exact 20-byte fault in the approved decoder and a tested correction | X100T_M87_RAF_PREVIEW.md |

## 2. Count

| | Records |
|---|---:|
| Resolved, in the emulator or by correcting a wrong record | 17 |
| Unresolved | **14** |
| Total | 31 |

Unresolved: B-01, B-02, B-04, B-06, B-07, B-08, B-09, B-10, B-12, B-13, B-14, B-16, B-30, B-31. M86 had 15 of 29.

## 3. The open ones, in plain words

| ID | What is missing |
|---|---|
| B-01 | **Proof that any memory is safe on a real camera.** Blocks everything physical |
| B-02 | A model of sensor noise and noise reduction. Blocks NOISE REDUCTION, GRAIN AUTO |
| B-06, B-07 | A scene and exposure with real-world light. Block exposure accuracy and film accuracy |
| B-10 | The movie pipeline between sensor and encoder |
| B-16 | The remaining-photos figure for added sizes |
| B-30 | The optical finder |
| B-31 | Emulated playback stops at its fifth or sixth visit in one power-on, on stock without the mod as well. It limits long tests, not the features |
| others | Unchanged since M86; see the register |

| # | Question | Class |
|---|---|---|
| 51 | What causes the missing movie file? | PARTIAL (narrowed to frames lost before the encoder) |
| 52 | B-10 resolved? | BLOCKED (narrowed, still open) |
| 79 | Smooth Skin on natural portraits? | UNEXERCISED (no licensed portraits) |
| 80 | Exposure accuracy? | BLOCKED (B-06, B-07) |
| 81 | Noise reduction? | BLOCKED (B-02) |
| 82 | Resolved | VERIFIED (B-15, B-17, B-29, in the emulator) |
| 83 | Narrowed | VERIFIED (B-10; B-28's cause proven on the host) |
| 84 | Added | VERIFIED (B-30, split from B-15; B-31, playback visits) |
| 85 | Unresolved | VERIFIED (14) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
