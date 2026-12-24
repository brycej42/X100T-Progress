# X100T feature compatibility matrix

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Source: `fujimod.json` (private source) (29 modules), `src/x100t_dev/feature_matrix.py`, `reports/feature-matrix.json`. fujimod.com lists 28, without `raw-teleconverter`, and shows X100T as "Not yet".

**Having X70 source does not mean ported.** Only `film-sims` runs on X100T, through a separate adapter, and only in the emulator. "Located" counts hook names in the module and its libraries found in X100T symbols. Located is not verified: 385 symbols are unconfirmed. Hook-name counts miss expression hooks, so `mod_requirements` in `facts.json` is larger.

| Priority | Module | X70 source | Hook names located | X100T hardware view | State | Blocker | Test |
|---|---|---|---|---|---|---|---|
| Done | `film-sims` | `film-sims` (private source) | 23 of 38 | Same film word layout. LCD, EVF, OVF unaffected | Emulator: working through X100T adapter | Q selection needs dial; RAW untested | Recorded suite |
| 1 | `film-editor` | `film-editor` (private source) | 38 of 58 | No touch. Keys and dials only | Card films load and process; on-camera editor blocked | lib/menu canvas port, code region | Each edit through native keys |
| 2 | `card-films` | `card-films` (private source) | 23 of 38 | SD card present | Sixteen slots by default (IDs 200-215) found by the NNN file rule, with `base`, overrides, missing-film fallback, duplicate and corrupt-file rejection; all 20 release gates pass (emulator only) | Physical safety blockers only | Each base against stock |
| 3 | `recipes` | `recipes` (private source) | 44 of 56 | Read from card: film, effects, tone group, manual and Auto ISO with presets, dynamic range and white balance apply at slot recall, all or nothing | Met in emulation; card films found by the NNN file rule, 16 slots by default (20 of 20 release gates; Q icons approved by visual review); JPEG blocked at ISO 2500 and above; EV unsupported; stock choices kept; no camera UI | Menu port; EV needs a virtual dial | State, EXIF, registers and JPEG against stock menus |
| 4 | `framing-guideline` | `framing-guideline` (private source) | 49 of 71 | LCD and EVF: likely. **OVF: cannot draw through this path**; hybrid overlay Unknown | Not started | Display layers unmapped | Each guide at each output |
| 5 | `aspect-ratio` | `aspect-ratio` (private source) | 68 of 90 | Sensor crop; 65:24 and 2.35:1 are crops | Not started | Capture geometry, 90 hook names | Each ratio saved |
| 6 | `surround-view` | `surround-view` (private source) | 49 of 71 | Depends on aspect ratio. OVF Unknown | Not started | Aspect ratio first | Each mode |
| 7 | `controls` | `controls` (private source) | 44 of 62 | Has aperture ring, shutter and EV dials, control ring, OVF lever. Different from X70; no X70 touch | Not started | Command dial transport missing | Each binding |
| 8 | `menu-theme` | `menu-theme` (private source) | 36 of 47 | Display only | Not started | Resource hooks | Each theme rendered |
| 9 | `overlay-opacity` | `overlay-opacity` (private source) | 44 of 61 | Listed for X70, X-E2, X-E2S only. LCD and EVF Unknown | Not started | Compositor model on X100T | Opacity pixels |
| 10 | `jpeg-max` | `jpeg-max` (private source) | 40 of 61 | Same JPEG block family | Not started | Quant table hooks unlocated | File size and tables |
| 11 | `noise-reduction` | `noise-reduction` (private source) | 36 of 51 | Same still stage family | Not started | Menu rows | Word asserts |
| 12 | `highlight-meter` | `highlight-meter` (private source) | 36 of 47 | Live image needed | Not started | Live scene input | Meter on known scene |
| 12 | `raw-exposure` | `raw-exposure` (private source) | 0 of 0 | Lists X70 only | Not started | Needs port of its target | Meter on known scene |
| 13 | `raw-view` | `raw-view` (private source) | 46 of 67 | Needs display and capture | Not started | Depends on film library | View on known RAW |
| 14 | `snap-focus` | `snap-focus` (private source) | 44 of 62 | X100T has manual focus by ring; drive path differs | Not started | Focus device model absent | Preset distance reached |
| 15 | `sd-volume-name` | `sd-volume-name` (private source) | 44 of 56 | Card only | Not started | Format path | Volume label after format |
| 15 | `date-folders` | `date-folders` (private source) | 44 of 56 | Card only | Not started | Save-data hooks | Folders on virtual card |
| 16 | `af` | `af` (private source) | 4 of 10 | AF device models absent in graph | Deferred | AF hardware models | AF walkthrough |
| 16 | `fujimod` | `fujimod` (private source) | 44 of 62 | Identity overlay | Deferred | Mod load path | Overlay renders |
| 16 | `f-log` | `f-log` (private source) | 50 of 79 | Lists X70 only. Movie path; codec model absent | Deferred | AvcCodecControl | Movie walkthrough |
| 16 | `hdmi-rec` | `hdmi-rec` (private source) | 36 of 50 | HDMI present in the catalog | Deferred | Compositor | Output asserts |
| 16 | `usb-debug` | `usb-debug` (private source) | 0 of 0 | USB present | Deferred | Camera-facing: review before any work | None yet |
| 16 | `bug-report` | `bug-report` (private source) | 47 of 66 | Needs Side Fn mapping | Deferred | Key binding | Archive written |
| Review | `raw-teleconverter` | `raw-teleconverter` (private source) | 0 of 2 | X100T has a digital teleconverter; compatibility Unknown | Not started | RAF metadata | RAW crop |
| Exclude | `desqueeze` | `desqueeze` (private source) | 41 of 62 | Fixed 23 mm lens. Adapter use impractical | Excluded for now | Reopen on request | None |
| Exclude | `desqueeze-jpeg` | `desqueeze-jpeg` (private source) | 54 of 65 | Same | Excluded for now | Reopen on request | None |
| Exclude | `menu-tap` | `menu-tap` (private source) | 39 of 70 | **No touch hardware** in the X100T catalog; lists X70 only | Excluded | Hardware absent | None |
| Dev | `af-scene-capture` | `af-scene-capture` (private source) | 48 of 70 | Developer tool | Deferred | AF first | None yet |

