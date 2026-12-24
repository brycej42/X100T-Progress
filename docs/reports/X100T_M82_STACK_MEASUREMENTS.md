# X100T M82 — Stack measurements

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: still pass **VERIFIED (static bound + dynamic instrumentation)**; RAW CONVERSION, recipe
serialization, settings and playback **PARTIAL (static bounds only)**. Absolute safety margin **UNEXERCISED**: the
stock caller's stack size and depth are not measured.

## Static bounds (`reports/m82_tools/stack_static.py`)

Method: the final sources are compiled once more with `-fstack-usage`; the tool asserts the linked image is
byte-identical to the default (320,412 B). It then builds the call graph from the linked disassembly and sums static
frames along the deepest path from each entry. Stock callees (outside the image) and indirect calls are listed, not
included. Outputs: `reports/m82-prov/stack/static-arm.json` (default), `static-thumb.json` (the four files in Thumb)
and `static-skin.json` (development override, for the stage).

| Entry | Function | ARM bound (B) | Thumb-2 bound (B) | Deepest path (ARM) | Stock targets | Indirect calls |
|---|---|---|---|---|---|---|
| still pass (shooting and RAW CONVERSION) | x100t_fx_begin | 1568 | 1568 | x100t_fx_begin 192 (static), date_stamp 64 (static), x100t_date_stamp_apply 1280 (static), x100t_stamp_text 32 (static) | 8 | 4 |
| pass start | x100t_fx_start | 8 | 8 | x100t_fx_start 8 (static) | 0 | 0 |
| pass submit | x100t_fx_submit | 24 | 24 | x100t_fx_submit 24 (static) | 0 | 0 |
| quality prepared | x100t_fx_quality_prepared | 8 | 8 | x100t_fx_quality_prepared 8 (static) | 0 | 0 |
| settings tick (load/save) | fx_settings_tick | 248 | 244 | fx_settings_tick 24 (static), read_next 8 (static), finish_load 40 (static), fx_films_load 48 (static), publish_library 40 (static), favorite_labels 48 (static), position_of 24 (static), same_file 16 (static) | 7 | 31 |
| recipe save (serialization) | fx_recipe_save_run | 160 | 152 | fx_recipe_save_run 32 (static), serialize_titled 72 (static), put_tone 8 (static), put_int 40 (static), __aeabi_uidiv 8 (static) | 3 | 22 |
| recipe apply (recall) | fx_recipe_apply_stock | 200 | 200 | fx_recipe_apply_stock 168 (static), recipe_write 16 (static), remember 16 (static) | 0 | 31 |
| favorite run | fx_favorite_run | 32 | 32 | fx_favorite_run 16 (static), make_path 16 (static) | 3 | 0 |
| manage run | fx_manage_run | 56 | 60 | fx_manage_run 24 (static), favorite_of 16 (static), same_file 16 (static) | 4 | 0 |
| directory scan | fx_directory_scan | 64 | 64 | fx_directory_scan 16 (static), scan 16 (static), send 32 (static) | 4 | 0 |
| films load | fx_films_load | 176 | 180 | fx_films_load 48 (static), publish_library 40 (static), favorite_labels 48 (static), position_of 24 (static), same_file 16 (static) | 4 | 0 |
| playback allowed | x100t_playback_allowed | 32 | 32 | x100t_playback_allowed 16 (static), playback_base 16 (static) | 1 | 0 |
| playback class | x100t_playback_class | 32 | 32 | x100t_playback_class 16 (static), playback_base 16 (static) | 2 | 0 |
| playback RESIZE parameters | x100t_playback_resize | 104 | 104 | x100t_playback_resize 88 (static), playback_target 16 (static) | 3 | 0 |
| playback size code | x100t_playback_size_code | 32 | 32 | x100t_playback_size_code 16 (static), playback_base 16 (static) | 2 | 0 |
| encoder size index | x100t_playback_encode_index | 48 | 48 | x100t_playback_encode_index 32 (static), playback_base 16 (static) | 2 | 0 |
| RAF records | x100t_raf_records | 148 | 148 | x100t_raf_records 56 (static), x100t_shape_bounds 24 (static), __aeabi_uldivmod 32 (assembly), x100t_ud64 36 (static) | 1 | 0 |
| stage clarity | clarity | inlined | inlined | — | 0 | 0 |
| stage chrome | chrome | 152 | 152 | chrome 40 (static), x70_chrome_prepare 104 (static), __aeabi_uidiv 8 (static) | 0 | 0 |
| stage vignette | vignette | 208 | 208 | vignette 88 (static), x70_tone_prepare 96 (static), x70_tone_active 24 (static) | 2 | 0 |
| stage smooth_skin | smooth_skin | 732 | 732 | smooth_skin 56 (static), x70_smooth_skin_apply 352 (static), x70_smooth_skin_rows 144 (static), d_through 144 (static), x70_smooth_skin_columns 36 (assembly) | 2 | 0 |
| stage grain | grain | 240 | 240 | grain 64 (static), x70_grain_apply_rows 136 (static), apply_groups 40 (static) | 0 | 2 |
| stage halation | halation | inlined | inlined | — | 0 | 0 |
| stage light_leaks | light_leaks | inlined | inlined | — | 0 | 0 |
| stage mono_color | mono_color | 116 | 116 | mono_color 48 (static), __aeabi_uldivmod 32 (assembly), x100t_ud64 36 (static) | 0 | 0 |
| stage film_borders | film_borders | 392 | 392 | film_borders 32 (static), x100t_film_borders_apply 104 (static), strip 120 (static), repeat 136 (static) | 0 | 0 |
| stage negative | negative | 176 | 176 | negative 32 (static), x100t_film_borders_holes 16 (static), conversion_holes 112 (static), __aeabi_idiv 16 (static) | 0 | 0 |
| stage date_stamp | date_stamp | 1376 | 1376 | date_stamp 64 (static), x100t_date_stamp_apply 1280 (static), x100t_stamp_text 32 (static) | 0 | 0 |

