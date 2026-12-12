# X100T M69 — handoff: wireless connectivity, PC AUTO SAVE, storage expansion and historical integrity

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Emulator and host only. No camera, no real network, no commits, no upstream contact.

## Baseline (verified)

`records/m68-end`: 5,941 entries OK against the M68 tree, `sources.sha256` = `f5cb7632…ce96`. Firmware `8c84b29e…`,
approved emulator `bd5b709e…`, runtime correction `1df1d8e8…` (`code_buffer_commit.py`). The M68 final regression ran
791.22 s; its log has 0 correction activation lines (a pass hides captured output, so 0 is a lower bound). Mod image
`e9a1f9b4…2dcc9`, 306,168 bytes.

## Reports

| Report | Track | Result |
|---|---|---|
| X100T_M69_HISTORICAL_INTEGRITY.md | A | M67's "8 changed files" were drift of live files under hash-only seals (cause C, found by live comparison A); all 8 originals recovered; a snapshot seal replaces the hash-only form from M69 on |
| X100T_M69_VIRTUAL_WIFI.md | B | MT5931 initialization verified from both wireless menus; station-only model; no access point through `open_camera` |
| X100T_M69_SMARTPHONE_COMMUNICATION.md | B | not accepted: the camera is the access point, the model has no AP mode and no phone |
| X100T_M69_PC_AUTO_SAVE.md | B | native menus and scan verified; association, registration and transfer blocked |
| X100T_M69_STORAGE_FEATURES.md | C | date folders: contract not established; backup assessed; -47/-48/-49 NOT EXERCISED; no AUTO-UPDATE |
| X100T_M69_STILL_SCENE.md | D | **fixed**: `--sensor-scene` feeds the capture sensor before readout; chart correlation 0.76 in the JPEG |
| X100T_M69_SHUTTER_MODEL.md | D | 1/1000 and faster wrap the leaf-shutter interval; bounded reading Δ ≈ 1.5–1.9 ms |
| X100T_M69_FN_Q_EYE_SENSOR.md | E | stock Fn1, Q and EDIT/SAVE QUICK MENU verified; no mod shortcut; eye sensor blocked on the proximity model |
| X100T_M69_MEMORY_ACCOUNTING.md | F | unchanged: 306,168 / 21,512 headroom; 84 IDs; 56 bytes; 4 page groups |

## New tools and code

* `src/x100t_dev/seal_snapshot.py` + `tests/test_m69_seal_snapshot.py` (5 tests, disposable fixtures).
* `experimental/m63_loader/run.py`: `DEV:<device>` (read-only device fingerprint), `GPIO:node:port:pin:0|1` (external pad
  level), `--sensor-scene BMP` (with `--sensor-node`, `--sensor-white`). M68's bytes are recoverable exactly:
  `reports/m69-prov/pre-change/run.py` hashes to the M68-sealed `4c4e231e…`.
* `reports/m69_tools/`: history, copy_search, still_scene, inventory (+updates), integration_ledger, copy_experimental,
  post_regression, write_end_record (snapshot).

## Failed attempts (kept)

`m69-w-comm2-wrongkind` (DEV name), `m69-w-comm2-nullstate` (device_states), `m69-w-manual` (AUTO POWER OFF in an idle
menu), seven `m69-s-*-crlf` runs (a carriage return in the scene path), `m69-s-law-500/1000` (sensor state not
reachable by one device name), `m69-e-buttons-fn6` (no such control).

## Inventory and ledger

Inventory: 65 entries, counts unchanged (14 / 8 / 3 / 15 / 25); entries 50, 51 and 55 gained M69 limitations; the 13
candidates are unchanged. Ledger: 78 records; INV-50, INV-51 and INV-55 updated.

## Recommendation B (preserved)

Recommendation B is kept: continue in the emulators; no camera. The experimental emulator stays opt-in (every M69
wireless, scene and control run used it); the approved emulator remains the regression basis.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
