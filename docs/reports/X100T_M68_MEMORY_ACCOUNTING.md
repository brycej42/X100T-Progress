# X100T M68 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track E. `reports/m67_tools/memory_accounting.py reports/grain-arm/build/m68-final
reports/m68-prov/memory-final.json` (read only). Build: `X100T_FX_WORK=m68-final`, plan `reports/m68-prov/plan-final`
(log `reports/m68-prov/plan-final.log`).

## 1. Code region

M68 changed `mod/x100t_still_effects.c` only inside `#ifdef X100T_DIAGNOSTIC_LEASE` (the lease survey,
X100T_M68_CONVERSION_MEMORY.md). The default build is **byte-identical to M67**:

| | M67 | M68 |
|---|---|---|
| fx.bin SHA-256 | `e9a1f9b4…2dcc9` | `e9a1f9b46a6e2d3ca9853769ce3137b4da361f2fb91418daa3cc97f937a2dcc9` (equal) |
| plan directory | `reports/m67-prov/plan-final` | `reports/m68-prov/plan-final`: every file equal (`diff -rq`) |
| Region (`--card-budget 327680`) | 327,680 | 327,680 |
| Image | 306,168 | **306,168** |
| Headroom | 21,512 | **21,512** |
| STATE blocks end | 0x2cc0 | 0x2cc0 |

The diagnostic build (`reports/m68-prov/plan-lease`, work `m68-lease`) is 307,676 bytes (+1,508). It exists only for
the survey runs, is not the default, and is not proposed.

## 2. Mod state, persistent occupancy, IDs, pages and icons

| Resource | M67 | M68 | Free |
|---|---|---|---|
| STATE (blocks end 0x2cc0) | unchanged | unchanged | — |
| Settings format 3 file | 512 bytes | 512 bytes | — |
| Its reserved bytes | 56 | 56 | **56** |
| Mod setting IDs 0x401–0x45f | 0x401, 0x402–0x409, 0x40a, 0x40b used | none added | **84** |
| Native page groups (ceiling 13) | 9 used | 9 used | **4** (0x15, 0xd, 0xa, 0x1c) |
| Icon bitmaps | none added | none added | — |

M68 added no setting, row, page, icon or persistent field: its new work is runner steps (read only), a diagnostic
build, stock-control runs and reports.

## 3. Bounded optimization

None was needed: no M68 change takes image bytes.

## 4. Constraints kept

* Spill stays disabled. No new region was added and nothing moved into an unverified region.
* No new full-resolution buffer. HALATION and CLARITY in RAW CONVERSION stay blocked rather than taking unverified
  memory.
* `--card-budget 327680` and the 160 MiB sparse card are kept.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
