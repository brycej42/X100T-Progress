# X100T M80 — native playback of the added aspects (Track A)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only, with no camera. Two environments were used:

* the approved emulator with the approved runner (`x100t_dev.launch … still_effects --native`, current sources);
* experimental builds 4 and 9 through the M80 supervisor (stage G, plans `reports/m80-prov/plan-m80` and `plan-m80-playback`).

**Classification: PARTIAL.**

* Info display and RAW CONVERSION availability are VERIFIED in the emulator for every added size.
* Crop RESIZE is BLOCKED (it stalls).
* The hooks are therefore **opt-in** (`X100T_PLAYBACK=1`), and the default build plays back exactly as M79 did.

## 1. The change

**`mod/x100t_playback.c`**

* Adapted from upstream a private upstream change: Christopher Rudmin, `lib/shaped-capture/playback.c` at `4edb3aab`, for the X-E2. Provenance is in the file header.
* Reused from upstream:
  * the idea of answering stock's size identity for a crop as the stock frame that shares one edge;
  * the shared-edge base selection;
  * the RESIZE rounding to 16×8.
* Rewritten for the X100T:
  * the sites and structures (overlay 4b);
  * the X100T base sizes 4896×3264 / 3456×2304 / 2496×1664 / 768×512;
  * the codes 8/7/6;
  * the classifier value 0x18000.

**Hooks.** Five BL replacements are made in overlay 4b, each verified against its stock BL before writing (`still_effects.py`, `PLAYBACK_SITES`). They are installed only with `X100T_PLAYBACK=1`:

| Site | Stock call | Replacement | Answer for an added size |
|---|---|---|---|
| `0x1d016cc` | `playback_is_allowed_mode_pair` | `x100t_playback_allowed` | 1 |
| `0x1d38b1c` | same | same | 1 |
| `0x1d25888` | classify `0x1d257fc` | `x100t_playback_class` | 0x18000 (3:2) |
| `0x1d25a38` | set_image_parameters `0x1cfb42c` | `x100t_playback_resize` | the request keeps the crop's shape: one edge of the target, the other scaled, rounded to 16×8 |
| `0x1d02580` | `app_copy_text` `0x9c28a0` | `x100t_playback_size_code` | decode-record code 8 / 7 / 6 instead of 9 |

* Every other size, including every stock size and any size that is not 16×8-aligned, gets stock's own answer.
* Nothing is appended to or redirected from a stock table.
* No validation is disabled.

**Footprint.** `x100t_playback.c.o` adds 1,367 bytes of text. The M80 image is 313,204 bytes; its headroom is 14,476 bytes (`reports/m80-prov/layout-m80.json`). The code is linked whether or not the hooks are installed.

## 2. Host tests

`tests/test_m80_playback.py` compiles the mod file for a 32-bit host, against stubs that hold stock's 27 allowed-pair rows read from x100t-111. 23 cases cover:

* the stock table content;
* every added size answered as its stock frame;
* nine near-miss and invalid sizes keeping stock answers;
* every stock size keeping its class and code;
* the crop class;
* eight RESIZE shapes, including upstream's X-E2 values scaled to the X100T;
* the install sites holding the stock calls;
* the opt-in default.

**HOST-ONLY.**

## 3. Emulator results (hooks on)

**Info display and PLAYBACK MENU.** Runs `m80-pb-info-{l,m,s}{32,169,11,6524,43,54,176,235,76}`, FINE+RAW; sheet `reports/m80-prov/info-matrix-sheet.png`.

* All 21 runs show the RAW quality icon with the size letter L, M or S, and "F".
* All 21 runs show the PLAYBACK MENU opening on an enabled RAW CONVERSION row.
* In M79 stock, the added sizes showed their pixel size and RAW CONVERSION was greyed.

| Function | Result | Evidence | Classification |
|---|---|---|---|
| RAW icon + size letter, all 18 added sizes | shown | info matrix | VERIFIED (emulator) |
| RAW CONVERSION offered for the added sizes | enabled | info matrix | VERIFIED (emulator) |
| RAW CONVERSION of L 65:24, executed | JPEG written: DSCF0002 4896×3264 (3:2 full frame), identical on builds 4 and 9 (SHA-256 `b1d8b828e0a5984b…`) | `m80-g-conv6524-b4`, `-b9` | VERIFIED (emulator, experimental builds). The approved runner cannot open RAW CONVERSION (M62: `JPEG marker prefix is invalid`, reproduced in M80 for 3:2 with the hooks off, so it is not caused by M80) |
| Developed geometry | 3:2. The RAF is 3:2 (X100T_M80_RAF_COMPATIBILITY.md), so development cannot restore the crop | same | as designed; the crop is not retained |
| RESIZE offered for L 65:24 | M / S / 640 | `m80-pb-resize-l6524` | VERIFIED (emulator) |
| RESIZE of L 3:2 (control) | DSCF0002 2496×1664 | `m80-pb-resize-l32` | VERIFIED (emulator) |
| RESIZE of an added size, executed | **stalls** at "RESIZE OK?"; no file is written | `m80-pb-resize-*`, and builds 4 and 9 (`m80-g-resize6524-m-b4/b9`) | **BLOCKED** |
| CROP | left stock | — | UNEXERCISED |

## 4. The RESIZE stall

**Isolation.** Experiment-only builds of `x100t_playback.c` (`X100T_PLAYBACK_EXPERIMENT` 1–4) and site omission (`X100T_PLAYBACK_OMIT`) were run as `m80-pb-exp{1,2,3}-l6524-m`, `m80-pb-exp4-l6524`, `m80-pb-dbg-*`, `m80-pb-omit*-l6524` and `m80-pb-watch-{pass,stall}-l6524`:

* Leaving out the resize hook makes RESIZE complete, but stretched to 3456×2304. That is a forbidden 3:2 spoof of the output.
* Passing the stock request through completes 3456×2304; so does changing the request only.
* Writing only the crop-shaped output size into the source record (+0x1d8) **stalls**.
* After that write, no consumer reads the output fields (WATCH). In the passing run, `0x1d00618`, `0x1d0c5f0` and `0x1d16838` read them.
* So the engine job started from `0x1d25698` does not accept a non-table output size.
* Labelling the crop as code 3 (640) gives stock's "640 CANNOT EXECUTE" and a wrong info icon. Rejected.

**Unresolved.** WATCH of the decode-record code word `0x1928f64` during RESIZE saw 0 reads. RESIZE works from a copy (for example `0x1d287a8` stores the code to [r3+0x2c]), and the path that rejects the size was not found in M80.

**Decision.** Rather than ship a RESIZE that hangs, the hooks are opt-in. The crop RESIZE stall is blocker **B-21**, the first M81 item.

## 5. Default build

`X100T_PLAYBACK` unset is the default. With it unset:

* no playback hook is installed;
* the hook words list does not include the sites;
* playback behaves as M79's stock behavior.

The plan `reports/m80-prov/plan-m80` was recorded from this default: 12 hooks, 125 install writes. The hooks-on plan is `plan-m80-playback`: 130 install writes.

**Default-build control** `m80-pb-default-l6524` (L 65:24 FINE+RAW, `X100T_PLAYBACK` unset):

* the info line shows "4896x1808" and no RAW icon;
* the PLAYBACK MENU's RAW CONVERSION row is greyed, as in M79.

The hooks-on run of the same shot shows "RAW L F" and an enabled row. Sheet: `reports/m80-prov/default-vs-hooks.png` (top: default; bottom: hooks on).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
