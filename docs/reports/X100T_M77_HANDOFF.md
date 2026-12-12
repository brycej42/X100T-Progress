# X100T M77 — hand-off: upstream integration, experimental build 5, wireless, eye sensor and naming at creation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only. Record: `records/m77-end` (snapshot seal with output isolation). M78 was not begun.

## 1. Result

| Track | Outcome | Report |
|---|---|---|
| Baseline and seals (§2-§5) | m69-m76 verify. The 17th test is identified. Freeze categories show 0 unexpected. The seal writer is structurally isolated. | X100T_M77_REGRESSION_RECONCILIATION.md |
| Upstream (§7-§11) | Cutoff the private upstream repository `<private rev>`, fujimod `4ecd0dcc` (2026-12-11). 36 items classified plus the P12 item. No source copied into the mod. | X100T_M77_UPSTREAM_DELTA_INDEX.md, X100T_M77_SOURCE_PROVENANCE.md |
| Experimental build 5 (§12-§14) | FujiMod main + P12, `d24b69cf...`, opt-in. 13 stock pairs identical with build 4; the only difference is one Exif second. Recommendation B stands. | X100T_M77_EXPERIMENTAL_EMULATOR.md |
| Smartphone (§15) | NOT ESTABLISHED. WIRELESS COMMUNICATION waits, then NOT FOUND. The phone is not attachable on `open_camera`. | X100T_M77_SMARTPHONE_COMMUNICATION.md |
| PC AUTO SAVE (§16) | NOT COMPLETE. MANUAL SETUP reached, then the supply turned off. Import needs fujimod a private upstream change. | X100T_M77_PC_AUTO_SAVE.md |
| Mod and wireless (§17) | not combined in M77. Wireless runs were stock only. | — |
| Eye sensor (§18) | RESOLVED IN EMULATOR on build 5 (B-18) | X100T_M77_EYE_SENSOR.md |
| Keyboard (§19) | unchanged. Our own text entry; a private upstream change and a private upstream change are research only. | X100T_M77_UPSTREAM_DELTA_INDEX.md |
| Naming at SAVE (§20) | **Done:** NAME RECIPE with a NEW RECIPE row. Cancel writes nothing, duplicates are refused, and there is no truncation. The M50 numbering was fixed on the way. | X100T_M77_RECIPE_INTEGRATION.md |
| C1-C7 names (§21) | deferred (B-17) | — |
| Recipe PRs (§22) | reviewed: 2 ADAPTABLE, 1 ALREADY EQUIVALENT, 1 RESEARCH ONLY. −47/−48/−49 NOT EXERCISED. AUTO-UPDATE deferred. | X100T_M77_RECIPE_INTEGRATION.md |
| Aspects (§23-§24) | unchanged. §24 playback after non-3:2 FINE+RAW: NOT EXERCISED. | X100T_M77_ASPECT_COMPATIBILITY.md |
| Photographic (§25-§33) | reviewed, nothing copied; next actions listed | X100T_M77_PHOTOGRAPHIC_INTEGRATION.md |
| Movie/HDMI (§34) | fujimod a private upstream change is in build 5. Not exercised. | X100T_M77_UPSTREAM_DELTA_INDEX.md |
| Memory (§35-§36) | 327,680 kept, spill disabled, no new regions or buffers. +928 bytes. | X100T_M77_MEMORY_ACCOUNTING.md |
| Boot / recovery (§37) | research only | X100T_M77_BOOT_RECOVERY_RESEARCH.md |
| Dependency graph (§38) | `X100T_DEPENDENCY_GRAPH.json` | X100T_M77_INTEGRATION_ARCHITECTURE.md |
| Validation levels (§39) | levels 1-3 as listed; 4 none new; 5 NOT EXERCISED | X100T_M77_PHOTOGRAPHIC_INTEGRATION.md |

## 2. Final build

| Fact | M76 (plan-final) | M77 (plan-name2) |
|---|---|---|
| Image | 307,012 bytes, `77edf692...28d5b8` | 307,940 bytes, `433a78fa...18db` |
| Headroom | 20,668 | 19,740 |
| Hooks / install writes / rows | 12 / 125 / 136 | 12 / 125 / 136 |
| Spill | disabled | disabled |

## 3. Regression

**Result:** 3,521 passed, 0 failed, 0 skipped, exit 0, run alone with faulthandler.

- 22 new tests.
- 0 immutable mutations and 0 unexpected differences.
- Generated outputs reported separately: 20 host outputs, 1 fixture, 3 run outputs.
- 79 handled faults. The one extra matches M74's count for the same test.
- Taylor and halation files: 27 of 27 unchanged. Jake's checkout status is identical to records/m76-end.

## 4. Inventory and standing documents

- **Inventory:** 65 entries, no class change (`reports/m77-prov/feature_inventory.generated.json`). Updated entries: Recipes and SAVE CURRENT AS NEW.
- **Ledger:** 78 records; changed INV-24 and INV-27.
- **Blocker database:** 19 entries. New: B-18, eye sensor, resolved in the emulator; B-19, the upstream cfgdata pointer, worked around by P12.
- **EXR II index:** 38 assets.
- **Compatibility matrix:** 2 rows added.
- **Also updated:** adaptation ledger, next milestone, CLAUDE_HANDOFF.

## 5. Contributors whose work M77 integrated

- **FujiMod main as experimental build 5:** Jake Teton-Landis, Christopher Rudmin (the cutoff commit), itsties (MT5931 access point, PC and phone, a private upstream change, a private upstream change) and frogboy33b (the status-frame input used for the eye sensor, 2a8647d38).
- **the private upstream repository (facts only, no code):** tho160 (the X100T stock walkthroughs, a private upstream change).

All are already named in the credit line.

## 6. Preserved

- **Features:** every M76 feature and pin is preserved, apart from the two documented corrections (NAME RECIPE title, blocker pin).
- **Recovery and history:** −47/−48/−49 NOT EXERCISED. The 563 unrecovered historical entries are not verified (X100T_M69_HISTORICAL_INTEGRITY.md).
- **Not done:** no commits, no pushes, no upstream contact, no real network, no Focalized UI, no installation package, no camera execution.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
