# X100T milestone 15: updater storage cross-check

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Cross-checks the six M14 persistence classes against the located updater write primitives. **No camera identity/calibration value read or exposed. Structure only. No camera.**

## Can the updater modify each persistence class?

| Class (M14) | Reachable by located write primitives? | Evidence |
|---|---|---|
| Firmware image storage (`0x0`–`0x8000000`) | **Yes** — `storage_write_blocks`/`nand_write` program it | VERIFIED IN FIRMWARE |
| Boot / update metadata | **UNKNOWN** — metadata stage not traced | UNKNOWN |
| Version / model records | **Likely** — version discriminators exist; exact write not pinned | INFERRED |
| User settings | Separate config path (`0x947b50` reader); updater coupling UNKNOWN | UNKNOWN |
| Opaque per-unit parameter store | service `0x60`/`0x62`; updater coupling UNKNOWN | **OPAQUE — POSSIBLE CALIBRATION** (unchanged, conservative) |
| Logging / recovery metadata | UNKNOWN | UNKNOWN |

The per-unit store stays labelled **OPAQUE — POSSIBLE CALIBRATION**; nothing in the firmware structure proves anything narrower, and no contents were read.

## Destructive service functions, kept separate from normal updater ops

| Function | app80 | Nature |
|---|---|---|
| `service_media_erase_storage` | `0x28` | erase — destructive |
| `service_media_format_storage` | `0x31` | format — destructive |
| `storage_service_reset_parameter` | `0x61` | parameter reset — destructive |

These are **service** operations, distinct from the updater's erase/program during a normal update. They are recorded separately and excluded from any read-only or normal-update classification (`X100T_M15_FF80`... see `X100T_M14_FF80_SIDE_EFFECT_AUDIT.md`).

## Method and privacy

Firmware structures and synthetic media only; no real camera media was used, and no unique identity or calibration value appears here or in `reports/m15-prov/updater_writes.json`. The firmware-image-storage row is the only class the updater is **confirmed** to write; the rest are UNKNOWN pending a metadata-stage trace.
