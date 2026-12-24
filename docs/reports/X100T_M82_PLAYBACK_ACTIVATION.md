# X100T M82 — Playback activation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Hooks: opt-in `X100T_PLAYBACK=1`, unchanged since M81 (`mod/x100t_playback.c`, `mod/x100t_raf_geometry.c`
and `mod/x100t_shape.c` hash as in records/m81-end). The runs use M81's stage-G plan `reports/m81-prov/plan-m81` on
experimental build 4, with stock (stage A) counterparts. Tools: `reports/m82_tools/hook_words.py`,
`reports/m82_tools/playback_jobs.py` and `reports/m82_tools/playback_measure.py` →
`reports/m82-prov/playback/measure.json`.

## Hook words against the firmware (static)

All eight sites hold the expected stock BL word in X100T 1.11. Each hook replaces exactly that word.

| Group | Site | Entry | Stock target | Expected = firmware |
|---|---|---|---|---|
| playback | 0x1cb6b08 | x100t_playback_encode_index | 0x1cb66fc | 0xebfffefb (yes) |
| playback | 0x1cb6c60 | x100t_playback_encode_index | 0x1cb66fc | 0xebfffea5 (yes) |
| playback | 0x1d016cc | x100t_playback_allowed | 0x1cf8e0c | 0xebffddce (yes) |
| playback | 0x1d02580 | x100t_playback_size_code | 0x9c28a0 | 0xebb300c6 (yes) |
| playback | 0x1d25888 | x100t_playback_class | 0x1d257fc | 0xebffffdb (yes) |
| playback | 0x1d25a38 | x100t_playback_resize | 0x1cfb42c | 0xebff567b (yes) |
| playback | 0x1d38b1c | x100t_playback_allowed | 0x1cf8e0c | 0xebff00ba (yes) |
| raf | 0x1cb5d18 | x100t_raf_records | 0x1ca7998 | 0xebffc71e (yes) |

## CROP (native keys; the 18 added sizes)

| Source | Original | CROP, 3 steps (G) | CROP, 1 step + moved (G, L only) | Stock (A, L only) |
|---|---|---|---|---|
| L 65:24 | 4896×1808 | 768×512 | 2496×1664 | no output; frame stays (supply-off at AUTO POWER OFF) |
| L 4:3 | 4352×3264 | 2496×1664 | 3456×2304 | no output; frame stays (supply-off at AUTO POWER OFF) |
| L 5:4 | 4080×3264 | 2496×1664 | 3456×2304 | no output; frame stays (supply-off at AUTO POWER OFF) |
| L 17:6 | 4896×1728 | 768×512 | 2496×1664 | no output; frame stays (supply-off at AUTO POWER OFF) |
| L 2.35:1 | 4896×2080 | 2496×1664 | 2496×1664 | no output; frame stays (supply-off at AUTO POWER OFF) |
| L 7:6 | 3808×3264 | 2496×1664 | 3456×2304 | no output; frame stays (supply-off at AUTO POWER OFF) |
| M 65:24 | 3456×1280 | 768×512 | — | — |
| M 4:3 | 3072×2304 | 768×512 | — | — |
| M 5:4 | 2880×2304 | 768×512 | — | — |
| M 17:6 | 3456×1216 | 768×512 | — | — |
| M 2.35:1 | 3456×1472 | 768×512 | — | — |
| M 7:6 | 2688×2304 | 768×512 | — | — |
| S 65:24 | 2496×920 | 768×512 | — | — |
| S 4:3 | 2224×1664 | 768×512 | — | — |
| S 5:4 | 2080×1664 | 768×512 | — | — |
| S 17:6 | 2496×880 | 768×512 | — | — |
| S 2.35:1 | 2496×1064 | 768×512 | — | — |
| S 7:6 | 1936×1664 | 768×512 | — | — |

- With the hooks, CROP opens on every added size and writes DSCF0002 at a stock 3:2 size; Exif matches the frame.
- Stock opens no CROP screen for added sizes: the key returns to the frame, and the run ends at stock AUTO POWER OFF
  with no new file (screen s09 of m82-pb-crop-A-l6524 shows the frame with its 4896x1808 caption).
- One zoom step from an L source gives S (wide sources) or M (4:3, 5:4, 7:6).

## Other boundaries

- **ERASE FRAME** of an added size (L 65:24): erased with the hooks and on stock; the card holds no DCIM file
  afterwards.
- **Mixed card** (L 3:2, L 16:9 and all six added ratios at L): all eight files kept and stepped through. On the 7:6
  frame, the hooks show the L size and quality icons; stock shows the raw "3808x3264" caption. Only the last frame was
  captured as a screen in this run, so the other frames' icons rely on M80's per-size info runs.
- **RESIZE**: M81 VERIFIED (B-21 resolved; encoder size index hook), and the code is unchanged. Host tests
  `tests/test_m81_playback.py` cover every allowed pair.
- **Malformed and unsupported sizes**: host tests (`tests/test_m80_playback.py`, `tests/test_m81_raf_geometry.py`)
  refuse unknown frames and records. Not rerun natively in M82.
- **RAW CONVERSION**: stock develops 16:9 and 1:1 to L 3:2 (X100T_M82_STOCK_RAW_BEHAVIOR.md). The hooks' 4896×3264
  result for added sizes (M81) is therefore native-compatible.
- **Protect, cold boot with hooks**: UNEXERCISED in M82.
- The first CROP batch went down two rows (M81's RAF route) and reached RESIZE. It is kept in
  `m59-experimental/m82/pb-misrouted-1`. A batch interrupted by a system fork failure is kept in
  `m59-experimental/m82/pb-interrupted-1`.

## Activation decision per boundary

| Boundary | Evidence | Decision |
|---|---|---|
| Recognition (classification, icons, info) | M80 per-size; M82 mixed card | Opt-in kept: cold boot and PROTECT not exercised with the hooks |
| RESIZE | M81 native + host | Opt-in kept (activates with recognition) |
| CROP | M82, 18 sizes × 3-step zoom, 6 × 1-step | Opt-in kept (activates with recognition) |
| RAW CONVERSION | Stock behavior (B-25 = A) | Compatible as is; no grey-out needed |
| Crop-preserving development | none | Not implemented; optional enhancement, DEFERRED |
| `X100T_RAF_GEOMETRY` | M81 | Stays opt-in |

The default build is unchanged: the hooks are not installed unless `X100T_PLAYBACK=1`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
