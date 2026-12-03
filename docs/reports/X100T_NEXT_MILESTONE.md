# Next milestones

**Next milestone (58), ranked from M57 evidence (see `X100T_M57_HANDOFF.md`):**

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
