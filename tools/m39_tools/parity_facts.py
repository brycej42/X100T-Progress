# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 addendum, Gate A: hand-authored facts for the FujiMod 0.2.0 feature-parity inventory. Read from the official site
(fujimod.com, its manual and releases page) and the public repository (github.com/justjake/fujimod), read only,
2026-11-21. parity_inventory.py renders them; nothing here is generated.

Upstream facts recorded with every row (from the pages):
- 0.2.0 was released 2026-11-20 ("the second version"); 0.0.0 (2026-10-19) and 0.0.1 (2026-10-27) came before.
- The manual pages read tag their features "X-E2 · X-E2S · X70" (film editor "X-E2S · X70"; hide features "X70";
  FORMAT CARD NAME "X-E2S · X70 only"). No page documents a feature for the X100T. The home page lists X100T 1.11 only
  in a development-status table. A feature documented for another camera is NOT X100T support.
- The public repository holds tooling, the emulator and bindings (GPL-2.0; the emulator links Unicorn, GPLv2). Its README
  says the FujiMod firmware modification "is not yet open source". No row may claim public firmware-mod source.
- No page documents an on-card recipe or film file format, folder names for recipes or films, or JSON keys
  (FUJIMOD/HOTPIX.TXT and a BACKUP folder are the only named items). No row may claim FujiMod file-format compatibility.

