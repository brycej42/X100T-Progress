# X100T M84 — Native playback as the default

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Native playback hooks are now the default emulator configuration. VERIFIED in the emulator.**
`X100T_PLAYBACK=0` builds the explicit playback-disabled configuration, which was the M80–M83 default. RAF_GEOMETRY
stays opt-in, and stock RAW conversion (L 3:2) is unchanged.

## 1. Configurations

M84 configurations, experimental runner build 4:

| Configuration | Thumb files | Playback hooks | Plan |
|---|---|---|---|
| A | none (ARM) | off | `plan-m84-arm-pb0` |
| B | none (ARM) | on | `plan-m84-arm-pb1` |
| C | four | off | `plan-m84-thumb-pb0` |
| D | four | on | `plan-m84-thumb-pb1` |

D is the new default.

## 2. CROP on all 18 added sizes

Evidence: `reports/m84-prov/playback/crop.json`, `crop-route.json`, measured by `playback_measure.py`. The source
for each size is an M80 card image of that size. The route is native: playback, MENU, CROP, zoom, H/V moves, clamping
at all four edges, OK, save.

| Check | B (ARM) | D (Thumb) |
|---|---|---|
| CROP offered and opened | 18/18 | 18/18 |
| Source identified (crop window inside the source, aspect kept) | 18/18 | 18/18 |
| Zoom, H/V movement and clamping | 18/18 | 18/18 |
| Output | 18/18 valid JPEG with Exif and a 160×120 thumbnail | the same |
| Source preserved, card directory consistent | 18/18 | 18/18 |
| Cold-boot playback of the saved card | 18/18 | 18/18 |

* B's and D's measurements are identical for all 18 sizes: windows, zoom steps, moves and clamp counts.
* Output dimensions follow stock's CROP rule: 768×512 for small windows, 2496×1664 for large ones.
* Wide-source reruns (`crop2`: L 65:24, L 17:6, L 2.35:1, B and D) pass with identical results.

Stock controls (A, and C without hooks), on L 65:24, 4:3, 5:4, 17:6, 2.35:1 and 7:6: stock opens no CROP screen for an
added-ratio image. Each control job then ends at the camera's own auto power-off ("supply off: power hold FFF88084
bit 0 released"), as in M82. The supervisor's `--auto-power-off` only declares an expectation; it does not set the
camera's APO. These controls show the hooks are what make CROP available.

## 3. Mixed cards

`mixed.json` covers two cards mixing stock and added-ratio frames:

* mixed4 (10 frames): stock L 3:2, S 1:1 FINE+RAW, M 16:9, a RESIZE output, a CROP output, ULTRAFINE, added L/S 65:24 and
  L 7:6.
* mixed5: added L 4:3 FINE+RAW, M 65:24, L 17:6, L 2.35:1 and stock frames.

Each card was browsed before and after cold boot in B, D and A.

* B equals D on every saved screen (30/30 and 18/18). In every configuration the files stay constant and the medium
  changes once.
* B differs from stock (A) only on added-ratio frames. Stock frames render identically, so **stock playback of stock
  images is unchanged**. The differences: the shaped frame identification, and on the added L 4:3 RAF, RAW CONVERSION
  is available with hooks and unavailable in stock. The conversion itself stays stock (L 3:2).

## 4. Installed hooks per configuration

`reports/m84-prov/defaults/configurations.json`, `default_config.py`:

| Configuration | Image | Hooks |
|---|---|---|
| default (no switches) | 306,428 B, 0dd055e5 | 37 |
| A | 320,700 B, c5c5097c | 30 |
| B | 320,700 B, c5c5097c | 37 |
| C | 306,428 B, 0dd055e5 | 30 |
| D | 306,428 B, 0dd055e5 | 37 |

The 30 base hooks are 22 menu sites, 5 profile sites and 3 setting sites. Playback adds the 7 PLAYBACK_SITES:
0x1cb6b08, 0x1cb6c60, 0x1d016cc, 0x1d02580, 0x1d25888, 0x1d25a38 and 0x1d38b1c. RAF geometry and framing add none unless opted in. Playback
changes only hook words, so the image bytes are the same with and without it.

## 5. Changes

* `still_effects.py`: `PLAYBACK = os.environ.get('X100T_PLAYBACK', '1') != '0'`.
* `tests/test_m80_playback.py::test_playback_hooks_are_opt_in` became `test_playback_hooks_follow_the_default`.
  This is an annotated historic correction: it now asserts the switch follows the new default. No assertion was
  removed.
* The M84 tools (plans, build matrix, stack runs) now name ARM and playback-off explicitly.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
