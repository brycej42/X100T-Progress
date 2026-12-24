# Next milestones

**Next milestone (88), ranked from M87 evidence (see `X100T_M87_HANDOFF.md`). M87 does not begin it.**

1. **FILM ROLL and FRAMING STYLE in the default image,** after more trials with interrupted rolls and stock's other overlays.
2. **Movie file (B-10):** why one frame in four reaches the encoder (`X100T_M87_MOVIE.md`).
3. **Approved emulator:** qualify the RAF preview correction there, so conversion and stacks use one emulator (`X100T_M87_RAF_PREVIEW.md`).
4. **HALATION and CLARITY in RAW CONVERSION:** find a verified working buffer (`X100T_M87_RAW_CONVERSION.md`).
5. **Framing guides,** on the drawing route LINE uses (`X100T_M87_FRAMING.md`).
6. **Grain:** a coarser LARGE grain for the engine's author to judge (`X100T_M87_GRAIN.md`).
7. **Remaining-photos count for added sizes** (B-16).
8. **Carried:** licensed portraits for SMOOTH SKIN; sensor noise (B-02); the optical finder (B-30).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (87): ranked from M86 evidence (see `X100T_M86_HANDOFF.md`):

1. **Phone copies of the added ratios (B-29):** give them their own copy size where stock reads its table (0x1d315ac, 0x1d32280, 0x1d33250),
   and prove the encoder accepts it (`X100T_M86_WIRELESS_TRANSFER.md`).
2. **CUSTOM SETTINGS BKT as a real feature:** its own DRIVE row, a slot picker, RAW+JPEG, card films, and an interrupted press
   (`X100T_M86_CUSTOM_SETTINGS_BKT.md`).
3. **A note when saving over a favorite:** EDIT/SAVE keeps the linked recipe in charge and says nothing (`X100T_M86_RECIPES.md`).
4. **Framing:** LINE and SEMI-TRANSPARENT; the remaining-photos count for added ratios (B-16) (`X100T_M86_FRAMING.md`).
5. **Movie file (B-10):** find why the emulated card refuses the stream. Only then can films in movies be judged (`X100T_M86_MOVIE.md`).
6. **Approved emulator:** take the RAF preview fix (a private upstream change) and qualify it, so conversion and stacks use one emulator.
7. **FILM ROLL natively,** from the host model and the menu proposal (`X100T_M86_FILM_ROLL.md`).
8. **Names for C1-C7 and RENAME RECIPE** (B-04, B-17).
9. **Carried:** licensed portraits for SMOOTH SKIN; -Oz if space runs short; B-02.

Superseded note (86): ranked from M85 evidence (see `X100T_M85_HANDOFF.md`):

1. **RAW CONVERSION with effects (B-28):** measure task 29 (and task 27) during a conversion with every effect on
   the experimental runner (M81 timing). Or repair the approved runner's playback decode ("JPEG marker prefix is
   invalid"). Then state the margin (`X100T_M85_TASK_STACK.md`).
2. **B-27:** locate stock's per-development film copy, or a one-per-development lifecycle event with its series reset.
   Prove it on distinct, identical, repeated, continuous and aborted brackets. Only then CUSTOM SETTINGS BKT
   (`X100T_M85_CUSTOM_SETTINGS_BKT.md`).
3. **Framing default decision:** a full regression on the framing image; JPEG-to-field alignment on the EVF; the LINE
   and SEMI-TRANSPARENT modes; the stock guides (`X100T_M85_FRAMING.md`).
4. **-Oz adoption:** a full regression on the 303,704 B candidate (`X100T_M85_MEMORY.md`).
5. **Build 11 as reference:** the remaining matrix (recipes, the 18 CROP sizes, playback of added sizes) against build
   10. The movie gap at PC 0x939e50 / 0xfff6f000 (B-10) (`X100T_M85_BUILD11.md`).
6. **Scheduling:** main_ui ready-wait and the IRQ-mode stack, passively (`X100T_M85_TASK_STACK.md`).
7. **Carried:**
   * C4–C6 and EDIT/SAVE CUSTOM SETTING with a partial favorite;
   * licensed portraits for SMOOTH SKIN;
   * FILM ROLL natively (host model only);
   * B-02, B-16, B-17, B-24.

Superseded note (85): ranked from M84 evidence (see `X100T_M84_HANDOFF.md`):

1. **Native framing (B-15):** re-site the framing hook to the composer FUN_013113b0's BL at 0x13117a0 (or the aspect
   index FUN_013110d8). Then qualify:
   * the scanout clip equals the M84 windows on LCD and EVF;
   * the saved JPEG equals the region shown.

   OVF stays unclaimed (`X100T_M84_FRAMING.md`).
2. **Experimental build 11:** openfugaku-tools main pinned with a private upstream change (together with 59734163b), a private upstream change and a private upstream change, plus
   the B-22 patch. Qualify it against builds 4/10 on the still matrix. Builds 4–10 stay unchanged
   (`X100T_M84_UPSTREAM_REVIEW.md`).
3. **Blocker register:** regenerate it with B-15 (narrowed), B-27 and B-28 (`X100T_M84_BLOCKERS.md`).
4. **B-27, then CUSTOM SETTINGS BKT:** the per-development index of a FILM SIMULATION BKT press, read only
   (`X100T_M84_CUSTOM_SETTINGS_BKT.md`).
5. **Stack:** the margin for FILM SIM BKT and RAW CONVERSION (B-28), and the IRQ-mode stack bounds
   (`X100T_M84_TASK_STACK.md`).
6. **Scheduling:** identify the X100T record dispatcher and measure its ready wait passively
   (`X100T_M84_TASK_SCHEDULING.md`).
7. **-Oz** on the cold files, with its own regression (`X100T_M84_MEMORY.md`).
8. **Carried:**
   * cold boot with a partial favorite;
   * C1 and C3–C7 partials;
   * licensed portraits for SMOOTH SKIN;
   * B-02, B-16, B-17, B-24;
   * FILM ROLL host tests.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (84): ranked from M83 evidence (see `X100T_M83_HANDOFF.md`):

