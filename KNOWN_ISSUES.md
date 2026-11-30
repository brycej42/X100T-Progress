# Known issues

| Issue | Detail | Where |
|---|---|---|
| Not independently buildable | needs firmware, the patched FujiMod emulator, private facts, Taylor Chapman's engines and four held-back files | DEPENDENCIES.md |
| The package refuses to import without the emulator | `import x100t_dev` and `tests/conftest.py` verify the emulator's hash first (fail closed). Host tools must bypass the initializer | docs/RUNNING_INDEPENDENTLY.md |
| Tests read unpublished evidence | in isolation 170 of 1,083 collected tests pass; most check recorded runs that are not published | `tests/`, docs/RUNNING_INDEPENDENTLY.md |
| Four files held back | the film assets and sources, the Color Chrome study pass and the film processing adapter. Their callers' imports fail | docs/HELD_BACK.md |
| Private references replaced | personal paths, private commit ids, pull requests, branches and the repository name are replaced by neutral placeholders (`<DEV>`, `<PRIVATE_CHECKOUT>`, `<private rev>`, "a private upstream change"). This happens in code strings too, so code that uses them runs only with the private checkout. Relative paths into that checkout (`decomp/…`, `tools/…`, `parents[4]`) are kept in code, and are marked as private in documents | MANIFEST.md, DEPENDENCIES.md |
| Halation flooding | large white areas light neighboring dark areas (the engine's design); LARGE widens it | M45 reliability, M47 image quality |
| Clarity cost | about 1.04 billion emulated instructions per shot | M47 reports |
| REALISTIC value 1 px off | whole layout units move text by 9/8 px steps | M47 image quality |
| Tab window | SETUP 3 is visible only while selected (nine tabs in eight slots) | M46 architecture |
| Glyph text | our menu values are glyph strings, slightly narrower than stock's bitmaps | M46 stock UI |
| Grain seed | varies per power-on through the camera clock: not hardware verified | M45 reliability |
| Color accuracy | the emulated still model uses X-E2 sensor data | M45 reliability |
| Historical run tools | M43–M45 run tools drive the pre-M46 menu layout | `tools/m43_tools`–`m45_tools` |
| Emulator build hash | a rebuilt emulator will not match `emulator_identity.py`'s approved hash; set your own after verifying the patched sources | emulator-patches/README.md |
| Memory | candidate region and lease availability unverified on hardware | SAFETY.md |
