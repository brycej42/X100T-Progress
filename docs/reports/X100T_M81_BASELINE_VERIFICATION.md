# X100T M81 — baseline verification

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Read-only checks before any M81 change. Evidence: `reports/m81-prov/baseline-verify.txt`.

**Classification: VERIFIED.**

| Item | Result |
|---|---|
| Seals m69–m80 | every entry verifies (bad 0, missing 0); m80-end 2,940 entries, manifest `48a7f489…0bb3` |
| Protected firmware | 53,086,984 B, SHA-256 `8c84b29e…3dd3d` |
| Approved emulator | 130,189,824 B, `bd5b709e…ada8` |
| Experimental builds 4–9 | digests unchanged (build 9 `3ff7dd58…4ec4`) |
| Default mod image (M80) | 313,204 B, headroom 14,476 B |
| the private upstream repository checkout | HEAD `<private rev>`, `git status` identical to the m80-end record (read with `GIT_OPTIONAL_LOCKS=0`) |
| M80 final regression | 3,575 passed |

Nothing in the protected set was modified by M81. Build 9 is untouched: M81's power-state patch is build 10, a separate package (`m59-experimental/m81/pkg10`, X100T_M81_POWER_STATE_BINDING.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
