# X100T milestone 13: recovery and failure matrix

*FujiMod and the EXR II recovery research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware and prior research (`research/firmware-failure-model.md`, `research/recovery-flash-free.md`, `research/sd-boot-transform.md`, read only). **These are modeled cases, not tests performed on any camera.**

## The X30 precedent

The X30 (also EXR Processor II) is a standing cautionary case: a firmware update that reports completion is not proof of a successful boot. In this workspace the X30's own recovery cannot even be constructed — `research/recovery-flash-free.md` records `x30-103 has no registered boot ROM asset`. So for the X30, as for the X100T, there is no established independent recovery path. A valid checksum and an "update complete" acknowledgement are not bootability.

## Recovery dependencies available to the X100T

| Recovery route | What must survive | X100T evidence |
|---|---|---|
| Cold reset after a volatile experiment | Intact installed image + persistent config; no lasting hardware damage | Stock code loads into RAM (narrowest dependency). **No X100T faulted-reset demonstration exists.** |
| Ordinary SD firmware update | Its entry, required app/loader code, storage access, image acceptance | Official X100T update exists; independence from damaged app code and rollback behavior **not established** |
| Stock FF80 / JIG | Loaded code, USB runtime, callbacks, tasks, storage services | FF80 table located statically; **no X100T FF80 session has run**; on X70 these work on an intact camera only |
| ROM-launched external SD payload | Reachable ROM entry + hardware/storage data + known-good payload | **X100T ROM not captured**; X70 has a demonstrated SD boot, X100T does not inherit it |
| Factory / external hardware programming | Accessible storage/interface, layout, unit data | No X100T board-level dump/program/verify established; a DAT is not a raw chip image |

## Failure classes and recovery dependence

For each class: could recovery depend on a functioning boot ROM / flash reader / SD controller / updater / service mode / USB stack / board debug / external programmer? **X100T status in the last column.**

| ID | Failure | Recovery could depend on | X100T evidence that such recovery exists |
|---|---|---|---|
| F01 | Malformed/wrong-model DAT rejected before writing | Intact updater | Updater located; first-mutation point not traced on X100T → UNKNOWN |
| F02 | Confined RAM patch exception/deadlock | Cold reset (if no persistent write) | Narrowest case; still no X100T demonstration → UNKNOWN |
| F03 | Partial code write / stale I-cache / SMP | Cold reset or live restore | Cache coherence on X100T UNKNOWN (`X100T_M13_MPU_CACHE_ANALYSIS.md`) |
| F04 | Wrong destination/length in a debug write | Depends on what changed | FF80 write is 1 word/request; range checks are host-side → risk bounded but UNKNOWN |
| F05 | HDMI/DMA/clock hang | Cold reset; unplug HDMI | DMA ownership UNKNOWN; USB unusable with HDMI (X70 manual) |
| F06 | Persistent patch crashes after shooting/HDMI start | Update/JIG if it bypasses the fault | Entry precedence not traced on X100T → UNKNOWN |
| F07 | Persistent patch crashes before recovery init | Independent ROM/SD or hardware | **No independent X100T path** → could be unrecoverable |
| F08 | Bad compressed stream / section table / tail | Independent recovery not needing that payload | Loader error traps dead-loop (`0x1f40`…); X100T ROM retry UNKNOWN → could be unrecoverable |
| F09 | Loader/kernel/boot-selection/mapping damaged | ROM recovery, factory, external storage | **No X100T path** → could be unrecoverable without hardware repair |
| F10 | Power loss during a flash transaction | Surviving bank/journal/independent loader | A/B banks unproven on X100T → UNKNOWN |
| F11 | Valid checksums, semantically invalid firmware | Depends on recovery set validity | The X30 precedent; behavioral validation needed → UNKNOWN |
| F12 | Config/calibration save interrupted | Restore per-unit config via a working service | Calibration capture/restore not established on X100T → UNKNOWN |
| F13 | Original firmware rejected after version/model edit | Compatible image or recovery-only acceptance | Version stores not fully mapped on X100T → UNKNOWN |
| F14 | Host disconnect/timeout, uncertain completion | Surviving query then permitted retry | FF80 completion semantics not run on X100T → UNKNOWN |
| F15 | Storage wear / bad block / physical damage | Factory/hardware repair | No X100T board method → UNKNOWN |

## Recovery conclusion

- **Established recovery for X100T: none, physically.** Every route above is UNKNOWN or depends on intact firmware that the failure may have destroyed.
- F07, F08 and F09 in particular **could leave the camera unrecoverable without hardware repair**, because there is no demonstrated independent X100T recovery entry (no ROM capture, no SD boot, no FF80 session).
- The narrowest safe case — a confined volatile RAM experiment that writes no persistent storage and whose only recovery need is a cold boot of the untouched installed image — is **plausible but undemonstrated** on X100T, and even it depends on cache/DMA facts that are UNKNOWN.

No recovery guarantee is claimed. No destructive test was performed.
