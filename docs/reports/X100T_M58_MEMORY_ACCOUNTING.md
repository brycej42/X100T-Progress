# X100T M58: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-04. Static layout evidence from `memory_layout.py` on the final M58 build, compared with M57's sealed budget. Budget file: `reports/m58-prov/budget.json` (`reports/m58_tools/budget.py`); layout: `reports/m58-prov/memory-layout.json`.

A passing layout is not hardware evidence. Every region remains a **candidate**. **NO SAFE REGION VERIFIED.**

## Totals

| | M57 | M58 | Change |
|---|---|---|---|
| Mod image (limit 327,680) | 289,712 | **292,116** | +2,404 |
| Headroom | 37,968 | **35,564** | −2,404 |
| `.text` (code, constants, the NEGATIVE table) | 95,504 | 97,896 | +2,392 |
| `.bss` in the image | 194,160 | 194,164 | +4 |
| Mod state blocks (end offset) | 0x2ca0 (11,424) | 0x2cc0 (11,456) | +32 |
| Mod state used, with `.state_bss` (limit 65,536) | 48,456 | 48,456 | 0 |
| Candidate total (image + mod state used) | 338,168 | 340,572 | +2,404 |

The new 32-byte block ends below `.state_bss` (0x5f3000), so the mod state region's high-water mark is unchanged.

## By category

| Category | M58 use | Notes |
|---|---|---|
| **Image** | +2,404 bytes | By object: `x100t_negative.c` +1,339 (new: code and the 768-byte generated table, three 256-entry channel curves); `x100t_still_effects.c` +460 (NEGATIVE pass, ULTRAFINE arming and table writer, the once-per-capture window restart); `x100t_fx_settings.c` +272 (format 3 header word, mode choice, key translation); `x100t_film_borders.c` +252 (holes on the negative, clear-base rebate); `x100t_still_entry.S` +64 (prepare and IMAGE QUALITY entries); `x100t_fx_recipes.c` +12 (recipe key `negative`) |
| **Resident state** | +32 bytes | `x100t_fx_quality` at mod state +0x2ca0 (mode word and seven report words). NEGATIVE's value is word 17 of the existing values block; settings format 3 already had room for it |
| **Settings file** | 0 bytes | Format 3 is unchanged in size. The header word M57 wrote as `reserved_header` (always 0) now carries the global ULTRAFINE mode. M57 neither checks nor changes that word |
| **Menu data** (host-placed, 0x510000–0x600000) | about 450 bytes plus 4 text entries | IMAGE QUALITY's children (8 pairs, 64 bytes), records (8 rows, 256 bytes) and value rows (8 rows, 128 bytes); NEGATIVE's CREATIVE EFFECTS row and list reuse M46's page machinery |
| **Scratch** | 0 | NEGATIVE works in place on the encoder's plane, inside the saved window, one CbYCrY pair at a time (six table lookups: each pixel's R, G and B). No buffer |
| **Temporary allocations** | 0 | Neither feature allocates. The perforations after NEGATIVE are drawn by the existing border code |
| **Stock tables written** | 128 bytes | ULTRAFINE overwrites stock's two quantizer tables (0x18ccf90 luminance, 0x18cc900 chrominance, 64 bytes each) once per armed shot, right after stock fills them. Stock's next preparation (each retry, the RAF preview, the next shot) refills them |
| **Encoder output** | bounded | ULTRAFINE uses FINE's own destination (capacity 11,985,408 bytes). When the all-ones first encode does not fit, stock's retry ladder raises the scale and refills the tables with stock values. The output can never exceed stock FINE's limit, and no allocation check is bypassed |
| **Stack** | 24 bytes more at most | `x100t_quality_entry` pushes six words before calling the choice handler, which calls stock's two input setters |
| **Spill region** | off | `X100T_FX_SPILL` stays unset; no M58 run used it |

## Largest symbols (M58)

Unchanged from M57: `tables` (chrome) 50,372; `x100t_halo_tables` 36,168 (mod state `.state_bss`); `x70_grain_patterns` 32,768; `canvas` 30,720; `filtered` 16,384; `lanes` 12,288; `pristine_records` 10,240; `x70_grain_table` 8,192.

## Not changed

- No optimization level changed.
- Taylor's engines are byte-identical: `adapted/taylor` and `adapted/x100t/halation` are checked against `records/m57-end/sources.sha256` in the regression.
- No region was promoted. The candidate regions, their owners and lifetimes are M57's.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
