# History of corrections

Wrong turns are kept in the reports, not rewritten. This page points to the ones most useful to other developers.

| Topic | What was believed | What was found | Report |
|---|---|---|---|
| Shutdown "refusal" | a mod defect stopped power-off at bus 1 | the runs had used the wrong emulator build; selecting the fork with the X100T charge model fixed it | `reports/X100T_M39_POWER_OFF.md`, `X100T_M39_HANDOFF.md` |
| Shutdown crash | the mod crashed the emulator on power-off after a recall and a shot | Unicorn committed its translated-code buffer 4 MiB past its own reservation in the last 4 MiB; a narrow handler completes the commit | `reports/X100T_M42_NATIVE_EXCEPTIONS.md`, `X100T_M40_NATIVE_CRASH.md` |
| Film fact novelty | seven M40 film facts were thought new | five were already in the upstream facts at the same addresses; the three bracket slots and the compatibility keys and rules remained new | `reports/X100T_M41_HANDOFF.md` |
| Compatibility table | M41 reported 0x68-byte rules | X100T's table is 1 row × 12 columns, and its rules are 48 bytes | `reports/X100T_M42_IMAGE_PIPELINE.md` |
| RAW+JPEG chart | the reference chart was written at a fixed address | in RAW+JPEG the plane is 48 bytes later, so the chart was offset and bytes before the plane were overwritten (emulated RAM only); the bounded route reads stock's descriptor | `reports/X100T_M44_IMAGE_QUALITY.md`, `X100T_M45_PHOTOGRAPHIC_RELIABILITY.md` |
| Sixth SHOOTING tab | a full menu seemed to force relocating settings | the tab registry, availability lookup, column drawer and per-group page mechanisms were found one by one; the seven failure modes of the page experiments are documented | `reports/X100T_M45_STOCK_UI.md`, `X100T_M46_MENU_ARCHITECTURE.md` |
| Clarity chroma | clarity seemed to shift neutral colors by 3–7 | the measurement's RGB round trip clipped the gamut; decoded directly as YCbCr, the chroma change is 0, as the luma-only design requires | `reports/X100T_M47_IMAGE_QUALITY.md` |
| Card film 200 | M49 reported that base-only card films rendered as PROVIA | the reference chart is written after film processing, so it cannot show a film; on the camera-side scene, base-only card films equal their bases | `reports/X100T_M50_CARD_FILM_CORRECTNESS.md` |
| X100VI films | the four films carried from the X100VI were taken as calibrated | they carried the X100VI's own toe and sensor correction and rendered lifted blacks; they are now carried relative to PROVIA | `reports/X100T_M52_FILM_SIMULATION_ACCURACY.md` |
| Film after restart | the film seemed not to persist across a restart | the run harness saved the card before stock's power-off, the only point where stock writes the film; powering off first fixed it | `reports/X100T_M53_PERSISTENCE.md` |
| SET-UP tabs | SET-UP seemed unreachable in M53 | our key sequence was wrong; all tabs reach | `reports/X100T_M54_NATIVE_MENU_RELIABILITY.md` |
| Settings capacity | the 16-value limit seemed to be stock's | it came from the mod's own file record and memory layout; format 3 holds 32 | `reports/X100T_M57_SETTINGS_V2.md` |
| Memory headroom | M57's larger headroom could read as a size reduction | it is a relocation of the halation tables into the mod state region; total use rose | `reports/X100T_M57_MEMORY_OPTIMIZATION.md` |
| Memory census | M17 seemed to resolve fewer sites than M16 | different metrics were being compared; M19 also found post-indexed loads that earlier analyzers skipped | `reports/X100T_M19_M17_M18_RECONCILIATION.md` |
| Census arithmetic | M25's boot effect total | it was mis-added, and the soundness of M18/M19 transfer was revised | `reports/X100T_M25_HANDOFF.md` |