## Outputs

| Output | Status |
|---|---|
| LCD | Emulated, screenshots in this project |
| EVF | Unknown. Not separately tested |
| Optical viewfinder | Unknown. Overlay features cannot assume the LCD path reaches it |

## Unmerged contributor work

Taylor Chapman (heytchap). Details, hook matches and test counts: `X100T_HEYTCHAP_AUDIT.md`. None of these is ported. Reuse needs permission.

| Feature | Source | Tests on branch | X100T state | Blocker |
|---|---|---|---|---|
| Grain | a private branch: `lib/grain`, `film-grain` | Yes | **Emulated ARM, nested native menus, C1–C7, two-file card storage** | Code region, real timing |
| Color Chrome, FX Blue | a private branch: `lib/color-chrome` | Yes | **Emulated ARM, nested native menus, C1–C7, two-file card storage** | Code region, X100T calibration |
| Halation, with RED | a private upstream change: `lib/halation` | Yes | **Emulated ARM, nested native menus, C1–C7, two-file card storage; WARM, RED, NEUTRAL** | Nested page, code region; no camera run anywhere |
| Core-1 jobs | a private upstream change: `lib/core1-job`, `lib/plane-bands` | Yes | Submitters matched; not run | Two ambiguous helpers |
| Still pass chain | `lib/still-passes` | Shared | Seam matched by code | Trace on X100T |
| ACROS | a private upstream change | Yes | Compared; ours retained | References |
| LEICA X | a private branch | Yes | Not started | Card films, Color Chrome |
| Dynamic Range Priority | a private branch | Yes | Not started | `ui_apply_setting` not found |
| Tone Curve | `tone-curve`; a private branch | Yes | Stock curve registers found; override and half step work under emulation | Menu ABI, settings; RGB curves not assessed |
| High ISO NR removal | `noise-reduction` on `main` | Yes | Strength registers found; not ready | **Emulator does not model NR pixels**; menu |

## Full branch audit

All branches and PRs: `X100T_BRANCH_COMPATIBILITY_MATRIX.md`, `X100T_REPOSITORY_AUDIT.md`.

## Not from FujiMod

| Feature | Status |
|---|---|
| Grain engine | See `X100T_GRAIN_RESEARCH.md` |
| ACROS | See `X100T_ACROS_RESEARCH.md` |
| Film Roll mode | Future; needs reliable selection, persistence and the Film Editor |

## Update 2026-11-12, milestone 22: live upstream tracker + classification

