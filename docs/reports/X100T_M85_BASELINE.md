# X100T M85 — Baseline, seals and the m83/m84 inventory difference

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. All work offline and emulator-only. Write guard 85 on for every M85 tool and test.

## 1. Seals m69–m84

`reports/m85_tools/baseline.py` (copied from M84's) re-hashed every sealed file of `records/m69-end` …
`records/m84-end` against its manifest and archived objects: **16 seals, 0 bad, 0 missing**. The m84-end drift check
lists the four standing documents that M85 is expected to change and **0 missing** files. Output:
`m59-experimental/m85/baseline.out`. The same check runs again after the final regression (X100T_M85_SEAL.md).

## 2. Why m84-end has 106 fewer entries than m83-end

`reports/m85_tools/seal_inventory.py` compared the two manifests path by path
(`reports/m85-prov/baseline/seal-inventory.json`):

| | Entries |
|---|---:|
| m83-end | 3,781 |
| m84-end | 3,675 |
| common paths | 3,303 (3,296 identical, 7 changed) |
| only in m83-end | 478 |
| only in m84-end | 372 |
| difference | 372 − 478 = **−106** |

**Every one of the 478 m83-only entries is M83's own evidence.** 261 are `reports/custom-run/m83-*` run logs and exit
codes, and 217 are under `reports/m83-prov/` (runs 151, final 15, thumb 9, portraits 7, playback 6, and smaller
directories). None lies outside M83's evidence. Each seal takes its own milestone's provenance (`m8N-prov/`, `m8N-*`
runs). The 372 m84-only entries are M84's (m84-prov 233, custom-run m84 54, launch logs 40, m84_tools 21, 20
X100T_M84 reports, the framing source, test and host harness).

M84 simply produced 106 fewer evidence files than M83. **Nothing was lost:** m83-end still verifies with all 3,781
entries and their archived bytes.

## 3. The handover's "two changed files"

The M84 handover's "two changed files" are the two code files among the 7 changed common entries:
`src/x100t_dev/still_effects.py` (the default switch) and `tests/test_m80_playback.py` (its corrected pin). The other
five are the standing documents (CLAUDE_HANDOFF.md, TEST_RESULTS.md, X100T_ADAPTATION_LEDGER.md,
X100T_NEXT_MILESTONE.md, X100T_PROGRESS.md), which every milestone updates. Read that way, the statement is correct; it
did not count documents.

## 4. Historical evidence

No sealed or historical file was rewritten. Superseded M85 files and failed attempts are kept under
`m59-experimental/m85/attempts/`, each with a README.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
