# X100T milestone 14: persistent storage map

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware facts and service-table audit. Data `reports/m14_persistence_regions.json`. **Structure only — no serial, device-identity or calibration values are read, copied or exposed. No camera.**

## Classes by demonstrated semantics (not by name)

| Class | Medium | Access | Validation | Risk |
|---|---|---|---|---|
| Firmware image storage | raw-NAND, window `0x0`–`0x8000000` | `nand_read_transfer` `0x9b30c0` | loader section table + boot-checked tail | bricking if corrupted (F08/F09) |
| User settings / config view | config mirror via pointer `0xbe0008` | reader `0x947b50` | generation + version | wrong mode / init failure (F12) |
| C1–C7 and effects persistence (mod) | card `FUJIMOD/*.BIN` | mod store path | record generation, all-or-nothing | mod-local; rolls back on fault |
| Per-unit parameter store | NAND managed | app80 `0x60` load / `0x62` store / `0x61` reset | unknown | **OPAQUE FACTORY/PERSISTENT RECORD — POSSIBLE CALIBRATION** |
| Version / model records | NAND | — | model/version discriminator (internal `1.56`, screen `1.11`) | rollback acceptance (F13) |
| Storage status / erase / format | NAND | app80 `0x30` status / `0x28` erase / `0x31` format | n/a | **DESTRUCTIVE service class — excluded** |

## Privacy and safety

No region's **contents** were read. The per-unit parameter store (service `0x60`–`0x62`) could be calibration, but its semantics are unproven, so it is labelled **OPAQUE FACTORY/PERSISTENT RECORD — POSSIBLE CALIBRATION**, never "calibration". No unique identity or calibration value appears in this report or its JSON.

## Destructive service operations (kept excluded)

The FF80/service set includes `erase_storage` (`0x28`), `format_storage` (`0x31`) and `reset_parameter` (`0x61`). These are **destructive** and are excluded from any read-only classification (consistent with `X100T_M14_FF80_SIDE_EFFECT_AUDIT.md`). Upstream's own service layer treats such commands as non-read-only; this project applies the same standard.

## Candidate relevance

None of these persistent regions is the RAM candidate `0x4d0000`–`0x640000`; they are NAND/config stores. The mod's own persistence (`FUJIMOD/*.BIN`) is on the card and all-or-nothing (`X100T_RECIPE_TRANSACTION_QUALIFICATION.md`). Persistent-storage safety for a hypothetical physical mod stays **UNKNOWN** (update transaction, first-mutation point and rollback not traced on X100T).