X100T states (independent flags): host (implemented on the host, outside the camera), emulator (implemented in the X100T
emulator mod), blocked (needs something this project may not do or does not have), not_implemented. upstream_documented
is true for every row. No row is camera-ready."""

M = 'https://fujimod.com/docs/manual/'
TOOLING = 'tooling and emulator public (GPL-2.0); firmware mod not open source'
LICENSE = 'original implementation only; nothing copied from FujiMod (GPL-2.0) or unavailable mod code'
UPSTREAM_SCOPE = 'X-E2 · X-E2S · X70 (page tag)'

# (name, category, url, scope note, current X100T evidence, host flag, emulator flag, blocked flag, host feasibility,
#  emulator feasibility, dependencies, firmware evidence needed, blockers, milestone, tests)
FEATURES = [
    # ---------------- film simulations ----------------
    ('FILM SIMULATION (refined and added films)', 'Film simulations', M + 'film-simulation/', UPSTREAM_SCOPE,
     'EMULATOR: 11 stock films swept and 6 added films render in the X100T emulator mod (X100T_FILM_*; tracker F10)',
     False, True, False, 'preview only (no camera colour pipeline on the host)', 'implemented for added films; refinements unknown',
     'stock film tables, colour pipeline', 'per-film register sets (have: X100T_FILM_REGISTER_COMPARISON)', 'none in emulator; physical blocked', 'done (emulator)', 'existing film sweeps'),
    ('Hide Films', 'Film simulations', M + 'film-simulation/', UPSTREAM_SCOPE,
     'HOST + EMULATOR: SETTINGS.JSN films.hidden; host page hide_films_page.py; mod filters all four pickers (M29-M38)',
     True, True, False, 'done (host page writes the card setting)', 'done',
     'picker rows (film_menu.py)', 'have', 'none in emulator', 'done', 'M33-M38 picker and icon tests'),
    ('FILM SIMULATION BKT', 'Film simulations', M + 'film-simulation/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED: stock bracket exists (X100T_BRACKET_REPORT); three chosen films not wired', False, False, False,
     'none (shooting feature)', 'feasible: stock bracket path traced', 'bracket capture path', 'bracket slot layout (have, M11)', 'none known', 'M42+', 'bracket run with three films'),
    ('FILM ICONS', 'Film simulations', M + 'film-simulation/', 'page notes FRAMES as X70 only',
     'EMULATOR (partial): mod draws tile icons for card films (x100t_fx_tile_icons)', False, True, False,
     'n/a', 'partial', 'icon resources', 'icon tables (have)', 'none', 'later', 'icon render tests'),
    ('COLOR NEGATIVE / NEGATIVE', 'Film simulations', M + 'film-effects/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible: inversion on orange base as a host effect on a copy', 'feasible later in the still pipeline',
     'host image I/O', 'none for host', 'none for host', 'M41 (host effects)', 'deterministic image hashes; original JPEG unchanged'),
    ('Card films (films on SD card)', 'Film simulations', 'https://fujimod.com/ (status table name)', 'status-table name only',
     'EMULATOR: 16 card films 200-215, full lifecycle (tracker F11); HOST: editor writes card films', True, True, False,
     'done (editor)', 'done', 'card parser', 'have', 'none in emulator', 'done', 'M34-M38 card-film tests'),
    # ---------------- film editing ----------------
    ('FILM EDITOR', 'Film editing', M + 'film-editor/', 'X-E2S · X70 (page tag)',
     'HOST: recipe/film editor (recipe_editor.py) writes card films; NOT in-camera', True, False, False,
     'done for card films; custom curves next', 'in-camera editor UI not implemented', 'card film format (ours)', 'menu UI hooks', 'none for host', 'M40 (curves)', 'editor round trips'),
    ('Multipass / separate R/G/B curves', 'Film editing', 'https://fujimod.com/ (status table name)', 'status-table name only',
     'NOT IMPLEMENTED', False, False, False, 'feasible as host curve data and preview', 'needs curve stage evidence (X100T_COLOR_PIPELINE_RECONSTRUCTION)',
     'tone-curve model', 'curve hardware tables', 'evidence incomplete', 'M40', 'curve round trips and preview hashes'),
    # ---------------- JPEG effects ----------------
    ('GRAIN EFFECT', 'JPEG effects', M + 'grain-effect-and-clarity/', UPSTREAM_SCOPE,
     'EMULATOR ENGINE (research): grain runs as emulated ARM equal to the oracle (X100T_GRAIN_ARM.md); not a user menu feature (tracker F14 NOT_IMPLEMENTED)',
     False, False, False, 'feasible: original host grain on a copy', 'engine exists; menu and recipe wiring missing', 'still pipeline hook', 'have (still hook)', 'none for host', 'M41 (host), later (emulator)', 'seeded deterministic output; original unchanged'),
    ('CLARITY', 'JPEG effects', M + 'grain-effect-and-clarity/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible: original local-contrast filter on a copy', 'unknown cost on the still path', 'host image I/O', 'none for host', 'none for host', 'M41', 'midtone-only change test; highlight/shadow protection'),
    ('COLOR CHROME / FX BLUE', 'JPEG effects', M + 'color/', UPSTREAM_SCOPE,
     'EMULATOR ENGINE (research): emulated ARM equal to the reference (tracker F15 note); not a user feature', False, False, False,
     'feasible as an original saturation-depth adjustment (not equivalent)', 'engine exists; wiring missing', 'still pipeline', 'have', 'none for host', 'M41', 'chroma-depth tests'),
    ('MONOCHROMATIC COLOR (WARM-COOL, MAGENTA-GREEN -9..+9)', 'JPEG effects', M + 'color/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED (stock X100T has no such row)', False, False, False, 'feasible as host toning of monochrome output', 'needs monochrome toning stage evidence',
     'host image I/O', 'mono matrix', 'none for host', 'M41', 'toning direction tests'),
    ('HALATION (STRENGTH, COLOR)', 'JPEG effects', M + 'film-effects/', UPSTREAM_SCOPE,
     'EMULATOR ENGINE (research): halation incl. RED equal to the oracle (X100T_RED_HALATION.md; tracker F16 note); not a user feature', False, False, False,
     'feasible: original host halation on a copy', 'engine exists; wiring missing', 'highlight mask', 'have', 'none for host', 'M41', 'highlight-only glow tests'),
    ('LIGHT LEAKS (incl. EXPIRED)', 'JPEG effects', M + 'film-effects/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible with a recorded seed', 'not planned', 'seeded RNG', 'none for host', 'randomness must be recorded', 'M41+', 'seeded reproducibility'),
    ('FILM BORDERS', 'JPEG effects', M + 'film-effects/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible: original border art composited on a copy', 'not planned', 'border assets (original)', 'none for host', 'no FujiMod artwork may be copied', 'M41', 'border geometry tests'),
    ('DATE STAMP', 'JPEG effects', M + 'film-effects/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible from EXIF DateTimeOriginal', 'not planned', 'EXIF reader (have)', 'none for host', 'emulated clock is fixed (2000-01-01)', 'M41', 'formats and corners'),
    # ---------------- image quality ----------------
    ('TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2)', 'Image quality', M + 'tone/', UPSTREAM_SCOPE,
     'EMULATOR (stock range): stock highlight/shadow tone recalled by recipes; extended half-steps NOT IMPLEMENTED (tracker F20, F21)', False, False, False,
     'host preview only', 'half-steps need tone-table evidence', 'tone tables', 'tone register mapping', 'evidence incomplete', 'M40', 'tone round trips'),
    ('Extended tone and color steps (half-steps; COLOR beyond ±2)', 'Image quality', M + 'tone/', UPSTREAM_SCOPE + '; COLOR scale unclear on the page',
     'NOT IMPLEMENTED', False, False, False, 'recipe fields only', 'needs table evidence', 'tone/colour tables', 'yes', 'evidence incomplete', 'M40', 'validation of ranges'),
    ('D RANGE PRIORITY', 'Image quality', M + 'tone/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED (combination of stock DR and tone rows; tracker F22)', False, False, False, 'recipe preset only', 'feasible from stock rows', 'DR/tone settings', 'have', 'none', 'M40', 'preset expansion tests'),
    ('NOISE REDUCTION modes', 'Image quality', 'https://fujimod.com/docs/manual/noise-reduction/', 'not read; homepage summary',
     'NOT IMPLEMENTED (stock NR only)', False, False, False, 'n/a', 'needs NR stage evidence', 'NR registers', 'yes', 'evidence missing', 'later', '-'),
    ('ULTRAFINE+RAW / JPEG quality', 'Image quality', 'https://fujimod.com/docs/manual/image-size-and-image-quality/', 'not read; homepage summary',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'needs encoder evidence', 'JPEG encoder', 'yes', 'evidence missing', 'later', '-'),
    ('PIXEL MAPPING (FUJIMOD/HOTPIX.TXT)', 'Image quality', 'https://fujimod.com/docs/manual/pixel-mapping/', 'not read; homepage text',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'needs sensor defect path', 'sensor pipeline', 'yes', 'BLOCKED: real sensor data only', 'blocked', '-'),
    ('RAW CONVERSION additions', 'Image quality', 'https://fujimod.com/docs/manual/raw-conversion/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'unknown', 'raw path', 'yes', 'evidence missing', 'later', '-'),
    # ---------------- recipes and custom settings ----------------
    ('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7', 'Recipes and custom settings', M + 'edit-save-custom-setting/', UPSTREAM_SCOPE,
     'EMULATOR: C1-C7 recipes from card files recalled (tracker F34); HOST: recipe editor, exchange card; M39: host library (this milestone)',
     True, True, False, 'M39: host library with 255 names, 7 favorites, browse/filter, export/import', 'C1-C7 done; on-camera library UI not implemented',
     'recipe model (recipe_editor.py), x100t-card-exchange-1', 'have for C1-C7', 'on-camera browsing needs new menu UI', 'M39 (host)', 'library tests (test_m39_recipe_library.py)'),
    ('Recipe browsing: BY NAME, BY FILM SIMULATION, BY AUTHOR, ANY COLOR, ANY MONOCHROME, USES CUSTOM FILM, HIDDEN', 'Recipes and custom settings', M + 'edit-save-custom-setting/', UPSTREAM_SCOPE,
     'HOST (M39): browse and filter in the host library', True, False, False, 'M39', 'not implemented', 'recipe model', 'n/a', 'none for host', 'M39 (host)', 'filter tests'),
    ('Recipe author NAME and URL', 'Recipes and custom settings', M + 'edit-save-custom-setting/', UPSTREAM_SCOPE,
     'HOST (M39): optional author metadata', True, False, False, 'M39', 'n/a', 'library format', 'n/a', 'none', 'M39 (host)', 'round trips'),
    ('AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW', 'Recipes and custom settings', M + 'edit-save-custom-setting/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED (stock EDIT/SAVE only)', False, False, False, 'n/a', 'needs custom-setting UI work', 'profile storage (M37 map)', 'have', 'design work', 'later', '-'),
    ('Q menu recipe switching / command dial from BASE', 'Recipes and custom settings', M + 'edit-save-custom-setting/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'dial modeled with known two-step issue', 'dial input', 'dial evidence', 'dial calibration OFFLINE-REQUIRED', 'later', '-'),
    ('RECIPE IN EXIF', 'Recipes and custom settings', M + 'recipe-in-exif/', UPSTREAM_SCOPE,
     'HOST: recipe_exif.py writes ImageDescription on a copy, metadata-only, idempotent (M32-M38); in-camera NOT IMPLEMENTED (tracker F36)', True, False, False,
     'done', 'needs stock EXIF writer hook', 'EXIF writer', 'stock EXIF writer site', 'none for host', 'done (host)', 'EXIF tests'),
    ('CUSTOM SETTINGS BKT', 'Recipes and custom settings', 'https://fujimod.com/docs/manual/custom-settings-bkt/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'feasible after recipes and bracket', 'bracket path', 'have', 'none', 'later', '-'),
    ('DISPOSABLE (rolls of 24/27/36)', 'Recipes and custom settings', 'https://fujimod.com/docs/manual/disposable/', 'not read; homepage',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'needs shot counter UI', 'counter', 'n/a', 'none', 'later', '-'),
    # ---------------- framing and aspect ratios ----------------
    ('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)', 'Framing and aspect ratios', M + 'shape-aspect/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible: preview crops and crop metadata on a copy', 'live-view mask needs OSD work', 'host image I/O', 'none for host', 'none for host', 'M41', 'crop geometry and metadata tests'),
    ('SURROUND VIEW / DESQUEEZE / DESQUEEZE JPEG', 'Framing and aspect ratios', M + 'shape-aspect/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible: desqueeze copy', 'not planned', 'resampling', 'none for host', 'none', 'M41+', 'width scaling tests'),
    ('FRAMING GUIDELINE (grids, golden ratio/spiral, dynamic symmetry)', 'Framing and aspect ratios', M + 'shape-aspect/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'feasible as preview overlays', 'needs OSD drawing', 'overlay drawing', 'OSD', 'none for host', 'M41+', 'overlay geometry'),
    ('DIGITAL FOCAL LENGTH / RAW TELECONVERTER', 'Framing and aspect ratios', 'https://fujimod.com/docs/manual/the-digital-teleconverter/', 'not read',
     'NOT IMPLEMENTED (X100T has a stock digital teleconverter; FujiMod additions not traced)', False, False, False, 'crop preview only', 'unknown', 'raw/crop path', 'yes', 'evidence missing', 'later', '-'),
    # ---------------- focus and exposure ----------------
    ('HIGHLIGHT metering / RAW HIGHLIGHT', 'Focus and exposure', 'https://fujimod.com/docs/manual/metering/', 'not read; releases page',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'needs real sensor statistics', 'AE', 'yes', 'BLOCKED: exposure needs physical sensor evidence', 'blocked', '-'),
    ('MF SNAP FOCUS / ZONE FOCUS', 'Focus and exposure', 'https://fujimod.com/docs/manual/focus/', 'not read; releases page',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'lens model only', 'lens control', 'yes', 'BLOCKED: lens behavior needs the camera', 'blocked', '-'),
    ('Focus/Exposure Lock changes', 'Focus and exposure', 'https://fujimod.com/docs/manual/focus-exposure-lock/', 'not read',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'unknown', 'AE/AF', 'yes', 'BLOCKED: physical', 'blocked', '-'),
    # ---------------- shooting controls ----------------
    ('SOFTWARE ND', 'Shooting controls', 'https://fujimod.com/docs/manual/software-nd/', 'not read; experimental upstream',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'multi-frame capture', 'capture path', 'yes', 'BLOCKED: real exposure', 'blocked', '-'),
    ('INTERVAL TIMER (∞)', 'Shooting controls', 'https://fujimod.com/docs/manual/interval-timer-shooting/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'feasible later', 'timer', 'yes', 'none known', 'later', '-'),
    ('Unlocked controls / BUTTON-DIAL SETTING', 'Shooting controls', 'https://fujimod.com/docs/manual/button-dial-setting/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'Fn assignment routes known (M36)', 'input mapping', 'yes', 'dial calibration', 'later', '-'),
    ('TOUCH SCREEN SETTING', 'Shooting controls', 'https://fujimod.com/docs/manual/touch-screen-setting/', 'not read',
     'NOT APPLICABLE / BLOCKED: the X100T has no touch screen', False, False, True, 'n/a', 'n/a', '-', '-', 'BLOCKED: hardware absent', 'n/a', '-'),
    ('QUICK START / power management', 'Shooting controls', 'https://fujimod.com/docs/manual/power-management/', 'not read',
     'NOT IMPLEMENTED', False, False, True, 'n/a', 'power-off path now characterized (M39)', 'power controller', 'yes', 'BLOCKED: physical power behavior', 'blocked', '-'),
    # ---------------- menus and interface ----------------
    ('MENU STYLE / MENU ORDER / MENU ANIMATIONS', 'Menus and interface', 'https://fujimod.com/docs/manual/menu-style/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'menu hooks exist (fx_menu.py)', 'menu renderer', 'yes', 'large UI work', 'later', '-'),
    ('HUD LAYOUT / OVERLAY OPACITY', 'Menus and interface', 'https://fujimod.com/docs/manual/hud-layout/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'OSD work', 'OSD', 'yes', 'none known', 'later', '-'),
    ('HIDE FEATURES', 'Menus and interface', M + 'hide-features/', 'X70 (page tag)',
     'NOT IMPLEMENTED (Hide Films only)', False, False, False, 'n/a', 'generalizes hide films', 'menu rows', 'have', 'none', 'later', '-'),
    ('Build overlay / welcome message', 'Menus and interface', 'https://fujimod.com/docs/manual/devtools-bug-reports/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'OSD text', 'OSD', 'n/a', 'none', 'later', '-'),
    # ---------------- movie recording ----------------
    ('F-LOG RECORDING / movie film simulation', 'Movie recording', 'https://fujimod.com/docs/manual/movie-recording/', 'not read',
     'BLOCKED: movie NOT-EXERCISED (two model refusals, M34-M38)', False, False, True, 'n/a', 'blocked by warp and scaler refusals', 'movie path', 'yes', 'BLOCKED: emulator model refusals', 'blocked', '-'),
    ('HDMI OUTPUT', 'Movie recording', 'https://fujimod.com/docs/manual/hdmi-output/', 'not read',
     'BLOCKED', False, False, True, 'n/a', 'n/a', 'HDMI', 'yes', 'BLOCKED: physical', 'blocked', '-'),
    # ---------------- system, storage and diagnostics ----------------
    ('CHECK FOR UPDATES (Wi-Fi)', 'System, storage and diagnostics', 'https://fujimod.com/docs/manual/check-for-updates/', 'not read',
     'BLOCKED: Wi-Fi NOT-EXERCISED; no network or updater work allowed', False, False, True, 'n/a', 'blocked', 'Wi-Fi model', 'yes', 'BLOCKED: authorization and updater prohibition', 'blocked', '-'),
    ('BACK UP INTERNAL DATA (BACKUP folder)', 'System, storage and diagnostics', M + 'about-this-version/', UPSTREAM_SCOPE,
     'BLOCKED: camera data access', False, False, True, 'n/a', 'n/a', 'storage', 'yes', 'BLOCKED: physical camera', 'blocked', '-'),
    ('BOOT SETUP / boot resilience (SD dual boot)', 'System, storage and diagnostics', 'https://fujimod.com/docs/manual/boot-setup/', 'not read',
     'BLOCKED: no boot media or physical firmware output allowed', False, False, True, 'n/a', 'n/a', 'boot chain', 'yes', 'BLOCKED: safety restrictions', 'blocked', '-'),
    ('Hardware divide / live view optimization', 'System, storage and diagnostics', 'https://fujimod.com/docs/manual/performance/', 'not read',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'unknown', 'CPU', 'yes', 'none known', 'later', '-'),
    ('USB DEBUGGING / BUG REPORTS', 'System, storage and diagnostics', 'https://fujimod.com/docs/manual/devtools-bug-reports/', 'not read',
     'BLOCKED: no USB operations allowed', False, False, True, 'n/a', 'n/a', 'USB', 'yes', 'BLOCKED: safety restrictions', 'blocked', '-'),
    ('DATE FOLDERS / FORMAT CARD NAME', 'System, storage and diagnostics', M + 'sd-card-folders-and-names/', 'X-E2 · X-E2S · X70; card name X-E2S · X70 only',
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'storage naming hooks feasible', 'storage', 'yes', 'none known', 'later', '-'),
    ('FUJIMOD SET-UP info (FIRMWARE, MODS, BUILT, COMMIT)', 'System, storage and diagnostics', M + 'about-this-version/', UPSTREAM_SCOPE,
     'NOT IMPLEMENTED', False, False, False, 'n/a', 'menu text', 'menu', 'n/a', 'none', 'later', '-'),
]
