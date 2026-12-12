# X100T M78 — PC AUTO SAVE (Track B, §14-§17)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only. No real network.

## 1. Result

**NOT COMPLETE.** The M77 power-off reproduces with and without a capability reply.

## 2. Runs (build 7)

Both runs use M77's PCSET steps (`m77-w-pcset`), `access-point-pc.json` and `--save-on-supply-off`.

| Run | Capability reply | End |
|---|---|---|
| `m78-b-pcset-cap` | `[0]*20` | `NativeError: supply off: power hold FFF88084 bit 0 released for 100000 ticks` at the OK of step 31 |
| `m78-b-pcset-nocap` | none | the same |

The module got 0 MT5931 commands before the power-off: the module was never started.

## 3. Diagnosis (§15)

* The capability-reply hypothesis is **refuted**: the outcome is identical without it.
* The power-off is the power-hold path: firmware releases hold bit 0 of `0xFFF88084` and the emulator reports a supply-off after 100,000 ticks. It is not a wireless failure.
* Power management was **not** disabled wholesale, as §14 requires.
* Upstream `96bad6ecc` ("Use the shared supply for camera power cycles") and fujimod a private upstream change postdate build 5. They change how a power cycle is modeled and are the next candidates. They have not been evaluated in M78.

## 4. fujimod a private upstream change client (§16)

Not evaluated in isolation in M78. The run never reaches a network, so a host-side client has nothing to talk to. This remains the order of work: first a run that keeps the power hold through MANUAL SETUP, then a private upstream change.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
