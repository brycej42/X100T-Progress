# X100T checkpoint performance

*X100T research and development by Bryce Joles, on Jake's emulator.*

2026-11-10. One Windows host. Every figure is wall time on that host and depends on load, which is stated. Records: `reports/checkpoint-qualify/*/qualify.json`, `reports/checkpoint-inventory/i2/inventory.json`.

## Boot

| Phase | Lightly loaded (`x-final`, `q1`, `b1`) | Heavily loaded (`q-final`, `b-final`, with 4 fault builds running) |
|---|---|---|
| Board construction | 1.1 to 1.2 s | 1.1 s |
| Stock boot to 150,000,000 instructions | 8.1 s | 15.0 s |
| Mod build, install, 40,000,000 more instructions: `installed` | 19.5 to 24.5 s | 29.7 to 33.9 s |
| Unmodified stock only (`i2`) | 5.5 s | |

## Checkpoint operations, `q-final`, 32 restores

| Operation | Time |
|---|---|
| Capture | 0.10 s (0.11 to 0.12 in `q1`) |
| Restore, mean | 0.169 s |
| Restore, longest | 0.243 s |
| Digest for validation (fingerprint hash, NAND and card hashes), mean | 0.376 s |
| Portable export, `after-c3` | 0.21 s |
| Portable import and restore, same process | 0.80 s |
| Portable import and restore, another process | 0.96 s |

Restore plus validation costs about 0.55 s, against 19.5 to 34 s for a fresh boot to the same point.

## Size and memory

| Item | Value |
|---|---|
| Portable checkpoint, `installed` stock boot without mod (`i2`) | 105,935,808 bytes |
| Portable checkpoint, `after-c3` with mod | 118,183,763 bytes |
| Process memory after boot | 1.78 to 1.81 GB |
| Process memory, `x-final` holding two checkpoints after an import | 2.14 GB |

Memory figures are resident set samples at fixed points (`psutil`), not peaks. The in-memory keyframe shares unchanged device blobs with an earlier one when given it; the runner does not use that.

## Per test

| Test | Duration | Notes |
|---|---|---|
| C3 recall, menu read, one shot | 124 to 132 s (`q1`); 130 to 194 s (`q-final`, loaded) | Dominated by the emulated shot and its 14 s of virtual time after release |
| Probe: open menu, show, exit | 13 to 14 s (`probe-clean`) | |
| Negative control: restore, mutation, restore, probe | 23 s (`key_held`, `q-final`) to 4 min 12 s (`auto_iso_preset`, `q1`) | Menu navigation dominates |

## Whole runs

| Run | Contents | Wall time |
|---|---|---|
| `q1` | 1 boot, 4 shot legs, 1 clean probe, 11 controls with probes, nested restores, export | 30 min 13 s, beside the 19-run regression |
| `q-final` | The same | 27 min 2 s, beside the fault batch |
| Fresh regression `r9` | 19 boots, each with a recall and a shot, 6 at a time | 13 min 44 s, beside `q1` |

`q-final` restores `installed` 32 times. A fresh-boot design needs at least one boot for each of its 16 tests (3 restored legs, the clean probe, 11 controls, the nested sequence): at 19.5 to 34 s per boot, 5 to 9 minutes of a 27-minute run, about a fifth to a third. Validating each restore adds 0.38 s. Tests dominated by menu navigation or the emulated shot gain the least.

## Not measured

- Peak memory.
- Restores in parallel processes sharing one portable file.
- Any figure on an idle host for the full runs.