- The still pass (shooting and RAW CONVERSION share `x100t_fx_begin`) is bounded at **1,568 B** in both ARM and
  Thumb builds. DATE STAMP's text rendering sets it (`x100t_date_stamp_apply`, 1,280 B frame). SMOOTH SKIN's stage is
  732 B, so it does not deepen the pass.
- In ARM, recipe serialization (save) is 160 B and recipe apply 200 B. The settings tick (load/save) is 248 B.
  Playback RESIZE parameters are 104 B and RAF records 148 B. In Thumb, save drops to 152 B and the settings tick to
  244 B; films load and manage run grow by 4 B (180 B, 60 B). Clarity, halation and light leaks are inlined into the pass.

## Dynamic instrumentation (`reports/m82_tools/stack_runs.py`)

M81's verified instrumentation (`X100T_PIPELINE_MEMORY`) samples the stack pointer and the lease's high-water mark at
every stage boundary (`x100t_fx_pipeline`). Here it runs in an M82 build with SMOOTH SKIN chosen natively. Addresses
come from that build (`reports/m82-prov/stack/peek-pipeline.json`).

| Run | Lease bytes | Lease peak | SP at entry | Lowest SP at boundaries | SMOOTH SKIN report |
|---|---|---|---|---|---|
| m82-st-every-l32 (every effect + VIGNETTE STRONG + SMOOTH SKIN STRONG) | 2,466,592 | 503,168 | 0xD7E9C8 | 0xD7E9C8 | applied, level 2 |
| m82-st-skin-l32 (SMOOTH SKIN STRONG only) | 2,466,592 | 95,264 | 0xD7E9C8 | 0xD7E9C8 | applied, level 2 |
| M81 m81-pipe2-every-l32 (development override) | 2,466,592 | 503,168 | 0xD7E9C8 | 0xD7E9C8 | applied, level 2 |

- The boundary samples sit in the pass's own frame, so they show no drift between stages (lowest = entry); they do not
  see callee depth. The static bound above is the evidence for callee depth.
- The lease peak with every effect matches M81 exactly. SMOOTH SKIN alone uses 95,264 B of the 2,466,592 B lease
  (the 95,240 B scratch plus alignment).

## Incident

The first launch of the dynamic runs imported M81's `pipeline_runs.peek()`. That function rewrote the sealed
`reports/m81-prov/pipeline/peek.json` with identical bytes: its SHA-256 efa973a2… still matches records/m81-end, and
only its modification time changed. It would also have peeked M81's addresses. The runs were stopped and archived
(`m59-experimental/m82/stack-failed-1`, with a README). The M82 tool now builds its own peek file in M82's
provenance.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