The current upstream FujiMod tracker was fetched from fujimod.com (2026-11-12): X100T 1.11 shows 56 FujiMod features (62 FujiMod items incl. 6 build), all marked "Not yet" upstream. Classified for X100T: 3 EMULATOR_ONLY (film-sims, card-films, recipes), 53 NOT_IMPLEMENTED, 0 VERIFIED_OFFLINE. Full feature-by-feature matrix + offline roadmap in `X100T_M22_FEATURE_MATRIX.md`; machine-readable DB in `reports/m22-prov/fujimod_tracker.json`. An X70 pass is never an X100T pass; no feature complete without X100T-specific proof.

## Update 2026-11-12, milestone 23: legacy/current diff + roadmap
Legacy-71 vs current-115 feature diff: 28 legacy / 56 current features, 26 shared, 2 legacy-only (af, af-scene-capture), 30 upstream-new; both snapshots preserved (`reports/m23-prov/tracker_diff.json`). Offline roadmap (`X100T_FEATURE_ROADMAP.md`): 10 trivially-emulator-only, 26 partial-offline, 15 hardware-blocked, 5 other. 3 EMULATOR_ONLY (film-sims/card-films/recipes) mapped to existing passing emulator tests; 0 VERIFIED_OFFLINE. No feature implemented.

## Update 2026-11-16, milestone 25: tracker reconciliation
`reports/m25-prov/fujimod_tracker_m25.json` keeps both snapshots verbatim and adds one enriched record per item with status and tractability as separate dimensions. Checkpoint statuses after M25 (each snapshot): 3 VERIFIED_OFFLINE (update registered/unpacked; FF80 located; settings layout located) and 10 EMULATOR_ONLY (adds Boot, Record picture, Control input, Menus, Film simulations, Playback picture, SD — each backed by passing emulator tests). Features unchanged: 3 EMULATOR_ONLY, 53 NOT_IMPLEMENTED, 0 VERIFIED_OFFLINE. The new host recipe editor supports `recipes` but is not the FujiMod `film-editor`. Details: `X100T_M25_FUJIMOD_FEATURE_TRACKER.md`.

## Update 2026-11-16, milestone 26: no status changes

`reports/m26-prov/fujimod_tracker_m26.json`: 186 records, **0 status changes**, no new VERIFIED_OFFLINE.

- `recipes` stays EMULATOR_ONLY. It gains editor-to-emulator recall evidence:
  - film and DR reach stock with an allowed ISO;
  - DR without a sufficient ISO is refused and rolled back exactly.
- Roadmap stubs: recipe-exif (host prototype string only), hide-films, menu-order. Feasibility notes for date-folders and sd-volume-name.

Details: `X100T_M26_TRACKER_AND_ROADMAP.md`.

## Update 2026-11-18, milestone 27: no status changes

`reports/m27-prov/fujimod_tracker_m27.json`: 186 records, with the 71/115 checklists and 28/56 feature inventories preserved. **0 status changes**; features stay at 3 EMULATOR_ONLY and 53 NOT_IMPLEMENTED.

- **Notes added:** film-editor and menu-order (menu ABI verified), controls (upstream catalog corroborates our dial), software-nd (distinct from the built-in ND).
- **Status-review candidates:** color-chrome, film-grain and halation. Our emulator runs all three, but no acceptance test has been specified.
- **Upstream opportunities:** a separate 9-item `roadmap_m27` list.

## Update 2026-11-18, milestone 28: no status changes

`reports/m28-prov/fujimod_tracker_m28.json`: 0 status changes; features stay 3 EMULATOR_ONLY / 53 NOT_IMPLEMENTED.

- **hide-films:** PARTIAL note. Card films work in the emulator; built-in films, the default set and the HIDE FILMS page are missing.
- **controls:** note added (dial decoder located).

## Update 2026-11-19, milestone 29: hide-films EMULATOR_ONLY

The first status change since M25. `hide-films` (current F37): NOT_IMPLEMENTED → **EMULATOR_ONLY**, backed by `test_m28_hide_films` and `test_m29_hide_builtin`.

- Built-in and card films are hidden by `films.hidden`; the selected film is kept.
- There is no on-camera page and no default set.

Counts: **4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED**.

## Update 2026-11-19, milestone 30: no status changes

Counts stay 4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED.

