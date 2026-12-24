# X100T M86 — Task priorities and waiting time

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Upstream a private upstream change found that on the X70 an effects pass could keep the interface waiting. M86 checks whether that can happen here.

## 1. Who runs what

| Task | Priority (lower runs first) | Role |
|---:|---:|---|
| 1 | 6 | Stock's interface dispatcher, 0xf881fc |
| 27 | 9 | JPEG encoding; the mod's passes, in capture and in RAW CONVERSION |
| 26, 31, 33, 35, 70 | 9 | Equal priority to task 27 (31 is playback) |
| 110 | — | Boot initialization |

The dispatcher's address comes from upstream's symbol file; its priority was read from the running system.

## 2. Conclusion

**The X70 problem does not carry over.** On the X70 the pass can outrank or equal the interface. Here the interface is three levels more
urgent, so it interrupts a pass whenever it has work. Tasks of equal priority to 27 can wait for a pass; the interface cannot.

## 3. Measurement

One FINE photo with every effect, against one on stock. The interface dispatcher's loop (0xf88434) was watched the whole time.

| | Stock | Mod |
|---|---:|---:|
| Virtual time between the main encode's start and its hardware request | under 0.0001 s | 5.5 s (the mod's pass) |
| Dispatcher loops in that time | 0 | **330** |
| Longest wait between two loops around that time | 0.012 s | **0.078 s** |
| Longest wait anywhere in the run | 2.55 s | 2.58 s |

The interface kept running throughout the pass. The longest wait of the whole run is stock's own and is about the same without the mod.
Virtual time counts 12,000,000 ticks a second. It is the emulator's clock, not a prediction of the camera's speed.

*Correction made during M86:* the first version of this measurement paired the two encode events the wrong way round and missed the pass
entirely. The numbers above are from the fixed version (`reports/m86_tools/stack_runs.py`).

No priority was changed, and no yield was added.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
