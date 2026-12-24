# Known issues

| Issue | Detail | Where |
|---|---|---|
| Not independently buildable | needs firmware, the patched FujiMod emulator, private facts, Taylor Chapman's and Christopher Rudmin's engines and ten held-back files | DEPENDENCIES.md |
| The package refuses to import without the emulator | `import x100t_dev` and `tests/conftest.py` verify the emulator's hash first (fail closed). Host tools must bypass the initializer | docs/RUNNING_INDEPENDENTLY.md |
| Tests read unpublished evidence | in isolation 217 of 1,299 collected tests pass; most check recorded runs that are not published | `tests/`, docs/RUNNING_INDEPENDENTLY.md |
| Ten files held back | the film assets and sources, the Color Chrome study pass, the film processing adapter, the MONOCHROMATIC COLOR stage and its test, the grain reference, and the playback and RAF geometry hooks. Their callers' imports fail | docs/HELD_BACK.md |
| Menu icon sources not published | the RECIPES, LIGHT LEAKS, FILM BORDERS / CREATIVE EFFECTS, DATE STAMP and MONOCHROMATIC COLOR icons are original drawings, but their generators sit in the adaptation tree beside Taylor Chapman's code and write icon binaries built on a stock plate template | DEPENDENCIES.md |
| Private references replaced | personal paths, private commit ids, pull requests, branches and the repository name are replaced by neutral placeholders (`<DEV>`, `<PRIVATE_CHECKOUT>`, `<private rev>`, "a private upstream change"). This happens in code strings too, so code that uses them runs only with the private checkout. Relative paths into that checkout (`decomp/…`, `tools/…`, `parents[4]`) are kept in code, and are marked as private in documents | MANIFEST.md, DEPENDENCIES.md |
| Halation flooding | large white areas light neighboring dark areas (the engine's design); LARGE widens it | M45 reliability, M47 image quality |
| Effect cost | clarity about 0.54 billion emulated instructions per shot (M48, from 1.04); every effect with leaks, a 35-TO-120 border and a TIME stamp about 1.8 billion; the ORANGE LED glow about 2.7 times a plain stamp | M48 performance, M57 handoff |
| REALISTIC value 1 px off | whole layout units move text by 9/8 px steps | M47 image quality |
| Tab window | SETUP 3 is visible only while selected (nine tabs in eight slots) | M46 architecture, M54 menu reliability |
| Glyph text | our menu values are glyph strings, slightly narrower than stock's bitmaps | M46 stock UI |
| Grain and leak seeds | vary per power-on through the camera clock: not hardware verified | M45 reliability, M55 light leaks |
| Color accuracy | the emulated still model uses X-E2 sensor data; the added films are approximations, with no X100T or X100VI photograph compared | M45 reliability, M52 film accuracy |
| Recipes in camera | at most 32 recipes, by file name; no native filtering, import or export; card-fault recovery statuses −47/−48/−49 not exercised | M49–M53, M61–M87 reports |
| Recipe EXIF | host only: the capture buffer's capacity is not identified, so in-camera writing stays blocked | M50 capture metadata |
| Half-step tone | an original approximation; no stock metadata field records a half step, so RAW CONVERSION develops the whole step | M72–M74 reports |
| Added aspect ratios | the remaining-frames figure shows the size's 3:2 count (B-16); the optical viewfinder is not modeled (B-30) | M75–M87 reports |
| Playback in emulation | stops answering at its fifth or sixth visit in one power-on, with stock firmware too (B-31) | M87 reports |
| Movies | no movie file is saved in emulation (B-10) | M87 movie |
| RAW CONVERSION | halation and clarity are skipped (no spare memory during a conversion); a missing card film develops as PROVIA without a warning | M68 reports |
| Emulator limits | shutter speeds outside 1/60–1/500 render wrongly; noise reduction is not modeled; the sensor scene is not colorimetric; wireless connection and PC AUTO SAVE do not complete | blocker database |
| VIGNETTE, SMOOTH SKIN | their engines are Taylor Chapman's and Christopher Rudmin's and are not published; SMOOTH SKIN is not skin-selective and was checked only on procedural portraits | M79–M83 reports |
| Film borders | own 5×7 dot font (square dots, no anti-aliasing); the frame number is not saved across power-off | M56 film borders |
| Date stamp | no stock "clock not set" flag was identified, so an unset clock stamps what EXIF records; years outside 2000–2099 draw nothing | M57 date stamp |
| Experimental emulator builds | opt-in, not approved; their local patches are not published here | emulator-patches/README.md |
| Settings downgrade | a build reading a later settings format refuses it and leaves the card read-only for settings, rather than truncating | M57 settings migration |
| Historical run tools | earlier milestones' run tools drive the menu layout of their time | `tools/m43_tools`–`m86_tools` |
| Emulator build hash | a rebuilt emulator will not match `emulator_identity.py`'s approved hash; set your own after verifying the patched sources | emulator-patches/README.md |
| Memory | candidate region and lease availability unverified on hardware; the 0x2488000 spill range is UNKNOWN for hardware and off by default | SAFETY.md, M51 additional region |
