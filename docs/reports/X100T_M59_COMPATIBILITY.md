# X100T M59: sealed M58 mod in the experimental emulator

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Status: NOT EXERCISED. The experimental emulator cannot build an X100T board** (`X100T_M59_EMULATOR_QUALIFICATION.md` §3). The M59 rule was to run the mod only after stock qualification in the same environment; stock did not reach its first instruction there, so no mod run was attempted.

## What was prepared and what was not

| Item | State |
|---|---|
| Sealed M58 mod build | Unchanged (`records/m58-end`); M59 made no source change to the mod |
| Adapter between the M58 mod runner and the experimental emulator | **Not written.** The workspace runner's board layer (`emulator.browser_factory.make_board`) calls native APIs that upstream has since removed (`Board.analog_inputs`, attempt `m59-experimental/qual/q2-factory`), so an adapter would be a port of the whole runner. That is not worth building while stock cannot boot |
| Representative feature captures | None in the experimental environment |
| Same-environment effects-off controls | None in the experimental environment |
| Golden comparisons | Unchanged and not weakened; all remain approved-environment results (3,235 tests at the M59 seal) |

## M58 behavior preserved in the approved environment

M59 did not change any feature code. The final regression (`reports/m59-prov/final/`) carries M58's checks unchanged:

- **NEGATIVE:** an independent OFF/ON control; an original approximation; Negative Lab Pro not checked.
- **Single execution:** the once-per-capture window restarts when the RAF preview's pass ends; `test_m58_negative.py` checks one recorded pass per capture.
- **Corrected checker:** `reports/m58_tools/check.py`, with the failed 59/61 attempt preserved in `reports/m58-prov/attempts/batch3-check-two-passes/`.
- **ULTRAFINE:** FINE's 11,985,408-byte destination; stock's retry ladder; no JPEG allocation enlargement.
- **Limitations kept:** EXIF and MakerNote record FINE; Q and Fn IMAGE QUALITY are not extended.

## Next step, if the experimental emulator boots the X100T

1. Run stock qualification there first (the matrix in the qualification document).
2. Write the adapter as a separate module in `m59-experimental/` (a board factory over `Board.from_inputs`), not inside the approved workspace runner.
3. Run every M58 feature capture with an effects-off control from the same environment, and compare within that environment only.

NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
