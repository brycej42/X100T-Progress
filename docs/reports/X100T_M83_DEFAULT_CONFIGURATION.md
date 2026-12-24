# X100T M83 — Default configuration

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17.

## 1. Final configuration

**All-ARM, `-O2` hot engines with `-Oz` for the four management files (recipes, directory, settings, profiles) and
`-Os` for `tone_fx.c` (unchanged), playback hooks off, RAF geometry off, SMOOTH SKIN native and OFF by default.**

| Measure | Value |
|---|---|
| Image | 320,700 B, SHA-256 c5c5097c… |
| Headroom | 6,980 B of 327,680 B (0x5A0000–0x5F0000) |
| Install plan | `reports/m83-prov/plan-m83` (136 rows, 12 hooks) |
| Change from M82 | +288 B (B-26 partial recipes) |

The M83 switches all stay opt-in. None is set in the final regression or in the seal's configuration:

| Switch | Values | Status |
|---|---|---|
| `X100T_THUMB` | the four size-optimized files | **QUALIFIED IN EMULATION, opt-in**; ARM is the default and the fallback |
| `X100T_PLAYBACK` | 1 | **QUALIFIED IN EMULATION, opt-in** |
| `X100T_RAF_GEOMETRY` | 1 | opt-in, unchanged (not exercised in M83) |
| `-Oz` candidates (COMPILER_OPTIMIZATION) | four | measured only; none adopted |

## 2. Configuration matrix (`reports/m83-prov/build-matrix/matrix.json`, frozen source)

| Configuration | Image | Headroom | SHA-256 |
|---|---|---|---|
| ARM, playback 0 | 320,700 | 6,980 | c5c5097c… |
| ARM, playback 1 | 320,700 | 6,980 | same image (hooks are install-time) |
| Thumb, playback 0/1 | 306,428 | 21,252 | 0dd055e5… |
| ARM, -Oz candidates | 317,944 | 9,736 | 29fed6fb… |
| Thumb, -Oz candidates | 303,704 | 23,976 | 30a2f921… |

## 3. Why Thumb is not the default

Thumb passed every M83 acceptance check in emulation (X100T_M83_THUMB2_QUALIFICATION.md):

- 0 interworking defects;
- 21 replayed pairs with no unexplained difference, and identical JPEG pixels and card files;
- native store PCs showing the four Thumb files executing in Thumb state;
- the full suite passing with Thumb images and the same 79 handled faults;
- identical static stack bounds.

It stays opt-in for two reasons:

1. **It needs four kernel writes outside the mod region.** a private upstream change correction rewrites the EXR II kernel's
   exception returns at 0x40360, 0x438f4, 0xd0360 and 0xd38f4. The ARM image needs none of them. No region is verified
   on hardware (B-01), and widening the default patch footprint into the kernel's exception path is not justified by
   space alone.
2. **The ARM image fits.** It has 6,980 B of headroom, and nothing in M83 needs the 14,272 B Thumb saves.

## 4. Why playback stays opt-in

The hooks passed every Track B check:

- RESIZE for all 36 added-size transitions, M81's set rerun on this image;
- three mixed cards with per-frame screens, two of them with per-frame PLAYBACK MENUs, a stock power-off and a cold
  boot;
- PROTECT and ERASE on stock and added frames;
- malformed, foreign and missing-pair files;
- stock S RAW development.

CROP was qualified in M82 and not rerun on this image. The hooks stay opt-in because making them the default adds
seven stock-code sites to the default install, and the default configuration was qualified in M83 without them:

- the Thumb pairs ran playback only for the two RESIZE sources;
- the final regression runs the default plan.

Activating them requires requalifying the default with the hooks on. That is ranked for M84.

## 5. Fallback

Clearing every switch reproduces this configuration. The ARM image is what `still_effects.build()` links when no
switch is set; the final regression ran it.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