- **hide-films** gains the host page model and end-to-end page tests.
- **recipe-exif** stays NOT_IMPLEMENTED: it has a host SD transform only, not an in-camera writer.

## Update 2026-11-19, milestone 31: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m31-prov/fujimod_tracker_m31.json`). Hide films: ID validation fixed. Recipe EXIF: idempotent, segment limit exact, thumbnail and MakerNote preserved; still host only (NOT_IMPLEMENTED). See `X100T_M31_FEATURES.md`.

## Update 2026-11-19, milestone 32: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m32-prov/fujimod_tracker_m32.json`).

- **Hide films (EMULATOR_ONLY):** a hidden film's output is unchanged. Picker defect: after a recall into a hidden film, the current film has no row (not fixed).
- **Recipe EXIF (NOT_IMPLEMENTED):** host transform verified metadata-only.

See `X100T_M32_FEATURES_AND_TESTS.md`.

## Update 2026-11-19, milestone 33: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m33-prov/fujimod_tracker_m33.json`). Hide films (EMULATOR_ONLY): the picker defect is fixed in the emulator mod and the current hidden film keeps its row and highlight. Recipe EXIF: NOT_IMPLEMENTED (host only).

## Update 2026-11-19, milestone 34: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m34-prov/fujimod_tracker_m34.json`).

- **Hide films:** direct picks verified; a hidden row lingers after a direct pick (not fixed).
- **Recipes:** card-film recipes from the host editor recall completely in the emulator.

## Update 2026-11-19, milestone 35: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m35-prov/fujimod_tracker_m35.json`). Hide films: a hidden film's row leaves as soon as the camera leaves it (shooting-menu picker and Q verified).

## Update 2026-11-19, milestone 36: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m36-prov/fujimod_tracker_m36.json`). Hide films: all four pickers driven; the edited-slot hidden film keeps its row (fixed).

## Update 2026-11-21, milestone 37: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED (`reports/m37-prov/fujimod_tracker_m37.json`). Hide films: custom-slot save, recall and restart verified with hidden built-in and card films; the slot list shows a hidden stored film with the PROVIA icon (not fixed). Recipes and recipe EXIF: regression passes.

## Update 2026-11-21, milestone 38: no status changes

4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED. Hide films (EMULATOR_ONLY): the custom-setting lists now show a hidden stored film's own icon, and no icon for a film with no row. Recipes, card films, JPEG and EXIF regress cleanly on the fixed mod.

## Update 2026-11-22, milestone 39: FujiMod 0.2.0 inventory

The 0.2.0 inventory (`reports/m39-prov/parity/fujimod_020_inventory.generated.json`, 56 features) records separate states. X100T: host implemented 4, emulator implemented 2, both 3, blocked 13, not implemented 34; upstream documented 56; camera-ready 0. The recipe library is now host-implemented (255 recipes, 7 favorites). The M37 tracker (4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED) is unchanged.

## Update 2026-11-28, milestone 40

0.2.0 inventory with M40 changes (`reports/m40-prov/parity/fujimod_020_inventory_m40.generated.json`): host 5 (+ grain), emulator 2, both 3, blocked 13, not implemented 33; camera-ready 0. Upstream's X100T status: see `X100T_M40_UPSTREAM_RECONCILIATION.md`.

## Update 2026-11-28, milestone 41

No feature state changed (inventory as M40). Upstream blockers our facts remove: the 11 film-bracket mods need the per-mode selection plus the compatibility facts; the 10 still-pass mods need the five fields plus library selection. None is built or verified upstream on the X100T yet. Map: `X100T_M41_UPSTREAM_CONTRIBUTION.md` section 5.

## Update 2026-11-28, milestone 42

No feature added or removed. The power-off after a saved change, recall and shot now completes in the emulator (the M38–M40 crash, fixed). Image output, measured from recorded captures:
- added films (ETERNA, CLASSIC Neg., ACROS) change the JPEG's pixels;
- card films render their base, or PROVIA when the card is gone;
- recipe, browser, editor, card exchange and hidden films are settings or listing features;
- host grain changes host copies only.

Blockers: IMAGE SIZE coverage (all captures are L 3:2) and native menu settings for the ARM passes.

## Update 2026-11-28, milestone 43

