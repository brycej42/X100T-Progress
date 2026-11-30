# X100T milestone 16: updater failure graph

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static failure graph between located persistent mutations. **Answers only from code evidence; "recoverable" is never written because no X100T recovery path is established.** Data `reports/m16-prov/updater-graph.json`. No camera.

## Edge verdicts (from code evidence only)

| Power-loss point | Persistent state established by the binary | Verdict |
|---|---|---|
| Before erase | unchanged | **PROVEN CONSISTENT** (no write yet) |
| After erase (`0x94c958`), before program | target blocks erased / blank | **PROVEN INCOMPLETE** (erased, not programmed) |
| Mid-program (`0x94cb28`) | partial image | **PROVEN INCOMPLETE** |
| After program, before verify/commit | written, uncommitted | **UNKNOWN** (commit semantics not traced) |
| During metadata/commit | possibly inconsistent metadata | **UNKNOWN** |

Verdicts are limited to the three allowed values (PROVEN CONSISTENT / PROVEN INCOMPLETE / UNKNOWN). No edge is called "recoverable": the recovery path itself is not established for the X100T (`X100T_M13_RECOVERY_FAILURE_MATRIX.md`).

## Consequence

An interruption after erase and before a (possible, untraced) commit leaves the firmware region **blank or partial**. With bank selection, journal and rollback all UNKNOWN, there is **no code-evidenced guarantee** that such a state is recoverable. The worst case — erased/partial with no independent recovery entry — is PROVEN INCOMPLETE on the persistent side and UNKNOWN on the recovery side, i.e. **possibly unrecoverable** (F07/F08/F09), unchanged from M13/M15 but now anchored to the exact erase/program edges.

## What would move UNKNOWN edges (offline)

A static trace of the verify/metadata/commit stages and any boot-selection or journal structure would turn the two UNKNOWN edges into PROVEN CONSISTENT or PROVEN INCOMPLETE. That is an OFFLINE-REMAINING item. The **interruption outcome on real flash** needs hardware or a faithful updater emulator (not available; injection BLOCKED).

## Rule kept

No emulator injection against an unfaithful updater; no invented recovery semantics; verdicts from code evidence only.
