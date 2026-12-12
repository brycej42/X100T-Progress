# X100T M68 — handoff: RAW development completion, exposure controls, shooting functionality

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Baseline: `records/m67-end` verified: 5,427 files, 0 mismatches, `sources.sha256`
`e5c2163a0389d07a2318ab337a6448b5ac509ff659fdc7bf332a392a17a38402`, `verify.log` outside the hashed set; 379 historical
record files unchanged (m19–m67); firmware, approved emulator and runtime correction verified
(`reports/m68-prov/baseline.txt`). Emulators only. No commits, no pushes, no upstream contact, no camera.

## Results by class

| Class | Item | Evidence |
|---|---|---|
| **Corrected harness defect** | M67's "power-off before the JPEG": the STORE key was pressed before the prompt existed and was lost; stock AUTO POWER OFF followed ~2 min later. New read-only runner steps `WAITW`, `UNTILJPG`, `TRACE` | X100T_M68_RAW_CONVERSION_COMPLETION.md |
| **Corrected harness defect** | scene ACROS pick counted from PROVIA on a RAF whose picker opens on ETERNA (`-pick1` runs kept) | X100T_M68_RAW_CONVERSION_EFFECTS.md |
| **Newly verified** | EXPIRED, NEGATIVE (applied once), MONOCHROMATIC COLOR and the combined run write their converted JPEGs | 36-run matrix, `checks/conv-runs.json`, `shot-vs-conv.json` |
| **Newly verified** | COLOR CHROME and FX BLUE in a conversion, on a spatial scene RAF (our own approved-emulator m52 run) | `checks/scene.json` |
| **Newly verified (stock)** | ISO (L 100–4000), Auto ISO (AUTO2 → 320 in M), P / A / S / M, EC ±2, ND FILTER, HIGHLIGHT TONE, focus ring MF distance, VIEW MODE cycle | X100T_M68_ISO_EXPOSURE.md, X100T_M68_FOCUS_ND_VIEW_MODE.md, X100T_M68_SHOOTING_CONTROLS.md |
| **Blocked** | HALATION and CLARITY in a conversion: the record group's only slot is reserved (it holds the output); no verified scratch, no bypass | X100T_M68_CONVERSION_MEMORY.md |
| **Partial, open** | unavailable card film: located (stock map default −1 → PROVIA, correctly labeled); no visible refusal installed | X100T_M68_CARD_FILM_FALLBACK.md |
| **Partial** | SHADOW TONE, NOISE REDUCTION: fields set; no pixel effect on build 4's flat field | X100T_M68_EXTENDED_TONE_NR.md |
| **Deferred** | extended tone/NR (the shot never reads the fields; the setters' converted parameter is not traced); Fn/Q assignments; eye approach | X100T_M68_EXTENDED_TONE_NR.md, X100T_M68_SHOOTING_CONTROLS.md |
| **Experimental emulator defects (recorded, not fixed)** | stills receive a 1 × 1 scene (`--picture` ignored); exposures above 1/500 render wrongly | X100T_M68_RAW_CONVERSION_EFFECTS.md, X100T_M68_ISO_EXPOSURE.md |
| **New native features** | none | |
| **Integrated / adapted** | none | X100T_ADAPTATION_LEDGER.md |

## Code changes (all ours)

* **`experimental/m63_loader/run.py`:** steps `WAITW`, `UNTILJPG`, `TRACE`. All are read only and opt-in.
* **`mod/x100t_still_effects.c`:** a lease survey (`x100t_lease_survey`, `lease_survey`) under
  `#ifdef X100T_DIAGNOSTIC_LEASE` only. The default build is byte-identical to M67 (`e9a1f9b4…2dcc9`).
* **`reports/m68_tools/`:**
  * `baseline`, `completion`, `conv_runs`, `scene_measure`, `shot_vs_conv` and `exposure`;
  * `copy_experimental`, `inventory` (+ `inventory_updates.json`) and `integration_ledger`;
  * `post_regression` and `write_end_record`.
* **Pre-change copies** (with SHA-256): `reports/m68-prov/pre-change/`.

## Memory

Image 306,168 of 327,680, headroom 21,512 (unchanged). Setting IDs: 84 free. Persistent record: 512 bytes, 56 spare.
Page groups: 4 spare. No icons added (X100T_M68_MEMORY_ACCOUNTING.md).

## Inventory and ledger

65 entries, 14 / 8 / 3 / 15 / 25 (EMULATOR VERIFIED / EMULATOR PARTIAL / HOST ONLY / BLOCKED / NOT IMPLEMENTED), the
same as M67. Twelve entries gained M68 limitations, with no class change (`reports/m68-prov/feature_inventory.generated.json`).
13 candidates unchanged. Ledger: 78 records, 3 updated (INV-06, INV-20, INV-23).

## Recipe semantics preserved

UNSELECT and COMPARE WITH CURRENT, a session-local active recipe, no AUTO-UPDATE; statuses −47, −48, −49 NOT EXERCISED;
naming, aspect and framing bounded or deferred. M68 changed no recipe code.

## Final regression

`reports/m68-prov/final/`, run alone: 3,375 passed, 0 failed, 0 skipped in 791.22 s. 0 input mutations of 22,929. 78 handled faults
(expected, same sites as M67), 0 unexpected or fatal. Integrity OK; Taylor 27 unchanged; Jake status identical (TEST_RESULTS.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
