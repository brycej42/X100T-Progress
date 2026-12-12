# X100T M69 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track F. Read only.

## 1. Code region: unchanged

M69 changed no mod source. All 22 `mod/` and layout files sealed in `records/m68-end` hash equal today. Every
mod-loaded M69 run (`m69-w-commG`, `m69-s-chart-g`) loaded the plan `reports/m67-prov/plan-final` with image SHA-256
`e9a1f9b46a6e2d3ca9853769ce3137b4da361f2fb91418daa3cc97f937a2dcc9`, the M67/M68 image.

| | M68 | M69 |
|---|---|---|
| fx.bin SHA-256 | `e9a1f9b4…2dcc9` | equal |
| Region (`--card-budget 327680`) | 327,680 | 327,680 |
| Image | 306,168 | **306,168** |
| Headroom | 21,512 | **21,512** |
| STATE blocks end | 0x2cc0 | 0x2cc0 |

## 2. State, IDs, pages, icons

| Resource | M69 | Free |
|---|---|---|
| Settings format 3 file | 512 bytes, unchanged | 56 reserved bytes |
| Mod setting IDs 0x401–0x45f | none added | **84** |
| Native page groups (ceiling 13) | 9 used | **4** |
| Icon bitmaps | none added | — |

## 3. What M69 added, and where

Runner steps (`DEV`, `GPIO`, `--sensor-scene`) in the experimental runner, report tools, a snapshot-seal module and its
test. None of them is guest code or guest memory. The sensor scene is host input to the emulator's sensor model.

## 4. Constraints kept

Spill disabled. No additional guest region. No new full-resolution buffer.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