1. **Playback default activation:** requalify the default configuration with `X100T_PLAYBACK=1` (the full regression, a pair replay with hooks off against hooks on, and M82's 18 CROP sizes on that image), then decide whether the seven stock hook sites become default (`X100T_M83_NATIVE_PLAYBACK.md`, `X100T_M83_DEFAULT_CONFIGURATION.md`).
2. **Native framing (B-15):** find why the stock grid bodies (0x1aa4f78, 0x1aa6d94, 0x1aa8bb0) draw nothing on the X100T live view (plane, layer or enable word), then draw added-ratio boundaries on the LCD and EVF without a full-resolution buffer; the OVF only if exercised (`X100T_M83_NATIVE_FRAMING.md`).
3. **Thumb-2 default decision:** whether the four EXR II kernel-word writes (a private upstream change) are acceptable in a default install; otherwise keep the qualified Thumb build opt-in. Optionally qualify the -Oz Thumb candidate (`X100T_M83_THUMB2_QUALIFICATION.md`, `X100T_M83_COMPILER_OPTIMIZATION.md`).
4. **CUSTOM SETTINGS BKT:** a minimal design on the verified drive root 0xa9f944 and capture counter +0x16BC, with each frame's complete profile (`X100T_M83_CUSTOM_SETTINGS_BKT.md`).
5. **Stack limit:** identify, read only, the stack allocation of the task that runs the still pass, so the measured bound becomes a margin (`X100T_M83_STACK_MARGIN.md`).
6. **B-02:** a stock source for NR coefficients beyond ±2 before any extension (`X100T_M83_NOISE_REDUCTION.md`).
7. **Film calibration:** per-stage X100T measurements before any X-E2S-derived Cr/Cb change (a private upstream change) (`X100T_M83_FILM_CALIBRATION.md`).
8. **Carried:** RENAME with a partial recipe natively, and a cold boot with a partial favorite assigned; licensed portrait photographs for SMOOTH SKIN; B-17 (C1-C7 names); B-24 (P2P device mode); B-16; native storage (a private upstream change); film roll mode (a plan only); the HALATION fallback in BKT; −47/−48/−49 with card faults; card films in BKT; the 18 s AUTO POWER OFF offset; the timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (83): ranked from M82 evidence (see `X100T_M82_HANDOFF.md`):

1. **Playback default activation:** cold boot and PROTECT with the hooks, and a malformed-file set (truncated EXIF, unknown size codes) through native playback. Then decide whether recognition, RESIZE and CROP turn on by default (`X100T_M82_PLAYBACK_ACTIVATION.md`).
2. **Thumb-2 adoption:** rebuild the failing historical replays (m57-u-page, m64-u-back) from current rows, then rerun the 21-job equivalence set. If it holds, decide whether the four-file Thumb build becomes the default, recovering 14,144 B (`X100T_M82_THUMB2_OPTIMIZATION.md`).
3. **SMOOTH SKIN photographic validation:** natural portraits (skin, hair, eyes, fabric) at WEAK and STRONG, with the face detector's regions. Optionally the two-core variant (25beeb75) (`X100T_M82_SMOOTH_SKIN.md`).
4. **B-26:** trace the native card scan for a recipe whose `tone_effects` names an unappliable tone (`X100T_M82_VIGNETTE_RECIPES.md`).
5. **Stack margin:** measure the stock task stack that runs the still pass, and paint it to get a dynamic high-water mark (`X100T_M82_STACK_MEASUREMENTS.md`).
6. **Smartphone (B-24):** MT5931 P2P device mode (`X100T_M82_SMARTPHONE.md`).
7. **Native framing (a private upstream change, B-15)** and crop-preserving RAW CONVERSION (optional enhancement) (`X100T_M82_NATIVE_FRAMING.md`).
8. **Carried:** native storage (a private upstream change); the HALATION fallback in BKT; −47/−48/−49 with card faults; B-16, B-17; card films in BKT; the 18 s AUTO POWER OFF offset; the timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (82): ranked from M81 evidence (see `X100T_M81_HANDOFF.md`):

1. **RAW CONVERSION of added sizes (B-25):** trace which RAFData words stock conversion reads (or confirm it ignores the crop), on the emulator and on a desktop reader without claiming Lightroom. Then decide: retain the crop, or grey RAW CONVERSION for added sizes. Only then re-decide default activation of the playback hooks (`X100T_M81_PLAYBACK_ACTIVATION.md`).
2. **Thumb-2 for the four -Oz files (14,978 B):** `BLX` at hook sites, bit 0 on pointers given to stock, then native walkthroughs of menus, storage and recipes (`X100T_M81_CHROME_TABLE_OPTIMIZATION.md`).
3. **SMOOTH SKIN product:** a menu row, a stored setting (settings format change), recipe key, walkthrough and natural-portrait validation (`X100T_M81_SMOOTH_SKIN.md`).
4. **Smartphone (B-24):** model MT5931 P2P device mode from the stock command sequence; then the smartphone flow on isolated loopback (`X100T_M81_SMARTPHONE.md`).
5. **CROP coverage:** zoom levels, box positions, M and S sources, and the other four added ratios (`X100T_M81_NATIVE_CROP.md`).
6. **Engine stack depth:** `-fstack-usage` or stack painting inside the pass (`X100T_M81_PIPELINE_MEMORY.md`).
7. **VIGNETTE remainder:** recipe duplicate, update, rename and compare; a natural-scene set (`X100T_M81_VIGNETTE.md`).
8. **Carried:**
   * fractional RAW CONVERSION;
   * native framing (a private upstream change) and storage (a private upstream change);
   * the HALATION fallback in BKT;
   * −47/−48/−49 with card faults;
   * B-15, B-16, B-17;
   * card films in BKT;
   * the 18 s AUTO POWER OFF offset;
   * the timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (81): ranked from M80 evidence (see `X100T_M80_HANDOFF.md`):

1. **Crop RESIZE (B-21):** find the engine-job check (from `0x1d25698`) that rejects a crop-shaped output size at source +0x1d8, then:
   * give RESIZE a valid shaped size, or refuse it natively for added sizes;
   * then turn the playback hooks on by default (`X100T_M80_NATIVE_PLAYBACK.md`), with a native walkthrough of RESIZE and CROP for all 18 added sizes.
2. **Build 9 runner (B-22):** before each TRACE sample, record `power_supply()` and the scanout state, and sample a frame only while a scanout output is presented. Then rerun the seven shutdown cases (`X100T_M80_BUILD9_RUNNER.md`).
3. **PC AUTO SAVE in our runner (B-23):** an opt-in build that exposes upstream's virtual PC through the Python `Board`. Then the 13 stages, with a byte comparison of stock and mod outputs.
4. **SMOOTH SKIN:**
   * measure the lease during the pass with every effect on;
   * integrate SMOOTH SKIN (code about 4,700 B, scratch 95,240 B from the 2,466,592 B shot lease);
   * menu row, walkthrough, recipes and skin-tone validation (`X100T_M80_SMOOTH_SKIN.md`).
5. **VIGNETTE remainder:**
   * RAW CONVERSION and FILM SIMULATION BKT with VIGNETTE on the experimental runner;
   * recipe duplicate, update, rename and compare;
   * a natural-scene set (`X100T_M80_VIGNETTE.md`).
6. **Footprint:** Chrome tables into the shot lease (option C), with bit-exact output against today's, its time cost, and a RAW CONVERSION fallback (`X100T_M80_FOOTPRINT.md`).
7. **RAF aspect:** evaluate a private upstream change's V1 crop serializer against the 10-record requirement and a desktop reader, without claiming Lightroom compatibility (`X100T_M80_RAF_COMPATIBILITY.md`).
8. **Memory map completion:** sample the heap and lease inside the shot pipeline (half-press to file write), and during continuous capture, FILM SIMULATION BKT and shutdown (`X100T_M80_RUNTIME_MEMORY.md`).
9. **Carried:**
   * the smartphone workflow (stock access point);
   * fractional RAW CONVERSION;
   * native framing (a private upstream change) and storage (a private upstream change);
   * the HALATION fallback in BKT;
   * −47/−48/−49 with card faults;
   * B-15, B-16, B-17;
   * card films in BKT;
   * the 18 s AUTO POWER OFF offset;
   * the timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (80): ranked from M79 evidence (see `X100T_M79_HANDOFF.md`):

1. **Playback of added sizes (a private upstream change):**
   * extend stock's playback size table (`0x1390bc0`, search at `0x1061868`) with every added size and its true class, through a mod hook, without spoofing 3:2;
   * check that RAW CONVERSION, RESIZE and CROP accept the new classes, with a native walkthrough of each;
   * measure the info display for every added size (`X100T_M79_PLAYBACK_GEOMETRY.md`).
2. **PC AUTO SAVE in our runner:**
   * on candidate build 9 with AUTO POWER OFF set to OFF through native keys first;
   * then with mod outputs (largest 10.8 MB) and a hashed transfer;
   * bound the runner's `WAITW`, `UNTILJPG` and `R:` loops in virtual time for build 9 (`X100T_M79_WIRELESS.md`, `X100T_M79_EMULATOR_CANDIDATE.md`).
3. **Smartphone workflow on build 9:** find what makes stock host its access point, then association, DHCP, ARP, TCP and a hashed transfer.
4. **Build 9 qualification:** mod install (stage G) and replay of the M79 plan on build 9, then decide whether it replaces build 4 as the experimental default.
5. **VIGNETTE completion:**
   * ULTRAFINE;
   * RAW CONVERSION and FILM SIMULATION BKT with VIGNETTE;
   * a natural-scene photographic set;
   * the JPEG-size check against a private upstream change's 12.29 MB.
6. **Memory:** qualify moving the Chrome tables (50,372 B) into the record-object lease. Measure the lease's free size with every effect on, as SMOOTH SKIN's prerequisite (`X100T_M79_MEMORY_OPTIMIZATION.md`).
7. **SMOOTH SKIN** once item 6 shows room for 95,240 B of scratch (`X100T_M79_SMOOTH_SKIN.md`).
8. **Carried:**
   * HALATION fallback in FILM SIMULATION BKT;
   * −47/−48/−49 with injected card faults;
   * C1-C7 names (B-17);
   * B-15, B-16;
   * card films in FILM SIMULATION BKT;
   * fractional RAW CONVERSION;
   * the 18 s AUTO POWER OFF offset (`X100T_M79_B20_POWER_STATE.md` §5);
   * a private upstream change item 1 (film-simulation icons of added films in playback);
   * timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (79): ranked from M78 evidence (see `X100T_M78_HANDOFF.md`):
1. **Make stock host its access point:**
   * find which stored setting or profile makes stock send SET_BSS_INFO mode 2 and a beacon;
   * or repair the browser-camera overlay for the X100T (audio node, P13; a power-on settings record for camera settings);
   * then association, DHCP, ARP, TCP and a hashed transfer on candidate build 7 or 8 (`X100T_M78_VIRTUAL_PHONE.md`).
2. **Supply-off (B-20):** evaluate fujimod `96bad6ecc` and a private upstream change as a new candidate build, then repeat PC AUTO SAVE and the playback refusal runs. Only after that, a private upstream change client (`X100T_M78_PC_AUTO_SAVE.md`).
3. **Non-3:2 playback:** locate where stock playback classifies the JPEG size, and convert a RAW-only 65:24 RAF (`X100T_M78_PLAYBACK_GEOMETRY.md`).
4. **VIGNETTE exposure:** a SHOOTING MENU row with a native walkthrough of all four options; RAW CONVERSION and FILM SIMULATION BKT with VIGNETTE; a JPEG-size check against a private upstream change's 12.29 MB.
5. **SMOOTH SKIN:** a band driver with the ±19-row context, a global setting, and qualification (4,748 B code, 95,240 B lease; `X100T_M78_SMOOTH_SKIN.md`).
6. **HALATION fallback in FILM SIMULATION BKT** with mixed color and monochrome films (`X100T_M78_GRAIN_BRACKETING.md`).
7. **Carried:**
   * −47/−48/−49 with injected card faults;
   * C1-C7 names (B-17);
   * B-15, B-16;
   * card films in FILM SIMULATION BKT;
   * fractional RAW CONVERSION;
   * timer-task stack watermark (a private upstream change).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (78): ranked from M77 evidence (see `X100T_M77_HANDOFF.md`):

1. **Smartphone on the X100T path:** run build 5 through `Board.from_inputs` with the `x100t-111-browser-camera` overlay, the synthetic access point and the virtual phone. Then establish DHCP, ARP, TCP and a byte-for-byte transfer (`X100T_M77_SMARTPHONE_COMMUNICATION.md`).
2. **PC AUTO SAVE:**
   * repeat MANUAL SETUP with the overlay's capability reply and find why the supply turned off;
   * then the network list, the synthetic passphrase and registration;
   * import needs fujimod a private upstream change (`X100T_M77_PC_AUTO_SAVE.md`).
3. **Playback after non-3:2 FINE+RAW (§24):** RAW CONVERSION, CROP and RESIZE after a 16:9 FINE+RAW shot (`X100T_M77_ASPECT_COMPATIBILITY.md`).
4. **UPDATE / RENAME / NAME recovery statuses −47, −48, −49** with injected card faults; **C1–C7 names (B-17)**.
5. **Upstream follow-ups:**
   * VIGNETTE implemented independently (a private upstream change);
   * film rows compared with a private upstream change;
   * timer-task stack watermark (a private upstream change);
   * an unreadable hidden list (a private upstream change).
6. **Carried:** B-15, B-16, card-film bracketing and fractional RAW CONVERSION (B-12).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (77): ranked from M76 evidence (see `X100T_M76_HANDOFF.md`):

1. **Naming at SAVE CURRENT SETTINGS:** route SAVE through the text-entry page before the file is written, reusing `mod/x100t_text_entry.c` (`X100T_M76_RECIPE_NAMING.md`).
2. **UPDATE / RENAME recovery statuses −47, −48, −49:** exercise the restore paths with injected card faults in the emulator before anything else depends on them.
3. **C1–C7 custom setting names (B-17):** design settings format 4 with a migrated name table (`X100T_M76_CUSTOM_SETTING_NAMES.md`).
4. **Live-view boundary (B-15)** and **native remaining-frames figure (B-16)** for the six added ratios: carried.
5. **Card-film bracketing / RAW CONVERSION fractional selection** (B-12): carried, not begun in M76 (`X100T_M76_CARD_FILM_BRACKETING.md`).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (76): ranked from M75 evidence (see `X100T_M75_HANDOFF.md`):

1. **Live-view boundary for the added aspects (B-15):** locate the X100T's overlay canvas-packet routine by its data references (the 92-byte packet, resource ids) and the per-frame overlay build, then draw the 65:24 / 4:3 / 5:4 frame natively (`X100T_M75_FRAMING_GUIDELINES.md`). This also opens SURROUND VIEW.
2. **Native remaining-frames figure for added formats (B-16):** trace how stock fills the count array at `*(0xc5de98)` from free space and per-format sizes; extend it only with stock's own method (`X100T_M75_ASPECT_RATIOS.md`).
3. **Q display of an added ratio:** Q shows `L 3:2` while 65:24 is active; find Q's icon source for IMAGE SIZE. (Done in M76: `X100T_M76_Q_ASPECT.md`.)
4. **RAW CONVERSION fractional selection** (carried from M75's list; optional there, not begun): trace RAW CONVERSION's HIGHLIGHT / SHADOW TONE commit in 0xcbf34c, then prototype a conversion-only half value (B-12).
5. **Effects in CONTINUOUS frames** (B-14), **card films in FILM SIMULATION BKT**, **grain bracketing semantics**, **CONTINUOUS HIGH rate**, **persistence breadth**: carried from M74's list unchanged.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (75): ranked from M74 evidence (see `X100T_M74_HANDOFF.md`):

1. **RAW CONVERSION fractional selection:**
   * trace RAW CONVERSION's HIGHLIGHT / SHADOW TONE rows and their commit in 0xcbf34c, and the conversion's end;
   * then prototype a conversion-only half value (`X100T_M74_TONE_RAW_CONVERSION.md`, B-12).
2. **Effects in CONTINUOUS frames:** first disclose the skip natively, on the DRIVE screen or the effect rows. Lifting the skip needs burst buffer ownership established and per-frame pass cost measured (`X100T_M74_BURST_EFFECTS.md`, B-14).
3. **Card films in FILM SIMULATION BKT:** establish a card film's processing in a bracket frame before offering it in the bracket picker (`X100T_M74_FILM_BRACKETING.md`).
4. **Grain bracketing semantics:**
   * locate the bracket frame index at the mod's still entry;
   * decide explicitly what a grain bracket varies;
   * only then build (`X100T_M74_GRAIN_BRACKETING.md`).
5. **CONTINUOUS HIGH rate:** find why the emulator gives HIGH the same rate as LOW, about 3 frames per second (`X100T_M74_MULTIFRAME_CAPTURE.md`).
6. **Persistence breadth:**
   * C1 and C3–C6;
   * HIGHLIGHT and SHADOW halves together across a cycle;
   * recipes and card swap after a cold boot (`X100T_M74_TONE_PERSISTENCE.md`).
7. **Carried from M73:** card films and variant 0 for half steps; NR Level 4 model; approved-emulator CL run.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (74): ranked from M73 evidence (see `X100T_M73_HANDOFF.md`):

1. **RAW CONVERSION fractional selection:** trace RAW CONVERSION's HIGHLIGHT / SHADOW TONE commit in the per-conversion block 0xcbf34c (as M65 did for FILM SIMULATION), then prototype a conversion-only half value read by the mixer while `x100t_fx_tone_suspended` is set, cleared when the conversion ends (`X100T_M73_TONE_RAW_CONVERSION.md`, B-12).
2. **Card films and variant 0:** run half steps with a card film loaded, and find a state that selects variant 0 (state [0x1a0] = 2 with [0x230]) (`X100T_M73_TONE_TABLE_VARIANTS.md`).
3. **Keys 200–224 and the plan-c / plan-d RAW difference:** isolate why one brighter RAW+JPEG pair's CFA differed in 5.27% of samples between plans whose still-engine writes are identical.
4. **NR Level 4:** an experimental-only still-engine spatial filter model following the X70 stage semantics, with its own identity, before any named mode (B-02, `X100T_M73_NOISE_REDUCTION.md`).
5. **EDIT/SAVE CUSTOM SETTING with half steps** through the C1–C7 editor in the emulator (carried from M72).
6. **Approved-emulator CL** with a bus watch, run only (carried from M72).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (73): ranked from M72 evidence (see `X100T_M72_HANDOFF.md`):

1. **Q selection:** add a rear command-dial input to the experimental runner (not the approved emulator), then select a half step from a Q tile and photograph it. Today Q displays half steps but changing a tile value is not executed (B-11, `X100T_M72_TONE_MENU_INTEGRATION.md`).
2. **Half steps through recipes, C1–C7 and power cycles in the emulator:** apply a card recipe with `highlight: 1.5`, SAVE / UPDATE RECIPE while a half step is in effect, store it in a C slot, power-cycle and photograph. These paths are host-verified only (`X100T_M72_TONE_RECIPE_COMPATIBILITY.md`).
3. **EDIT/SAVE CUSTOM SETTING in the emulator:** drive the C1–C7 editor's HIGHLIGHT / SHADOW lists, which carry the half rows but were not exercised.
4. **Grid variant (key % 4) and DR:** decode what selects the variant and check half steps at DR200/DR400 and high ISO. M72 checked PROVIA and three other films at DR100 (`X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md`). Also identify the stage that consumes grid keys 200–224, whose half-step mix changes combined photographs slightly.
5. **Approved-emulator CL:** with a bus watch, check whether the approved emulator reaches the live-view reprogramming that precedes each CL frame in experimental build 4 (`X100T_M72_MULTIFRAME_CAPTURE.md`). Run it only; do not modify it.
6. **NR:** an opt-in emulator spatial-filter stage modeled from published behavior, or camera evidence. Until then no named mode (B-02).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (72): ranked from M71 evidence (see `X100T_M71_HANDOFF.md`):

1. **Build half-step tone natively:** add mod-owned HIGHLIGHT/SHADOW half fields (settings format change with migration), a hook on the grid lookup 0x93b4cc that applies stock's blend rule at t = 64 between adjacent levels, and native rows, Q, recipes, C1–C7, persistence, reset and RAW CONVERSION. Then run emulator pixel validation: integer identity, neutral identity, betweenness and monotonicity across films and DR (`X100T_M71_EXTENDED_TONE.md` §4).
2. **Variant and blend factor:** decode what selects the grid variant (key % 4) and the blend factor at context +0x19c, so that half steps are correct at every ISO and DR (`X100T_M71_REGISTER_WRITERS.md`).
3. **Run the three prepared bus watches** (`m71-w-chg-nr+2`, `m71-w-shot-nr+2`, `m71-w-shot-sh-2`), and trace the luma NR parameter source upstream of 0x93df08.
4. **Keyboard host:** a RAM write watch on 0xcbc608–0xcbc660 during WIRELESS NAME / EDIT FILE NAME, to find the screen that owns the text fields (`X100T_M71_NATIVE_KEYBOARD.md`).
5. **Aspect:** watch the JPEG encoder's descriptor during a 16:9 shot to find the X100T warp setup (`X100T_M71_SHAPE_ASPECT.md`).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (71): ranked from M70 evidence (see `X100T_M70_HANDOFF.md`):

1. **The still-engine upload:** add an MMIO write trace to the experimental runner and record the stock code that writes FFF44010–FFF44130 and FFF44228/462C–640 during a shot. That is the X100T hook point named NR modes and any tone extension would need (`X100T_M70_NOISE_REDUCTION.md` §4).
2. **An emulator NR stage (opt-in):** without one, no NR mode can be validated beyond its words. Model the luma texture stage and chroma passes from published behavior only, with tests, or keep NR modes blocked.
3. **FujiMod half-step tone definition:** obtain the documented or permitted definition of −1.5/−0.5/+0.5/+1.5; the X100T gain-table words for all stock values are recorded (`X100T_M70_EXTENDED_TONE.md` §3).
4. **Sensor controls read-only:** expose `global_seconds`, the shutter drive and reset row, to explain the 1/30 and 1/1000 wraps and the 1/250 anomaly (`X100T_M70_SHUTTER_MODEL.md`).
5. **Carried from M69:** a synthetic access point; the eye-sensor proximity model; the date-folders contract.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (70): ranked from M69 evidence (see `X100T_M69_HANDOFF.md`):

1. **A synthetic access point for the X100T boot:** plumb `access_point` and `capability_reply` through `open_camera` in the experimental tree (opt-in, rebuilt, tested), then select a synthetic SSID in PC AUTO SAVE's network list and record association, lease and the first relayed TCP connection (`X100T_M69_PC_AUTO_SAVE.md`).
2. **The leaf-shutter wrap:** expose the sensor's `global_seconds` read-only, compare `t - Δ` with linear RAF values at 1/125–1/500, and make a negative interval a refusal rather than a wrap (`X100T_M69_SHUTTER_MODEL.md`).
3. **Eye sensor:** wire the X100T's bus-0 proximity target to the tree's TMD2772 model with its external proximity input, then drive approach through VIEW MODE's eye-sensor states (`X100T_M69_FN_Q_EYE_SENSOR.md`).
4. **Date-folders contract:** locate the three unmapped X100T routines, confirm the four pairings and verify every hook site's bytes before any port (`X100T_M69_STORAGE_FEATURES.md`).
5. **Carried from M68:** a verified scratch for HALATION and CLARITY in a conversion; a stock refusal for an unavailable card film; the extended tone/NR parameter path.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (69): ranked from M68 evidence (see `X100T_M68_HANDOFF.md`):

1. **A verified scratch for HALATION and CLARITY in a conversion:** RAW CONVERSION's record group has one slot, reserved and holding the output (`X100T_M68_CONVERSION_MEMORY.md`). Write-watch the group's reservation table through a whole conversion to find whether stock frees a slot after its YCC stage; only a slot proven free is a candidate.
2. **A stock refusal for an unavailable card film:** open RAW CONVERSION on a RAF stock cannot develop (another body's) and trace the message or return path it uses; that path is the candidate for a visible "film unavailable" (`X100T_M68_CARD_FILM_FALLBACK.md`).
3. **Extended tone and NR:** the shot never reads the tone/NR fields, so write-watch from setters 0x903a4c / 0x903abc / 0x900f08 through 0x8a1600 to the converted parameter and its consumer, before any value outside stock's five is offered (`X100T_M68_EXTENDED_TONE_NR.md`).
4. **Experimental emulator: short exposures and a spatial still scene.** Exposures above 1/500 render wrongly (`X100T_M68_ISO_EXPOSURE.md`), and build 4 feeds EXR II stills a 1 x 1 scene. Both are emulator work with their own tests; the scene RAF method (`reports/custom-run/m52-c-raw-l32`) stands in until then.
5. **Aspect capture contract:** unchanged from M67's list (`X100T_M67_SHAPE_ASPECT.md` section 5).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (68): ranked from M67 evidence (see `X100T_M67_HANDOFF.md`):

1. **Silent PROVIA on RAW CONVERSION's list:** trace how stock draws the RAW CONVERSION list, then disclose (or refuse) a conversion whose recorded card film's slot is empty or unreadable. Only after that, a film identity recorded at capture, once a RAF storage contract exists (`X100T_M67_CARD_FILM_IDENTITY.md` §3).
2. **HALATION and CLARITY in a conversion:** find why the effect lease is unusable during the conversion pass (x100t_fx word 37), and acquire it there safely (`X100T_M67_RAW_CONVERSION_EFFECTS.md`).
3. **Heavy conversions and auto power-off:** repeat EXPIRED, NEGATIVE, MONOCHROMATIC COLOR and combined with stock AUTO POWER OFF set to OFF through native keys. Also add a colored, high-contrast scene so COLOR CHROME, FX BLUE and HALATION have pixels to change.
4. **Aspect capture contract:** the full request diff of a 16:9 shot against 3:2, the EXIF and preview dimensions of the stock sizes, and when overlay 48 is resident (`X100T_M67_SHAPE_ASPECT.md` §5). 65:24 only after that.
5. **Tone, NR and framing consumers:** as in M66's list (unchanged; `X100T_M67_HANDOFF.md`, Track E).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (67): ranked from M66 evidence (see `X100T_M66_HANDOFF.md`):

1. **Framing guideline reader:** "event 0x50" is the setting apply dispatcher 0x107df0c, and it ignores FRAMING 0xe2. Watch reads of the stored choice (0xc97bb1, set 0) while live view runs in the experimental emulator, to find the reader and the overlay plane. GOLDEN RATIO only after that (`X100T_M66_HANDOFF.md` Track E).
2. **Tone and NR consumers:** watch reads of the 0x107df0c cache during a development: 0x152f3f4 and 0x152f420 (HIGHLIGHT and SHADOW), 0x152f424 (NR). Find the curve and NR parameter tables before any extended value is offered (`X100T_M66_EXTENDED_TONE.md`, `X100T_M66_NOISE_REDUCTION.md`).
3. **RAW CONVERSION in the approved emulator:** model the JPEG marker path it refuses (M62), then repeat the M65, card-film, WB SHIFT and conversion-effect matrices there.
4. **Current recipe:** a current-recipe reference in settings format 3, then UNSELECT, COMPARE WITH CURRENT and an opt-in AUTO-UPDATE (`X100T_M66_RECIPE_MANAGEMENT.md` §3).
5. **Conversion sizes and rows:** conversion passes for sizes other than L 3:2 (trace their plane geometry), and FujiMod's per-conversion effect rows.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (66): ranked from M65 evidence (see `X100T_M65_HANDOFF.md`):

1. **Framing guideline overlay:** trace event 0x50 from its poster 0x107df0c to its handler and the overlay plane it draws; capture GRID 9, GRID 24 and HD FRAMING; only then decide GOLDEN RATIO (`X100T_M65_FRAMING.md`).
2. **RAW CONVERSION in the approved emulator:** model the JPEG marker path the approved emulator refuses (M62 `m62-r-explore`) as emulator work with its own tests, then repeat the 21-run matrix there; add a WB-changed added-film conversion (`X100T_M65_RAW_CONVERSION.md` §4).
3. **UPDATE RECIPE restore paths:** model stock's SD error path after an aborted CMD25 (build 4 refuses `SD PIO without request`), opt-in, so 9+ faults reach the mod's -47/-49 and a backup fault -48 (`X100T_M65_RECIPE_RECOVERY.md` §4).
4. **More than 13 native pages:** shared-group pages with a root swapped on entry (`X100T_M65_NATIVE_MENU_ARCHITECTURE.md` §4), only when a feature needs them.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (65): ranked from M64 evidence (see `X100T_M64_HANDOFF.md`):

1. **RAW CONVERSION added films:** in the experimental emulator, open the RAW CONVERSION picker and search guest RAM for an 11-entry list; if none, trace the picker's draw while pressing DOWN to the routine that maps a row to a film. Only then hook it, with stock-word checks (`X100T_M64_RAW_CONVERSION.md` §3).
2. **Framing guideline overlay:** find where X100T 1.11 enables the guideline in the shooting display, capture GRID 9, GRID 24 and HD FRAMING; then decide GOLDEN RATIO against the located draw routine (`X100T_M64_FRAMING.md`).
3. **UPDATE RECIPE write failure:** a card model that answers a write-protected or failed write as stock expects, so the backup-failure and restore paths run end to end (`X100T_M64_RECIPE_UPDATE.md` §3).
4. **MONOCHROMATIC COLOR:** gray the row for color films, as FujiMod's manual describes.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (64): ranked from M63 evidence (see `X100T_M63_HANDOFF.md`):

1. **RAW CONVERSION added films:** locate the RAW CONVERSION picker's film list. Trace the picker's draw with store watches while pressing DOWN, then add our films there with stock-word checks and verify development per film (`X100T_M63_RAW_CONVERSION.md`).
2. **Experimental qualification matrix:** the remaining effects, card and hidden films, recipes, favorites, C1–C7, RESET, ULTRAFINE output, and RAW integrity with effects on. Use a mid-gray and colour scene, and always run with `--code-buffer-commit` (`X100T_M63_EXPERIMENTAL_COMPATIBILITY.md` §2).
3. **MONOCHROMATIC COLOR:** choose and verify a native grouping for the row, then build the original toning stage (`X100T_M63_MONOCHROMATIC_COLOR.md` §3).
4. **WB SHIFT:** repeat on a colour scene for all added films.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (63): ranked from M62 evidence (see `X100T_M62_HANDOFF.md`):

1. Experimental mod loader: port `power_cycle.boot_install` and `still_effects.install` to experimental build 4 with a code-write and translation-cache coherence check (the analog of the approved `code_buffer_commit`) and focused tests; then qualify the sealed mod there against same-environment effects-off controls.
2. With the mod loaded there: our M52 films in the RAW CONVERSION picker, a per-film RAW CONVERSION comparison, then WB SHIFT for those films (`X100T_M62_RAW_CONVERSION.md`, `X100T_M62_WB_SHIFT.md`).
3. MONOCHROMATIC COLOR: find the consumer of the register table at `0xb5ee60` and prove a pixel effect before any control (`X100T_M62_MONOCHROMATIC_COLOR.md`).
4. Keyboard naming stays blocked unless a stock text-entry owner that does not store into settings `0xb0`/`0xb1` is found (`X100T_M62_NATIVE_KEYBOARD.md`).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (62): ranked from M61 evidence (see `X100T_M61_HANDOFF.md`):

1. Keyboard host: identify the stock screen that owns text fields `0x1ff`/`0x200` (buffers `0xcbc608`/`0xcbc62e`) and whether it can be opened with a caller buffer and a completion, as the X70's playback keyboard is. Only then add RENAME RECIPE (`X100T_M61_RECIPE_NAMING.md`, `X100T_M61_RECIPE_PERSISTENCE.md`), naming at SAVE CURRENT SETTINGS and C1–C7 names.
2. Experimental emulator P12: readiness from bounded bands instead of base 0, plus the X100T `cfgdata_location` fact (`X100T_M61_INPUT_CALIBRATION.md` §3); qualify it against early-press refusal on other bodies, then run menus, RAW+JPEG and framing there and qualify the mod.
3. Group B (RAW CONVERSION films, WB SHIFT, MONOCHROMATIC COLOR) only once the owners of a private upstream change components clarify permission; the user decides whether to ask.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (61): ranked from M60 evidence (see `X100T_M60_HANDOFF.md`):

1. Experimental emulator menu keys: the X100T's resistor-ladder keys need its loaded configuration data (`0xBE0548` reads 0 at REC). Establish how the stock firmware loads it, and supply it only from a recorded, authorized source; then run the stock menu, RAW+JPEG and framing matrix there.
2. Then qualify the sealed mod there with same-environment effects-off controls (representative set in `X100T_M60_COMPATIBILITY.md`).
3. Framing: in whichever emulator reaches the DISP/BACK guide mode, select GRID 9, GRID 24 and HD FRAMING natively and record their drawing and clearing.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (60): ranked from M59 evidence (see `X100T_M59_HANDOFF.md`):

1. Framing: identify settings 0xde/0xdf and the overlay calls under their reader (lr 0xf5ac94), and find whether the emulator exposes the EVF output; add guides only once a stock guide draws.
2. CL burst: find why a held CL press saves nothing (still chain under continuous drive), then exercise the mod's burst bypass.
3. Experimental emulator: revisit only when upstream's X100T board builds (the optics type and device inputs); rerun the stock matrix there first.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (59): ranked from M58 evidence (see `X100T_M58_HANDOFF.md`):

1. Framing guidelines: a stock-grid run in the REC view to resolve X100T's overlay draw path (`X100T_M58_FRAMING_GUIDELINES.md`, next steps); add guides only once it draws.
2. ULTRAFINE in Q and Fn IMAGE QUALITY, and an icon for the SHOOTING row, through the same value rows and key translation.
3. Aspect ratios: trace the IMAGE SIZE crop and encoder window paths (`X100T_M58_ASPECT_RATIOS.md`, next steps) before any new ratio.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (58): ranked from M57 evidence (see `X100T_M57_HANDOFF.md`):

1. FILM BORDERS NEGATIVE: setting 0x3fd, value 17, an original inversion before borders and stamp; measure its cost first.
2. A cheaper ORANGE LED glow, with output unchanged.
3. A stock "clock not set" signal, if one exists, for DATE STAMP.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (57): ranked from M56 evidence (see `X100T_M56_HANDOFF.md`):

1. Settings-file version 2: more values per set, migration of version-1 files and C1-C7 sets.
2. DATE STAMP on the CREATIVE EFFECTS page (seven-segment digits, stock's clock, after borders).
3. FILM BORDERS' NEGATIVE row, and a saved frame counter.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (56): ranked from M55 evidence (see `X100T_M55_HANDOFF.md`):

1. FILM BORDERS: a menu place (FILM EFFECTS is full), drawing in place in the saved window, native settings, recipe keys, reset.
2. DATE STAMP after borders, from stock glyphs and stock's clock.
3. Stock text entry (SET-UP 3 EDIT FILE NAME) for recipe naming.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (55): ranked from M54 evidence (see `X100T_M54_HANDOFF.md`):

1. Native LIGHT LEAKS: a FILM EFFECTS page (LEAKS, COLOR, EXPIRED), three persisted values, recipe keys light_leaks*, C1-C7, FILM EFFECTS RESET.
2. FILM BORDERS in the saved window (request +0xa0/+0xa4).
3. Stock text entry (SET-UP 3 EDIT FILE NAME) for recipe naming.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (54): ranked from M53 evidence (see `X100T_M53_HANDOFF.md`):

1. Reach SET-UP in emulation and locate stock text entry (buffer, limits, return) for recipe naming.
2. EDIT RECIPE over a bounded working copy, saved as a new verified file, then the old one deleted.
3. Recipe EXIF: the JPEG destination's allocator.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (53): ranked from M52 evidence (see `X100T_M52_HANDOFF.md`):

1. A native recipe view and edit page (stored fields only, live settings untouched); 28 KB of image headroom.
2. Film measurements at other ISO and DR settings, and RAW conversion with added films.
3. The shot-then-save restart path that reads the film back as ASTIA.
4. The capture JPEG destination's allocator (recipe EXIF).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (52): ranked from M51 evidence (see `X100T_M51_HANDOFF.md`):

1. A native recipe view and edit page (stored fields only, live settings untouched); the image now has 28 KB of headroom.
2. Stock text entry for recipe names.
3. Measure what stock leaves free in lease group 0x22 before moving per-pass tables there.
4. The capture JPEG destination's allocator and capacity (recipe EXIF).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (51): ranked from M50 evidence (see `X100T_M50_HANDOFF.md`):

1. Memory headroom first: measure a second code or BSS region with our own evidence (the mod image is about 5 KB below STATE); upstream's spill range is a candidate to test, not adopt.
2. A native recipe view and edit page (stored fields only, live settings untouched).
3. Stock text entry for recipe names.
4. The capture JPEG destination's allocator and capacity (recipe EXIF).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (50): ranked from M49 evidence (see `X100T_M49_HANDOFF.md`):

1. Native recipe management on the camera: SAVE CURRENT SETTINGS as a recipe file and favorite assignment through a stock confirmation, writing through the verified settings-file route; naming stays on the host unless stock's text entry proves usable.
2. Trace the capture JPEG buffer at `0x1f049ac0` back to its allocation and size: the only path to in-camera recipe EXIF.
3. Native viewing of a recipe's settings (a read-only page).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (49): ranked from M48 evidence (see `X100T_M48_HANDOFF.md`):

1. Locate the capture-time Exif builder and measure its buffer capacity and write layout: the only path to in-camera recipe EXIF.
2. Extended NR only after a reference for NR output exists (the emulator models none).
3. Tone half steps derived per film from stock's adjacent steps, each with a reference.
4. Grain TEXTURE waits for documented options; smooth skin waits for documentation.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (48): ranked from M47 evidence (see `X100T_M47_HANDOFF.md`):

1. Make clarity cheaper (incremental interpolation across each cell), with output unchanged.
2. A FILM EFFECTS reset row (OK/CANCEL in stock's style), if Bryce approves the proposal in `X100T_M47_ADVANCED_EFFECTS.md` §6.
3. Noise reduction and tone extensions from the FujiMod manual pages, with authorized or original engines.
4. Recipe EXIF in camera. Grain TEXTURE waits for documented options; smooth skin waits for documentation.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (47): ranked from M46 evidence (see `X100T_M46_HANDOFF.md`):

1. C1-C7 recall exercised through the FILM EFFECTS pages; stock SETUP RESET behavior with the effects set.
2. Halation SIZE as an original extension on the HALATION EFFECT page, if Bryce wants it (no invented values).
3. Grain TEXTURE, clarity and smooth skin need permission or an authorized definition first.
4. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

No upstream contact.

Superseded note (46): the dedicated menu architecture (see `X100T_M45_STOCK_UI.md`):

1. A genuine sixth SHOOTING tab: a collision-free key in the tab registry `0xa9f698`, an availability row for setting 5, column scrolling, and transitions to SETUP.
2. FILM EFFECTS and RECIPES as stock full-page submenus on SHOOTING 6. Restore stock SHOOTING 5.
3. Right-aligned values (per-string metadata x); current values on the pages; checks after recall, restart, cancel and reset.
4. Then halation SIZE as an original extension, if wanted. Clarity, smooth skin and grain texture need permission first.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (45): ranked from M44 evidence (see `X100T_M44_HANDOFF.md`):

1. Stock-correct effect menus: no tab overflow, right-aligned values, current values on nested pages.
2. A native grain seed that varies across boots.
3. Take the plane address from the begin descriptor in the chart route (RAW+JPEG).
4. Clarity, smooth skin and grain texture where authorized engines exist; establish each permission first.
5. A sensor-side reference scene for film evaluation.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (44): ranked from M43 evidence (see `X100T_M43_HANDOFF.md`):

1. Halation and Color Chrome through the same native route: per-size validation, persistence, JPEG measurement.
2. A mid-tone test scene for grain, tone and film evaluation.
3. Log the plane pitch per shot.
4. The compatibility rule's inputs, if a route appears.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (43): ranked from M42 evidence (see `X100T_M42_HANDOFF.md`):

1. IMAGE SIZE and aspect drives; measure the still plane at M, S, 16:9 and 1:1.
2. Wire the verified ARM grain pass to a native menu setting with persistence, sized from those planes.
3. A controlled stock-film capture pair (PROVIA against Velvia and CLASSIC CHROME) to measure stock film output.
4. Identify the compatibility rule's two inputs.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (42): ranked from M41 evidence (see `X100T_M41_HANDOFF.md`):

1. Your decision: send the drafted message and offer packages A–C (per-mode layout line, two compatibility facts, five still fields) to the upstream owners.
2. Measure the still plane at M, S, 16:9 and 1:1 to confirm L 3:2 is the maximum.
3. `uncached_alias`: an emulator cache check, or keep it labeled inferred.
4. Decode the compatibility rule words.
5. The crash, only with a new method.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (41): ranked from M40 evidence (see `X100T_M40_HANDOFF.md`):

1. Your decision: offer the X100T `lib/films` facts and the still-plane fields upstream (unblocks their X100T film, recipe and hide-film mods and a private upstream change port).
2. Measure `still_raf_preview_width` and `still_timer_reload` in our emulator.
3. The crash: checkpoint before power-off; restore mod state step by step from the second settings save.
4. Stop duplicating upstream: no own installer, settings catalog or X100VI film port.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (40): ranked from M39 evidence (see `X100T_M39_HANDOFF.md`):

1. Record and check the loaded emulator in every run (refuse when it is not the fork).
2. The native crash: checkpoint before power-off and bisect the mod state; instrument the mod's stores (read only).
3. Host features: custom film curves, tone presets, first host JPEG effects on copies (`X100T_M39_FUJIMOD_PARITY.md`).
4. F14: the function table at 0xb46aac and its request.
5. Section table: follow branches and two call levels in the forward method.
6. Movie: the mode value for movie recording at 0x117d930.
7. Wi-Fi only with your written authorization.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (39): ranked from M38 evidence (see `X100T_M38_HANDOFF.md`):

1. The power-off bus1 refusal that appeared between M37 and M38 (stock-only MMIO watch of the bus1 controller through power-off).
2. The power-off access violation: your decision on reporting it to Jake; emulator-only narrowing from a checkpoint before power-off.
3. F11 and F14: their callers' run-time arguments.
4. Section table: caller-side propagation for stores whose base is a function argument.
5. Movie: which warp-entry caller passes a non-null table (static; no model change).
6. Wi-Fi only with your written authorization of an isolated newer-FujiMod setup (see `X100T_M36_WIFI_DECISION.md`).

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (38): ranked from M37 evidence (see `X100T_M37_HANDOFF.md`):

1. Your decision on the slot-list icon defect (always keep stored C1–C7 films in the rows, or only while a custom-setting list is open), then implement and rerun Gate 1.
2. Narrow the power-off emulator crash seen with the mod loaded (emulator-only bisection; no change to protected code).
3. F11 and F14: their callers' run-time arguments.
4. Section table: caller-side propagation for stores whose base is a function argument.
5. Movie: which warp-entry caller passes a non-null table (static; no model change).
6. Wi-Fi only with your written authorization of an isolated newer-FujiMod setup (see `X100T_M36_WIFI_DECISION.md`).

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (37): ranked from M36 evidence (see `X100T_M36_HANDOFF.md`):

1. Drive the custom picker's OK path for a hidden stored film (save, recall, rows) and the Fn picker under recipes.
2. A strict-checker bound for computed-pointer stores into the section-table entries (assumption A).
3. F03 and the other 9 UNKNOWN flash sites.
4. Movie: who fills the warp parameters 4 and 992 (static; no model change).
5. Wi-Fi only with your written authorization of an isolated newer-FujiMod setup (see `X100T_M36_WIFI_DECISION.md`).

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (36): ranked from M35 evidence (see `X100T_M35_HANDOFF.md`):

1. Wi-Fi decision: accept NOT-EXERCISED, a spike on upstream's own tree (#379), or a pin move.
2. The other 10 UNKNOWN flash sites.
3. A static bound for writes into the section table (assumption A of F16/F19).
4. What warp 0x30/0x48 encode (movie refusal).
5. Checked routes to the Fn and custom pickers.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (35): ranked from M34 evidence (see `X100T_M34_HANDOFF.md`):

1. FujiMod pin decision (#378 + #379) for the Wi-Fi button; then a watched session.
2. The lingering hidden row after a direct pick (a mod change; needs a decision).
3. The other 10 UNKNOWN flash sites.
4. A static bound for writes into the section table (assumption A of F16/F19).
5. What warp 0x30/0x48 encode (movie refusal).
6. Checked routes to the Fn and custom pickers.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (34): ranked from M33 evidence (see `X100T_M33_HANDOFF.md`):

1. FujiMod pin decision for #379 `capability_reply` (WLAN), then a watched Wi-Fi-button session.
2. The 0x8A0000 descriptor directory behind F16/F19.
3. F03 and the other 11 UNKNOWN flash sites.
4. Movie recording refusal (static first).
5. Picker follow-up after a direct pick; card-film recipes in the editor.
6. Device evidence for the register writes and DMA maps; an independent per-value method.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (33): ranked from M32 evidence (see `X100T_M32_HANDOFF.md`):

1. The descriptor directory at 0x8A0000 behind F16/F19 (F16 ends exactly at 0x4D0000).
2. F03's callees' indirect targets and the other 11 UNKNOWN flash sites.
3. Hide-films picker defect (needs a decision: it changes emulator-mod film behavior).
4. Movie warp refusal (static first) and a checked WLAN input.
5. Device evidence for the 15 register writes and the DMA maps.
6. An independent per-value method for the 44 UNKNOWN values.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (32): ranked from M31 evidence (see `X100T_M31_HANDOFF.md`):

1. The 11 RUNTIME_UNKNOWN flash sites (function-pointer tables, the 0x920974(3) object).
2. Device evidence for the 15 register writes (the 0xfff1xxxx blocks have no model).
3. Movie refusal (static first), a checked language path with a full-candidate watch, card eject.
4. The 44 UNKNOWN values.
5. ABI: indirect targets, `svc #0`, the 23 unexercised callees.
6. Stock's EXIF writer (static); the hide-films page through the menu ABI in the emulator.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (31): ranked from M30 evidence (see `X100T_M30_HANDOFF.md`):

1. The 14 UNKNOWN NAND reads.
2. The 15 candidate-valued register writes: register maps and DMA semantics.
3. Movie refusal, language path and card eject in the emulator.
4. The 44 UNKNOWN values.
5. ABI: indirect targets, `svc #0`, the 23 unexercised callees.
6. On-camera HIDE FILMS page and in-camera recipe EXIF.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (30): ranked from M29 evidence (see `X100T_M29_HANDOFF.md`):

1. Model the 16 run-time NAND reads and the font loader.
2. Classify the 13 new candidate-valued MMIO writes.
3. Write watches across language changes, movie, card reinsertion and bracketing.
4. Indirect-call and `svc #0` targets for the 40 + 10 callees.
5. The 46 unresolved values in the candidate.
6. Emulator features: HIDE FILMS page, recipe EXIF.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (29): ranked from M28 evidence (see `X100T_M28_HANDOFF.md`):

1. Formally re-scope the candidate to [0x4D0000, 0x600000), and add a language-bank hazard test.
2. hide-films for built-in films, the default set and the page (emulator only).
3. Run-time DMA destinations and an emulator write-watch across languages, card I/O, movie and Wi-Fi.
4. Bound the 51 failing callees.
5. Command-dial event mapping and detent calibration.
6. The remaining unresolved readers and stores.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (28): ranked from M27 evidence (see `X100T_M27_HANDOFF.md`):

1. Mechanical AAPCS audit of callees: the path to promoting up to 301 held sites.
2. DMA-master inventory, including SD0 `0xfff50000`.
3. hide-films on the verified menu ABI (emulator only).
4. Command-dial direction located statically.
5. The 83 unresolved candidate constructions.
6. Upstream port decisions after merge.
7. recipe-exif.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (27): ranked from M26 evidence (see `X100T_M26_HANDOFF.md`):

1. Independent witness checker for the 1,028 PENDING_WITNESS sites, and re-verification of all v2 NO_OVERLAP sites.
2. Reduce the UNKNOWN mass nearest the candidate.
3. Resolve the 83 unresolved candidate constructions: global store-to-load matching, indirect-call targets, and a sound frame-restore rule.
4. DMA engine and descriptor enumeration.
5. Mechanical AAPCS audit.
6. Emulator-only features: recipe-exif (EXIF writer), hide-films; characterize `0xfff30004` statically.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Superseded note (26): ranked from M25 evidence (see `X100T_M25_HANDOFF.md`): (1) recipe workflow end to end: an emulator C1–C7 recall run of editor-written recipes with JPEG comparison; (2) oracle v2 (architectural coprocessor op1 decode; PC-based block exact footprints) and CFG v2 (no fall-through after unconditional returns; PC-load targets as data), then ONE controlled census recount with a record-level delta (MAY/UNKNOWN may move only to UNKNOWN or stay; nothing to NO_OVERLAP without proof); (3) study upstream fujimod's X100T heap-execution mechanism and network-heap resident space statically (no adoption as safe); (4) offline features recipe-exif / hide-films / menu-order / date-folders / sd-volume-name; (5) interprocedural follow-up of the 104 unresolved candidate-range escapes (callee summaries for the top call targets). Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (25): guarded offline feature implementation + write-set fixpoint + updater trace — (1) implement 1-2 Category-1 emulator-only features (menu-theme, overlay-opacity) on a separate guarded branch with emulator tests, never in Jake's firmware; (2) mutable-global write-set fixpoint (bounded, capped by DMA/interrupt openness) to attempt sound UNKNOWN reduction; (3) updater commit/rollback offline trace with emulator failure injection; (4) optional byte-verbatim tracker scrape. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (24): offline feature implementation (guarded) + write-set fixpoint + updater trace — (1) implement 1-2 Category-1 emulator-only features from X100T_FEATURE_ROADMAP.md (e.g. menu-theme, overlay-opacity) on a separate guarded branch with emulator tests, never in Jake's firmware, never assumed hardware-safe; (2) mutable-global write-set fixpoint + allocator closure (capped by DMA/interrupt openness); (3) updater commit/rollback offline trace with emulator failure injection; (4) optional byte-verbatim raw-HTML tracker scrape. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (23): offline feature qualification, write-set/allocator closure, updater trace — (1) qualify the 3 EMULATOR_ONLY features (film-sims, card-films, recipes) to VERIFIED_OFFLINE with per-feature X100T-specific acceptance tests; (2) the 16 UI/filesystem offline candidates from the M22 feature matrix, each individually verified (no subsystem inference, guarded, not assumed hardware-safe); (3) mutable-global write-set fixpoint + allocator closure (capped by DMA/interrupt openness); (4) updater commit/rollback offline trace with emulator failure injection. See `X100T_M22_NEXT_MILESTONE.md` for the full prerequisite gates. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (22): offline feature qualification + write-set/allocator closure — (1) harden the three EMULATOR_ONLY FujiMod features (film-sims, card-films, recipes) to VERIFIED_OFFLINE with per-feature X100T-specific acceptance tests; (2) work the NOT_IMPLEMENTED offline backlog in roadmap order (controls, noise-reduction, aspect-ratio, framing-guideline, menu-theme, sd-volume-name, date-folders), each individually verified (no subsystem inference); (3) bounded mutable-global write-set fixpoint + allocator closure (recorded as capped by DMA/interrupt openness); (4) optional verbatim fujimod.com tracker scrape to replace the reported-115 snapshot. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (21): close the census blind spots found by M20 — (1) analyze the 40,827 Capstone-undecodable candidate-relevant words the M20 function-walk could not reach (replace the Capstone-driven instruction stream with the independent oracle end-to-end); (2) reduce the 227,495 BUDGET_EXHAUSTED capped-function accesses with a principled cap lift; (3) bounded mutable-global write-set fixpoint, recorded up front that DMA/interrupt writers cap it (~86% residual is sound uncertainty, not removable). Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (20): bounded mutable-global write-set fixpoint, accepting its ceiling:** build a per-object write-set fixpoint for mutable globals, but recorded up front that it cannot pass 81%→0: DMA/interrupt/indirect writers keep mutable objects sound-UNKNOWN (`X100T_M19_DMA_AND_EXTERNAL_WRITERS.md`). Then function-budget lifting for the 26,423 BUDGET_EXHAUSTED accesses, and parameterized/k-call-string interprocedural summaries + SCC fixpoints. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (19): PATH 1 interprocedural closure — build per-object write-set points-to for mutable globals (and raise the function-size cap), the dominant offline-solvable UNKNOWN cause (LOADED_POINTER_TOP = 167,393 = 81% of UNKNOWN); then parameterized call summaries / SCC fixpoints, allocator-global resolution, and DMA descriptor decode (`X100T_M18_EXIT_MATRIX.md`). M19 did this and found the lever is capped by external writers; it also fixed the post-indexed soundness gap (+1,388 accesses, population 288,356). Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (18): build the interprocedural callsite-summary pass and a bounded points-to for loaded pointers to attack the 209,007 UNKNOWN effective-address bases, raising the sound NO_OVERLAP fraction; then close the allocator inventory and decode DMA descriptors (`X100T_M17_EXIT_MATRIX.md`). Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (17): attack the OFFLINE-REMAINING effective-address classes — interval/loop analysis for register-arithmetic (105,173) and register-indexed (33,849) bases, interprocedural value-set summaries for argument/return bases (36,464) — which are ~89% of the unresolved surface; then allocator-global resolution and SD/imaging DMA descriptor decode (`X100T_M16_EXIT_MATRIX.md`). Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. Superseded note (16): continue offline-remaining items — dataflow for register-indexed/loaded-pointer bases (197,476 residual), allocator-inventory closure (2,291 sites), SD/imaging DMA descriptor decode, updater verify/commit-stage trace — per `X100T_M15_PHASE0_EXIT_MATRIX.md`; hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized. (Milestone 15 did the pointer/allocator/DMA/cache/updater adversarial pass.) Superseded note (15): the remaining offline items (dataflow for runtime-derived candidate pointers, SD/imaging DMA descriptors, a complete allocator inventory, the updater transaction trace with offline failure injection, per-transfer cache maintenance) per `X100T_M14_PHASE0_EXIT_MATRIX.md`; hardware stays untouched until the prerequisites in `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` are met and separately authorized. Earlier close-out items (BSS-clear and allocator trace, overlay load/unload, NAND DMA) (BSS clearing and allocator trace, overlay load/unload, NAND DMA descriptors, version/calibration stores — all offline), then seek a read-only X100T boot ROM capture on an owner's camera as Phase 1 of `X100T_M13_FUTURE_VALIDATION_PLAN.md`. Sixteen card films are the emulator-only default (milestone 12). Locate the host crash's origin by restoring before `boot_install` and before the first run, and compare host memory maps around a K=0 restore. Rerun the SD read-fault cards at sixteen. Physical work stays blocked (`X100T_PHYSICAL_TEST_READINESS.md`).

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Governed by the X100T FujiMod Master Development Assignment. Status is in `X100T_PROGRESS.md`. Emulator only.

## Track B: boot and recovery (next research milestone)

1. Finish the remaining languages, since one of six ruled out a candidate, then movie, RAW and failed card writes.
2. Classify the page-aligned MMIO values in `X100T_MEMORY_SAFETY.md`.
3. Log aborts before REC, and BSS clearing.
4. Recording buffer reservations.

## Track A: film features

1. English-media host crash: deterministic, so run a debug native build under a host debugger.
2. Film Editor contracts: menu descriptors, icon and text catalog (done for fixed films), card films, recipe refresh, preview.
3. Q dial is provisional: resolve steps per detent so odd rows are reachable.
4. RAW conversion dispatcher, and whether a RAF can be supplied.

## Track C: ACROS

Bright-scene and skin or sky tests, X100VI filter matrices as an alternative, reference comparison when images exist.

## Track D: grain

C integer kernel as emulated ARM, per-frame seed, GRAIN EFFECT menu, JPEG size targeting, reference comparison when images exist.

## Future: halation

Optional red-orange halation, separate from grain. Taylor Chapman's `lib/halation` (a private upstream change, unmerged) works on the same packed plane: highlight extraction at reduced resolution, a mask favoring light sources against dark surroundings, then compositing. WARM and NEUTRAL, Off to Strong, all integer, no camera run yet. Its values are artistic. A CineStill-style preset could be a future option, after grain and only with permission to reuse that work.

## Track E: FujiMod features

See `X100T_FEATURE_MATRIX.md`. One complete feature at a time, after the mod load path question is settled for emulator use.

## Standing risks

- Face detector latency is unmeasured; stock itself loses single shots below about 100 ms in emulation, with or without the adapter.
- Charge bank and empty face result are unmeasured models.
- Icon artwork stays local.