- **Grain:** emulator-native, from the native GRAIN menu (OFF/WEAK/STRONG, SMALL/LARGE). It changes the camera JPEG, persists over power-off, is recalled with C1–C7, and works at all nine IMAGE SIZEs. Hardware: none.
- **Image sizes:** L, M and S at 3:2, 16:9 and 1:1, all exercised.
- **Stock films:** PROVIA, Velvia and ASTIA measured in a controlled comparison.
- **Host grain:** still host-only.

Blockers: halation and Color Chrome not yet validated per size; no mid-tone test scene.

## Update 2026-11-28, milestone 44

**The authoritative inventory is now `reports/m44-prov/feature_inventory.generated.json`** (65 entries; classes NOT IMPLEMENTED 35, BLOCKED 16, HOST ONLY 4, EMULATOR PARTIAL 7, EMULATOR VERIFIED 3, HARDWARE VERIFIED 0).

- **Grain, Color Chrome / FX Blue, halation:** emulator-native and measured, but EMULATOR PARTIAL until the effect menus meet the stock-interface criteria.
- **Halation ULTRA and SIZE:** BLOCKED; no authorized engine definition.

## Update 2026-11-28, milestone 45

**Authoritative inventory:** `reports/m45-prov/feature_inventory.generated.json`, the same 65 entries and classes as M44.
- **Color Chrome / FX Blue:** held at EMULATOR PARTIAL only by the menu defects (M46).
- **Grain:** missing TEXTURE, plus the menu defects.
- **Halation:** missing ULTRA and SIZE, plus the menu defects.
- **Grain seed:** varies across power-ons.

## Update 2026-11-29, milestone 46

**Authoritative inventory:** `reports/m46-prov/feature_inventory.generated.json`, 65 entries.
- **Color Chrome / FX Blue:** EMULATOR VERIFIED; the menu defects that held it are resolved.
- **Grain:** EMULATOR PARTIAL (TEXTURE).
- **Halation:** EMULATOR PARTIAL (ULTRA, SIZE). COLOR is shown WARM, NEUTRAL, RED.
- **Menu:** SHOOTING MENU 6 > FILM EFFECTS (stock pages).

## Update 2026-11-30, milestone 47

**Authoritative inventory:** `reports/m47-prov/feature_inventory.generated.json`, 65 entries.
- **Halation:** EMULATOR VERIFIED; SIZE and ULTRA are EMULATOR VERIFIED as original extensions.
- **Clarity:** EMULATOR VERIFIED, an original approximation.
- **Grain TEXTURE:** BLOCKED (no documented options).
- **Halation size in recipes and EXIF:** EMULATOR PARTIAL (EXIF outstanding).
- **Grain:** EMULATOR PARTIAL (TEXTURE).

## Update 2026-11-30, milestone 48

**Authoritative inventory:** `reports/m48-prov/feature_inventory.generated.json`, 65 entries:
- 8 EMULATOR VERIFIED;
- 6 EMULATOR PARTIAL;
- 4 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

Changes:
- **Clarity:** EMULATOR VERIFIED, now about half the cost.
- **NOISE REDUCTION modes:** BLOCKED (the emulator models no NR pixels).
- **RECIPE IN EXIF:** HOST ONLY; in-camera blocked.
- **Extended tone:** NOT IMPLEMENTED.
- **FILM EFFECTS RESET:** emulator-verified, as part of the native effects menu.

## Update 2026-11-30, milestone 49

**Authoritative inventory:** `reports/m49-prov/feature_inventory.generated.json`, 65 entries:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

Changes:
- **Recipe browsing:** EMULATOR PARTIAL (a native list by file name; the filters stay host only).
- **Recipe library:** EMULATOR PARTIAL (native browse and apply of 32; editing on the host).
- **RECIPE IN EXIF:** HOST ONLY; in-camera blocked, with the builder's location and layout recorded.

## Update 2026-12-01, milestone 50

**Authoritative inventory:** `reports/m50-prov/feature_inventory.generated.json`, 65 entries, classes unchanged:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

Notes:
- **Recipe library:** native save and favorites added; editing, naming, import and export stay on the host.
- **Card films:** base-only films verified on the scene.
- **RECIPE IN EXIF:** construction order recorded.

## Update 2026-12-01, milestone 51

**Authoritative inventory:** `reports/m51-prov/feature_inventory.generated.json`, 65 entries, classes unchanged:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

**Notes:** halation (the memory layout and headroom) and the recipe library (size-optimized code).

## Update 2026-12-01, milestone 52

**Authoritative inventory:** `reports/m52-prov/feature_inventory.generated.json`, 65 entries, classes unchanged:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

