# X100T M86 — Can our memory measurements be trusted?

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Upstream found that its memory soak had passed for days while its ledger read nothing
(a private upstream change, Christopher Rudmin). M86 looked for the same fault here.

## 1. Findings

| # | Reader | Fault | Effect on past results |
|---|---|---|---|
| 1 | M85 `stress.py`, "balanced" | Two absent counters compared equal (None = None) | None: every stored run has its counters |
| 2 | same | A run in which no pass ran counted as balanced (0 = 0) | One: CONTINUOUS |
| 3 | same | A failed run could still be called balanced | One: the RAW CONVERSION run without effects |
| 4 | M85 interrupt-stack reader | A window that was never read (all zeros) gives a high water of 0 | None: re-read strictly, the figure is still 912 B |

## 2. Reclassified M85 results

| M85 statement | Now |
|---|---|
| Leases balanced in CONTINUOUS | **UNEXERCISED.** No pass runs in continuous shooting, so there was nothing to balance |
| Leases balanced in the plain RAW CONVERSION run | **UNEXERCISED.** That run failed |
| Balanced in every other stack run (nine runs, up to nine passes) | **VERIFIED (emulator)**, re-read strictly |
| Task and interrupt stack figures | **VERIFIED (emulator)**, re-read strictly |

M85's sealed files are not changed; the correction lives here.

## 3. The new readers

`reports/m86_tools/instruments.py` raises `Unmeasured` instead of returning a number when a counter is missing, not a number, or
out of range; a run failed or had no pass; a stack was not wholly read or lost its guard; a zeroed stack window holds nothing;
a memory read is short; or the image is a different build than expected.

`tests/test_m86_instruments.py`: 22 tests, most of them negative, all passing. Every M86 stack, lease and endurance number comes
from these readers.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
