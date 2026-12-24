# X100T M87 — Does the interface stay responsive?

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **The interface keeps running while the mod works, as in M86.** Approved emulator, the proposed default image, every effect on, one photo; the same photo on stock.

| | Stock | M87 |
|---|---:|---:|
| The mod's pass | none | 5.50 s |
| Times the interface dispatcher ran during it | 0 | **330** |
| Longest wait between two of its loops around the pass | 0.012 s | **0.078 s** |
| Longest wait anywhere in the run | 2.58 s | 2.58 s |

The dispatcher has priority 6 and the pass priority 9; the lower number runs first. The longest wait of the whole run is stock's own.

* The new menus, names, warning and bracket run on stock's existing tasks. **No task was added and no priority was changed.**
* CUSTOM SETTINGS BKT adds work to stock's prepare step: reading one setting slot per frame, twice, with no loop over pixels.
* Virtual time counts 12,000,000 ticks a second. It is the emulator's clock, not a prediction of the camera's speed.

Runs `m87-stk-ready` and `m87-stk-ready-stock`; `reports/m87-prov/stack/measure.json`.

| # | Question | Class |
|---|---|---|
| 67 | Longest dispatcher ready wait? | VERIFIED (0.078 s around a pass, emulator clock; unchanged since M86) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