**Notes:** FILM SIMULATION (four films carried relative to PROVIA; still approximations) and card films. Per-film accuracy: `reports/m52-prov/film-inventory.json`.

## Update 2026-12-01, milestone 53

**Authoritative inventory:** `reports/m53-prov/feature_inventory.generated.json`, 65 entries, classes unchanged:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

**Recipe library:** stays EMULATOR PARTIAL; native duplicate and delete added; naming and editing absent.

## Update 2026-12-02, milestone 54

**Authoritative inventory:** `reports/m54-prov/feature_inventory.generated.json`, 65 entries, classes unchanged:
- 8 EMULATOR VERIFIED;
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 32 NOT IMPLEMENTED.

**Notes:** LIGHT LEAKS has its engine but no native control yet; FILM BORDERS and DATE STAMP definitions recorded.

## Update 2026-12-02, milestone 55

**Authoritative inventory:** `reports/m55-prov/feature_inventory.generated.json`, 65 entries:
- 9 EMULATOR VERIFIED (LIGHT LEAKS added);
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 31 NOT IMPLEMENTED.

**LIGHT LEAKS:** an original approximation of FujiMod's behavior; not hardware verified.

## Update 2026-12-02, milestone 56

**Authoritative inventory:** `reports/m56-prov/feature_inventory.generated.json`, 65 entries:
- 10 EMULATOR VERIFIED (FILM BORDERS added);
- 7 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 30 NOT IMPLEMENTED.

**Notes:** FILM BORDERS is an original implementation without NEGATIVE; DATE STAMP is blocked by settings capacity.

## Update 2026-12-23, milestone 86

Emulator results only. No feature has run on a camera.

| Feature | State | Report |
|---|---|---|
| Real crop of the added ratios in live view, BLACK | In the proposed default; LCD and EVF measured, optical viewfinder unknown | X100T_M86_FRAMING.md |
| Film icons in playback | In the proposed default; nine added films and loaded card films | X100T_M86_PLAYBACK_ICONS.md |
| Each bracket photo keeps its own film and effects | In the proposed default (B-27 resolved) | X100T_M86_DEVELOPMENT_IDENTITY.md |
| CUSTOM SETTINGS BKT | Development build only; no DRIVE entry of its own | X100T_M86_CUSTOM_SETTINGS_BKT.md |
| RAW CONVERSION with added films and effects | Works on experimental builds 10 to 12; HALATION, CLARITY and VIGNETTE unavailable there | X100T_M86_RAW_CONVERSION.md |
| Photo transfer to a phone | Stock's own; whole files on build 12. Smaller copies of the added ratios are cropped (B-29) | X100T_M86_WIRELESS_TRANSFER.md |
| PC AUTO SAVE | Stock's own; six files identical on build 12 | X100T_M86_WIRELESS_TRANSFER.md |
| Movie with an added film | Film visible while recording; no file is saved in emulation (B-10) | X100T_M86_MOVIE.md |
| FILM ROLL, names for C1-C7 | Host models only | X100T_M86_FILM_ROLL.md, X100T_M86_RECIPES.md |

## Update 2026-12-24, milestone 87

Emulator results only. No feature has run on a camera.

| Feature | State | Report |
|---|---|---|
| CUSTOM SETTINGS BKT, any three of C1-C7 | In the proposed default, with its own menu page | X100T_M87_CUSTOM_SETTINGS_BKT.md |
| Question before a favorite is replaced | In the proposed default | X100T_M87_FAVORITE_PROTECTION.md |
| Names for C1-C7 | In the proposed default (B-17 resolved) | X100T_M87_CUSTOM_PROFILE_NAMES.md |
| Smaller phone copies keep the added ratios | In the proposed default (B-29 resolved) | X100T_M87_WIRELESS_GEOMETRY.md |
| VIGNETTE in RAW CONVERSION | In the proposed default; CLARITY and HALATION unavailable there | X100T_M87_RAW_CONVERSION.md |
| FILM ROLL with a frame counter | Option, off by default | X100T_M87_FILM_ROLL.md |
| FRAMING STYLE: BLACK, LINE, SEMI-TRANSPARENT, OFF | Option; BLACK is the default without it. LCD and EVF; optical finder unknown (B-30) | X100T_M87_FRAMING.md |
| Movie file | Not available in emulation (B-10, narrowed) | X100T_M87_MOVIE.md |
