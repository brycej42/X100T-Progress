# X100T progress report

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Governed by the X100T FujiMod Master Development Assignment. Emulator only. Nothing committed or pushed. **NO SAFE REGION VERIFIED.**

| Track | Completed | In progress | Next | Blocked |
|---|---|---|---|---|
| **A. Film features** | Bracketing, icons, Fujifilm names and descriptions, English, Neutral hidden, Classic Negative verified, face race explained and bounded, Q selection with a provisional dial | English crash trail | Film Editor contracts | RAW conversion (no RAF input), true face latency and dial wiring (hardware) |
| **B. Boot and recovery** | Loader audit, MPU table, guard windows explained, heap located, language census, sentinel write-watch across shots, playback, menus, bracketing and power-off in three languages, Chinese graphics stop resolved, recipe check, readiness table | Wider sentinel coverage | Remaining languages, movie, RAW, DMA destinations | ROM state, SD path and recovery need hardware evidence |
| **C. ACROS** | Four prototypes, native selection, official icons, bracket, exact cold-boot restore, a private upstream change comparison | | Bright-scene tests, stronger filter trial | References, Lightroom, RAW conversion |
| **D. Grain** | Plane and encoder trace, engine, four settings through stock encoder, host benchmark, X70 engine comparison | | Trace the JPEG seam, emulated ARM run, native menu | X100VI references, hardware speed |
| **E. FujiMod features** | 29-module matrix, Taylor Chapman audit, Color Chrome host test | | One feature at a time | Menu and mod load path |

## Update 2026-11-06

Work moved outside the reference checkout. Under emulation: native recipes cover tone, dynamic range and white balance against stock's own screens; card films inherit `base` from X100T's stock tables; a missing card film falls back to PROVIA consistently; directory listing works in isolation. Host: parsers audited with sanitizers and fuzzing. Open: `iso`, `auto_iso`, `stock_choices`, joining the listing to the loader, Sepia, every physical blocker.

## Update 2026-11-06

Work moved outside the reference checkout. Under emulation: native recipes cover tone, dynamic range and white balance against stock's own screens; card films inherit `base` from X100T's stock tables; a missing card film falls back to PROVIA consistently; directory listing works in isolation. Host: parsers audited with sanitizers and fuzzing. Open: `iso`, `auto_iso`, `stock_choices`, joining the listing to the loader, Sepia, every physical blocker.

## Update 2026-11-06, manual ISO

Manual ISO recipes work through stock's save and apply path, with dynamic range judged after ISO. Stock's ISO path is traced in `X100T_ISO_NATIVE_TRACE.md`. Open: Auto ISO, JPEG at ISO 2500 and above (emulator refuses an unmodeled ISP register), modes other than P.

## Update 2026-11-11, milestone 12: sixteen-film default

Bryce approved the block numerals (gate 4), so all 20 gates pass and sixteen card films are now the emulator-only default. Code size: adapter 5,420 bytes (4,028 at four), effects image 270,048 (270,016). After the switch, selection, seven surfaces, C1–C7 cold-boot recall, fallback and restore, corrupt, duplicate and reload runs repeat the qualification results exactly, and the effects JPEGs are byte-identical. 1,320 tests pass. The emulator host crash remains unresolved (`X100T_M12_DEFAULT_ENABLEMENT.md`).

## Update 2026-11-11, milestone 12

Card slots 5–16 now draw 3 × 5 block numerals sized from the canister interior; the hardest pairs (5/6, 8/9) differ by a whole 7 × 7 px block on the Q tile, and all sixteen icons are distinct on all seven surfaces. The full sixteen-film lifecycle passes under emulation: C1–C7 after a cold boot, fallback and restore of missing films (including 215), corrupt, duplicate and long-name files, reloads; every shot equals its reference at 0 px. 19 of 20 release gates pass; gate 4 (Q readability) is pending Bryce's visual review, so the default stays at four. The emulator host crash is not fixed; one checkpoint restore right after boot prevents it, while the same capture without restore still crashes with an identical guest state. Effect tables were not moved: a full rebuild costs about 31 M instructions (4.8 %) per pass and may not fit beside Halation in the lease. Menu cost at sixteen equals four within 0.8 %.

## Update 2026-11-11, milestone 11

The seven-switch crash is an emulator host defect: the same guest state restored from a checkpoint never crashes. The fresh-card save "anomaly" was a test-script artifact; first saves work on blank, folder-only, film and recipe cards. Sixteen card films now have distinct seven-segment icons on all seven surfaces, but the Q tile is not readable enough, so the default stays at four. The directory walk bound rose from 64 to 1,024 entries. Grain and Halation buffers were not moved: caches must outlive a pass, and moving scratch alone would not reduce RAM. SD read faults stop at a stock buffer-port read the emulator cannot answer. 1,285 tests pass.

## Update 2026-11-10, milestone 10

Card films are now discovered by Jake's file rule (`NNN*.JSN`/`.JSO`, IDs from 200), with duplicates, corrupt files and recipe references by file name handled as on X70; the four existing slots behave exactly as before (0 differing values). Sixteen card films work in emulation; the default stays four until numbered icons exist for slots 5–16. A load writes nothing to the card, and power cuts in an effects save always leave one whole record. Static analysis resolved the seven address-like register values as data and found no stock XN marking on the candidate; DMA ownership stays unknown. No X100T nonpersistent execution path is established. 1239 tests pass.

## Update 2026-11-10, milestone 09

Board checkpoints are qualified under emulation: a restored test equals a fresh one to the state hash and the JPEG, 11 negative controls are undone exactly, and a checkpoint exported by one process restores identically in another. Restore costs 0.17 s plus 0.38 s of validation, against 19.5 to 34 s for a boot. `stock_choices` follows Jake's named-extension schema: validated, kept, never applied, since no extension owner exists on this body. Exposure compensation is unsupported: stock re-applies it from the dial. Recall rolled back to the plain slot at each of seven fault points. 1161 tests pass.

## Update 2026-11-10, milestone 08

Upstream FujiMod audited at `499993934d`: the new hue stage is off for every X100T stock film except Sepia, where it is a no-op, so nothing is ported. Auto ISO selection and presets are applied by recipes, equal to stock. Recall is now all or nothing. Tests are split into smoke and qualification. Open: Sepia's tint field `0x54c`, JPEG at ISO 2500 and above, per-channel tone (not found).

## Evidence levels

| Feature | Host | Emulator host | Emulated ARM | Stock path under emulation | Hardware |
|---|---|---|---|---|---|
| Film adapter | | | Yes | Yes | No |
| Native menus and icons | | | Yes | Yes | No |
| ACROS | | | Yes | Yes | No |
| Grain | Yes | Yes | **Yes, CPU0, equals the oracle** | **Yes, at the begin seam** | Strengths are X70 values; caches unverified; no menu |
| Halation: WARM, RED, NEUTRAL | Yes | Yes | **Yes, CPU0, equals the oracle** | **Yes, at the begin seam** | Working memory leased from stock; no menu |
| Custom tone | Yes | Yes | Yes, stock curve registers | Stock hardware path | Half step shown; no menu |

Native rows for grain, halation, Color Chrome and FX Blue work under emulation, with card persistence through cold boot. See `X100T_NATIVE_SETTINGS.md`.
| Color Chrome, FX Blue (Taylor's law) | Yes | Yes | **Yes, byte-identical to host** | **Yes, at the begin seam** | X100VI-fitted; not X100T; no menu |

Adapter and menu changes are written into emulated RAM by test tools. They are not installed firmware.

## Repository audit

Done: `X100T_REPOSITORY_AUDIT.md`, `X100T_REUSABLE_CODE_INDEX.md`, `X100T_BRANCH_COMPATIBILITY_MATRIX.md`, `X100T_RESEARCH_OPPORTUNITIES.md`.

## Closest milestone

Film Editor interface contracts, because the Editor unlocks card films, recipes and Neutral's new home.

## Nested menus, 2026-11-05

Done under emulation: GRAIN EFFECT and HALATION EFFECT parents, both Color Chrome rows, row icons, native navigation, 19-run JPEG grid, cold boot, card failures. See `X100T_NESTED_MENUS.md`. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.

## C1–C7 effect settings, 2026-11-05

Done under emulation: effects follow stock C1–C7 through save, recall, preview and cancel; two-file `EFFECTS.BIN`/`EFFECTS.ALT` storage with read-back. Seven slots match direct references by pixels. See `X100T_CUSTOM_SETTINGS.md`. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.

## Film display, recipes and card films, 2026-11-06

Done under emulation: official icons for all 20 films on seven surfaces; named recipes from Jake's card layout; card films `200.JSN`–`203.JSN`; Film Editor contracts. See `X100T_FILM_EDITOR_CONTRACTS.md`. The on-camera editor is blocked on the menu framework port and a verified code region. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.

## Update 2026-11-11, milestone 13: boot architecture and hardware safety case

Research milestone, emulator and static only. Reconstructed the X100T boot chain as far as evidence allows: the loader (vectors, CP15/MPU setup), two kernels and resident units are VERIFIED IN ORIGINAL X100T FIRMWARE; every boot-ROM stage is UNKNOWN because no X100T ROM has been captured (the captured EXR II ROM is the X70's). New finding: the X100T and X70 1 KiB ROM boot headers differ in exactly one word (`+0x200`, `0x04010001`→`0x04040001`, a DRAM parameter), so X70 DRAM bring-up cannot be reused unchecked. FF80 service table (150 app80 entries, gate `0xf7`, 256 B read / 1 write) matches the X70 and is located statically only — no X100T FF80 session has run. DMA ownership of the candidate execution range and hardware MPU/cache state stay UNKNOWN. The emulator host crash is still open. A formal 14-row hardware safety case returns **PHYSICAL TESTING NOT READY**: rows for the boot ROM and nonpersistent execution are BLOCKED, the rest UNKNOWN for hardware. 1320 tests plus 4 new static boot tests pass.

## Update 2026-11-11, milestone 14: offline Phase 0 close-out

Static/emulator research, no feature change. Mapped the firmware's RAM initialization (1,341 clear/copy loops; two large zero ranges at `0xbde520`–`0xf52b00` and `0x152e2e0`–`0x1977800`, neither overlapping the candidate). Showed the candidate `0x4d0000`–`0x640000` has no startup-init overlap, no constructed pointer into it (the 10 numeric hits are masks/bounds/offsets, not addresses), no reachable allocator, and no overlay occupancy. Characterized the NAND DMA path (controller `0xfff52000`, aperture `0xfff52400`, state table `0xc9fe58`, channels 0–1, caller-supplied destination); SD/imaging DMA stay UNKNOWN masters. Downgraded the `+0x200` boot-header label to "associated with DRAM init in the X70 interpretation; X100T semantics unverified". FF80 read handlers are address-validated and session-gated, destructive classes excluded; no X100T workflow is read-only (exit unreviewed). Candidate temporal verdict: NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS — not SAFE. Hardware readiness unchanged: PHYSICAL TESTING NOT READY. 1,324 tests plus 6 new host controls pass.

## Update 2026-11-11, milestone 15: adversarial offline continuation

Static/emulator, no feature change. Built an interprocedural-aware effective-address analyzer (lattice over movw/movt, PC-relative, literal-pool loads, add/sub chains, copies, call args): of 89,492 resolved memory-access bases, 0 reach the candidate `0x4d0000`-`0x640000`, and 0 candidate pointers are passed as call args; 197,476 unresolved bases are the residual surface. Allocator inventory NOT closed (2,291 mutation sites; 3 known families miss the candidate). Located the X100T SD host controller in the X100T binary (`0xfff44000`/`0xfff48000`) and found storage DMA uses the uncached alias (bit `0x40000000`) for coherency. Updater write primitives located (erase `0x94c958`, write `0x94cb28`); verify/commit/A-B/journal UNKNOWN; emulator failure injection BLOCKED (unfaithful updater). Host crash correlates with RESET-ON-RESTORE native state. Candidate verdict unchanged: NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS, not SAFE. PHYSICAL TESTING NOT READY. 1,334 tests pass.

## Update 2026-11-11, milestone 16: adversarial offline closure

Static/emulator, no feature change. Decomposed the dominant unknown — the unresolved effective-address bases — by reason: of 286,968 memory accesses, 68,065 resolved (0 reach the candidate) and 218,903 unresolved, now categorized (register-arithmetic 105,173; register-indexed 33,849; argument 30,417; loaded-pointer 19,241; …). Triaged 2,270 allocator-like sites into 102 clusters (75 counters excluded, 27 possible allocators, none bounded; 2,031 unresolved-global sites). Verified the SD `|0x40000000` software transform and the MPU cacheable/non-cacheable attribute split, but physical alias identity stays UNKNOWN/BLOCKED (SoC decode). Located DMA masters (NAND/SD/imaging/USB; NAND/SD destinations caller-supplied). Reconstructed the updater erase/program path (`0x94c958`/`0x94cb28`); verify/commit/A-B UNKNOWN. Candidate verdict NO CONFLICT IN ANALYZED PATHS across three subintervals, not SAFE. GO/NO-GO: NO-GO. 1,340 tests pass.

## Update 2026-11-11, milestone 17: sound effective-address closure

Static/emulator, no feature change. Built a sound 32-bit abstract-interpretation effective-address analyzer (modular intervals with wrap, known-bits-via-mask, conservative join, widening, candidate overlap over the full byte footprint of the half-open interval [0x4d0000,0x640000)), with an independent reference decoder cross-checking 11 adversarial host fixtures. Over 27,336 functions: 79,648 accesses PROVEN NO_OVERLAP, 0 definite OVERLAP, 1 MAY_OVERLAP (an over-wide byte-scan-loop pointer at 0x9b2560 — a sound imprecision artifact, investigated, not a real hit, correctly not cleared), 209,007 UNKNOWN. Corrected M16 category stats (register-arithmetic+indexed+argument = 77.4%, not 89%). Reconciled the allocator count as detection-heuristic noise (123-site window sensitivity). Candidate verdict NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO. 1,351 tests pass.

## Update 2026-11-12, milestone 18: interprocedural & points-to closure

Static/emulator, no feature change. Extended the M17 sound abstract interpreter interprocedurally: exact-return call summaries (5,720 functions) applied callsite-wise, and immutable-firmware pointer-table resolution (loads from constant read-only addresses). Audited M17 first: CORRECTED the "lower resolved count than M16" claim (79,648 > 68,065; different metrics) and PROVED the +1,688 population delta was PC-relative literal loads miscounted in M17's capped path. Corrected canonical population 286,968. Result: 80,577 NO_OVERLAP (+929 over M17 at equal CFG precision), 0 definite OVERLAP, 3 MAY_OVERLAP (over-wide join artifacts; 0x9B2560 preserved per no-allow-list rule), 206,388 UNKNOWN (81% loaded-pointers). An independent witness checker validated 500/500 NO_OVERLAP witnesses and rejected corrupt ones. Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO. 1,363 tests pass.

## Update 2026-11-12, milestone 19: sound mutable-memory points-to, write-set, function-cap lifting

Static/emulator, no feature change. Audited M18 at record level FIRST: the M16→M17 +1,688 delta = 1,263 PC-relative literal loads + 425 non-mem-operand forms (M18 had called all 1,688 PC-relative — imprecise, now corrected). Found and fixed a real soundness gap: M17/M18 skipped EVERY post-indexed memory access (`ldr r0,[r1],#4`, MEM operand first not last) — +1,388 accesses, true non-PC population 288,356. Result over the corrected population: 80,781 NO_OVERLAP (28.014%), 0 definite OVERLAP, 3 MAY_OVERLAP (all preserved — 0x9B2560, 0xBC860C, 0x10AA438; no allow-list), 207,572 UNKNOWN (LOADED_POINTER_TOP 168,183 = 81%). The +204 NO_OVERLAP is a population artifact, not claimed as precision. Stated honestly: the 81% loaded-pointer UNKNOWN cannot be driven to zero offline because DMA/interrupt/indirect writers keep mutable objects sound-UNKNOWN. 500/500 witnesses independently validated. Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO. 1,369 tests pass.

## Update 2026-11-12, milestone 20: independent memory-effect census and closed-world provenance audit

Static/emulator, no feature change. Built an encoding-level memory-effect oracle (reports/m20_tools/arm_memory_oracle.py) that classifies ARM memory effects from instruction ENCODING FIELDS, independent of Capstone's operand array (asserted by test). Audited M19 first: firmware verified, 1,369 baseline pass, M19 totals reproduced from machine records exactly. Differential census over all 3,474,915 executable words (accounting complete): BOTH_MEMORY_AGREE = 288,356 reproduces M19's population EXACTLY (recompute delta 0); WIDTH_DISAGREEMENT 0; M19_ONLY 0; M20_ONLY = 357,570 candidate-relevant memory instructions M19's census NEVER enumerated (block transfers POP/PUSH/LDM/STM = 127,424, coprocessor ~47k, LDRD/STRD 27k, signed, register-offset, plus ~104k data-as-code). Independent M20 candidate population = 645,926 (M19 288,356 relabeled "canonical enumerated population under M19 rules"). Effective-address over the reconciled census (605,099 analyzed of 645,926; 40,827 Capstone-undecodable carried UNKNOWN): 0 DEFINITE_OVERLAP, 3 MAY_OVERLAP (identical 0x9B2560/0xBC860C/0x10AA438, preserved, no allow-list), 86,070 NO_OVERLAP, 519,026 UNKNOWN. The prior "no definite overlap" survives the much larger, independently-enumerated census. Witness checker v2 (reconstructs from bytes + independent decode): 2,000/2,000 M20 + 500/500 M19 accepted, all corruptions rejected. Writer-provenance taxonomy: no mutable object reaches CLOSED_WORLD (DMA/interrupt OPEN); 86% loaded-pointer residual is sound uncertainty, not a bug. Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-12, milestone 21: expanded-census closure, effect accounting, FujiMod tracker

Static/emulator, no feature change. Finalized M20 first (1,406 passed; census reconciled at record level with conservation equations). M21 built an END-TO-END oracle-driven effect census (reports/m21_tools/effect_census.py) that enumerates every executable word with the independent decoder — Capstone-undecodable words kept as synthetic havoc markers, never dropped — closing the M20 Gate-G blind spot (the 40,827 Capstone-undecodable candidate words). Result over ALL 645,926 instruction sites / 4,966,142 one-to-many memory effects: 0 DEFINITE_OVERLAP, 3 MAY_OVERLAP (same three preserved, no allow-list), 86,059 NO_OVERLAP sites, 559,864 UNKNOWN sites. The 40,827 former blind-spot words classify 40,822 UNKNOWN + 5 proof-witnessed NO_OVERLAP, 0 definite/may. Witness checker v2: 2,000/2,000 M21 + 2,000/2,000 M20 + 500/500 M19 accepted, corruptions rejected. Built the mandatory FujiMod tracker DB (reports/m21-prov/fujimod_tracker.json): legacy-71 snapshot (0 VERIFIED_OFFLINE, 3 EMULATOR_ONLY, 24 NOT_IMPLEMENTED, 24 UNKNOWN, 19 BLOCKED_PHYSICAL, 1 N/A) + current snapshot (29 repo-local mods + reported upstream 115, labeled not-scraped). Feature roadmap: 0 verified-offline, realistic offline backlog prioritized (does NOT implement features). Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-12, milestone 22: effect-level census audit, memory safety, live FujiMod tracker

Static/emulator, no feature change. Reproduced baseline (firmware 8c84b29e…, 53,086,984 B; 1,420 M21 tests; Jake checkout unchanged). Built per-EFFECT census records (reports/m22_tools/effect_records.py) with conservation: over 645,926 sites / 4,966,142 effects, 0 DEFINITE_OVERLAP at EFFECT level, 3 MAY_OVERLAP (same), 88,544 NO_OVERLAP, 4,877,595 UNKNOWN; conservation holds (0 violations — Σ effect widths == site footprint; a VFP-double stride bug was caught here and fixed). Effect-level witness checker (reports/m22_tools/witness_checker_effect.py): 2,000/2,000 accepted, corruptions rejected. Record identity preserved: 645,926 = 605,099 + 40,827. FETCHED the live fujimod.com X100T 1.11 tracker (6/15 static, 4/18 emulator, Camera "Needs an owner", FujiMod "Not yet", SD "Not yet", 115 total) — provenance recorded as fetch-agent page extraction, not byte-verbatim. Tracker DB: legacy-71 + current-115-2026-11-12 snapshots preserved; 56 features classified 3 EMULATOR_ONLY / 53 NOT_IMPLEMENTED / 0 VERIFIED_OFFLINE. Feature matrix + offline roadmap built (no features implemented). Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-12, milestone 23: independent re-decode, memory-safety deepening, feature roadmap

Static/emulator, no feature change. Reproduced baseline (firmware verified, 1,433 M22 tests, Jake checkout unchanged). INDEPENDENT re-decode cross-check (reports/m23_tools/decoder_crosscheck.py): a comprehensive second Capstone memory detector vs the oracle over the whole corpus -> CAPSTONE_MEM_ONLY = 0 (oracle misses NO candidate-relevant memory form); BOTH_MEMORY 598,682 + ORACLE_ONLY 6,417 = 605,099 (reconciles). A real finding (38 PC-base VFP VLDM/VSTM) was investigated and resolved as correctly-excluded PC-based data-as-code. VFP double-word stride verified (8-byte elements stride by 8; conservation holds). 246,047 Capstone-undecodable words: 203,899 Thumb-decodable but NOT evidence of Thumb code (A32 surface). HEADLINE memory-safety result: of 94 candidate-range literals, 0 are loaded as pointers into the candidate (93 unaligned, 1 aligned untargeted) — mechanical upgrade of M14. Tracker legacy-71 vs current-115 diff: 28/56 features, 26 shared, 2 legacy-only, 30 upstream-new, both preserved. Feature roadmap: 10 trivially-emulator-only, 26 partial, 15 hardware-blocked, 5 other; no features implemented. Two analysis questions moved OFFLINE-CLOSED (decoder completeness; literals-not-pointers); no physical row changed. Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-12, milestone 24: ORACLE_ONLY audit, candidate data-flow proof, bounded points-to

Static/emulator, no feature change. Gate 0: firmware verified, no stray jobs, 1,440 reproduced, Jake unchanged. Gate 1: audited the 6,417 ORACLE_ONLY words — 92% carry non-AL condition codes (data-as-code); oracle reads coprocessor/block bytes (STC/LDC/LDM/STM) where Capstone reads register transfers; 0 definite. Gate 2 (headline): data-flow proof for the 94 candidate-range constants — 0 are loaded by any PC-relative load; the 4 movw/movt sites that CONSTRUCT candidate-range values are each a non-pointer use (2 cmp constants, 1 stored-as-data-then-overwritten, 1 ands mask) — no candidate pointer formed (traced, not alignment-only). Gate 3: effect split stable (645,926/4,966,142/0/3/88,544/4,877,595, conservation ok). Gate 4: 3 EMULATOR_ONLY features verified by existing passing emulator tests. Gate 5: bounded points-to resolves only immutable-firmware loads; mutable/DMA stay UNKNOWN/PHYSICAL-BLOCKED; NO unsound shrink. Gate 6: +6 robustness tests (negative + metamorphic). Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-16, milestone 25: upstream audit, corrected claims, census scope, host recipe editor

Static/emulator/host, no firmware or mod-source change. Gate 0: firmware and Jake's checkout verified; M24 baseline reproduced (1,446 passed); the M23 incident (M22 witness and summary files overwritten) was repaired by deterministic regeneration that matched the recorded M22 hashes byte for byte; the CLI that caused it now requires --out-dir. Gate 1: read-only GitHub audit — NO VERIFIED NEW X100T-SPECIFIC UPSTREAM IMPLEMENTATION FOUND, but fujimod published new X100T static facts (boot-patch units/resident space 0x1E000000, memory reservations, heap-based execution mechanism); all 11 upstream unit hashes match our decoder; upstream marks boot and overlays executable and resources2/3 non-executable. Gate 2: the 6,417 ORACLE_ONLY words are 3,742 register-only coprocessor transfers (oracle over-count), 2,358 PC-based block transfers with exact footprints (none hits the candidate) and 329 in upstream data units; M24's "data-as-code" framing withdrawn; oracle over-counts 21,130 census sites (conservative). Gate 3: M24's "no candidate pointer forms" downgraded — 160 constructions across all executable units, 0 dereferenced, 56 proven non-pointer intraprocedurally, 104 unresolved escapes; two M24 site values were wrong. Gate 4: M24 census unchanged and conserving; boot+overlay census added as a separate population (559,940 sites, 0 definite, 1 new MAY_OVERLAP at overlay4b 0x1D0E158, a literal-pool word). Gate 5: tracker with both snapshots verbatim, status and tractability separated, 10 evidence-backed checkpoint upgrades per snapshot. Gate 6: host-only recipe editor verified against the real card parser (31 tests). Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE. GO/NO-GO: NO-GO.

## Update 2026-11-16, milestone 26: consolidation, sound recount, interprocedural pointers, recipe recall

Static, emulator and host only. No firmware or mod-source change; the editor gained a warning.

- **Gate 0.** The M25 baseline is reproduced: 1,516 passed. Hashes and Jake's checkout are verified, and the effect_records CLI now refuses to overwrite.
- **Gate 1.** No new upstream X100T activity.
- **Gate 2.** Oracle v2 fixes the coprocessor over-count, unsound VFP offsets, generic LDC/STC footprints and PC-based blocks.
  - The shared M18–M25 transfer function was unsound in four ways: it ignored writeback, left stale load destinations, applied conditional writes unconditionally, and made an unstated AAPCS assumption. `transfer_v2` fixes these and states AAPCS. The first recount was invalidated.
  - Corrected recount: 0 DEFINITE and 0 MAY in both populations; all 4 former MAY sites are now UNKNOWN; 5,233 earlier NO_OVERLAP sites are withdrawn; every delta is attributed.
- **Gate 3.** Interprocedural candidate-pointer analysis: 77 proven non-pointer, 83 unresolved, 0 dereferenced. Six soundness defects in the new explorer were fixed, and each fix only withdrew proofs. `"A:\"` (0x10BB480) is UNRESOLVED.
- **Gate 4.** Editor-written recipes recall through C1–C7 in emulator boots and reproduce the hand-written references. Film and DR reach stock with an allowed ISO; without one, stock's menu rule refuses and the mod rolls back exactly. The editor warns about such recipes.
- **Gate 5.** 0 tracker status changes; 3 roadmap stubs.
- **Gate 6.** The 1,028 analyzer-derived UNKNOWN→NO_OVERLAP upgrades are held as PENDING_WITNESS.

GO/NO-GO: NO-GO.

## Update 2026-11-18, milestone 27: upstream reconciliation, menu ABI, independent witness check

- **Baseline** 1,606 passed.
- **Upstream audit** (read-only API, 12 PRs):
  - itsties' X100T emulator bring-up and catalog work and andywot's first physical sessions are all open, not merged.
  - There is no upstream X100T FujiMod feature, so our film, recipe and effects stack is unique.
- **Menu ABI** (draft a private upstream change), verified independently from instructions and at run time:
  - 182 roots, cursor `0xc8c0e0` of 0x1354 bytes, active +0x1350, children +0x20;
  - this agrees with our 44-byte node work from 2026-11-04.
- **Recipe system:** unchanged; four fresh boots match M26 exactly.
- **Independent witness checker:** 0 of 1,028 held sites promoted (301 corroborated under AAPCS); no overlap found.
  - It exposed a block-transfer direction defect in oracle v1/v2, fixed in oracle v3. A controlled run shows 0 census class changes.

GO/NO-GO: NO-GO.

## Update 2026-11-18, milestone 28: language-bank hazard, held-site audit, hide-films (card films), dial decoder

- **Baseline** 1,655 passed.
- **Hazard:** stock loads a NAND language bank into [0x600000, 0x640000), the top of the stated candidate (static table plus pure-stock emulator boot). The census could not see it.
- **SD host:** SDHCI at `0xfff50000`, correcting M15/M16.
- **Held sites:** 0 promoted; 184 of the 301 AAPCS sites cross only structurally audited callees.
- **Unresolved values:** 83, 0 dereferenced.
- **hide-films:** the card-film part implemented in the emulator mod (FujiMod `films.hidden`), 15 replay tests; tracker unchanged.
- **Command dial:** decoder descriptor and table located; physical sense unresolved.

GO/NO-GO: NO-GO.

## Update 2026-11-19, milestone 29: candidate narrowed, table-driven DMA modeled, hide-films EMULATOR_ONLY

- **Baseline** 1,694 passed.
- **Candidate** is [0x4D0000, 0x600000); [0x600000, 0x640000) is a stock-covered hazard (NAND language bank, DMA observed).
- **Census** on the narrowed interval: 0 definite / 0 possible. The table model covers all 35 languages, and none writes the candidate. 16 run-time NAND reads stay UNKNOWN.
- **Stock-only write watch:** 0 candidate writes.
- **Preservation trace:** 14.7 M comparisons, 0 violations; no promotion.
- **hide-films:** built-in films done; status EMULATOR_ONLY.
- **Dial:** half-cycle firmware semantics; emulator calibration OFFLINE-REQUIRED.
- **Upstream:** the X100T menu ABI is on the private upstream repository main, matching ours.

GO/NO-GO: NO-GO.

## Update 2026-11-19, milestone 30: flash reads modeled, register writers classified, HIDE FILMS page, recipe EXIF

- **Baseline** 1,727 passed.
- **NAND model:** 59 rows, 0 into the candidate, 14 UNKNOWN; font loader [0x6e0000, 0x840000).
- **Register writes:** 15 candidate-valued writes classified by writer (3 field-composed), all UNKNOWN.
- **Scenarios:** boot, photo, playback and bracket wrote 0 bytes to the candidate; movie refused by the emulator.
- **Values:** 46 in the candidate; 1 newly proven non-pointer (explored paths); 0x10BB480 UNSAFE_ESCAPE.
- **Features:** HIDE FILMS page model and recipe-EXIF host transform, tested end to end. Editor bug (lost `films.hidden`) fixed.

GO/NO-GO: NO-GO.

## Update 2026-11-19, milestone 31: flash ledger, register audit, edge scenarios, feature refinements

- 24-site flash ledger: 0 in the candidate, 11 RUNTIME_UNKNOWN; M30's 59 corrected to 64 rows; the language bank reloads on a language change.
- 15 register writes audited against FujiMod's models: all UNKNOWN.
- Edge photos (DR400; ISO 51,200 refused and rolled back; hidden film) wrote 0 bytes in the watched part of the candidate. Movie, eject, language and Wi-Fi are NOT-EXERCISED.
- Pointer: 1 bounded / 44 UNKNOWN / 1 UNSAFE_ESCAPE. ABI: 1,028 held, 0 promoted.
- Hide-films ID defect fixed; recipe-EXIF segment limit exact. Tracker: 0 status changes.
- Regression 1,824 passed. Reports: `X100T_M31_*.md` (8).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 32: whole-candidate watch, strict flash ledger, edge loaders, feature audit

- Stopped at Gate 2 (M31's F03 EXACT held only under AAPCS) and resumed on instruction. F03 → UNKNOWN (12 in all), F10 → bounded.
- Whole candidate watched in stock sessions: 0 writes through boot, menu, photo, playback, bracket, language change and restore, the wireless page and eject. Movie and WLAN are NOT-EXERCISED. DMA and CPU positive controls are caught.
- The candidate abuts run-time loads: F16 ends at 0x4D0000 and F19 starts at 0x640000.
- The DMA maps reach the whole candidate; the 15 register writes stay UNKNOWN. Values reproduced exactly.
- Recipe EXIF is metadata-only. A hidden film's output is unchanged. Hide-films picker defect found, not fixed. Tracker: 0 status changes.
- Regression 1,867 passed. Reports: `X100T_M32_*.md` (6).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 33: hide-films picker fix, upstream audit, card exchange format

- Picker defect reproduced (camera on hidden Sepia, picker opened on Velvia) and fixed in the emulator mod (`fx_film_rows_follow` after every recall). Verified for built-in and card films, first and last rows, switching back, all hidden, and a restart. JPEG output byte-identical.
- Upstream: itsties' X100T FujiMod port (a private upstream change draft) names no film or recipe mods; FujiMod #379 adds the MT5931 `capability_reply` our WLAN stage lacks. Our FujiMod pin is 1,288 commits behind.
- Exchange format `x100t-card-exchange-1` (prototype). Stock memory recheck: 0 candidate writes.
- Regression 1,910 passed. Reports: `X100T_M33_HANDOFF.md`, `X100T_M33_UPSTREAM_AUDIT.md`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 34: picker interaction, card-film recipes, section table, movie refusal

- Direct picks with a hidden current film behave; a hidden row lingers after a direct pick until the next recall (finding, not fixed). Fn and custom pickers: NOT-EXERCISED.
- The recipe editor writes card-film recipes under the mod naming rule. A host-only card through x100t-card-exchange-1 recalls completely, with an identical JPEG.
- 0x8A0000 is the static firmware section_table: F16 and F19 are BOUNDED_STATIC_TABLE under stated assumptions; UNKNOWN flash sites 12 -> 10. Zero margin at 0x4D0000 remains.
- Movie refusal labeled (warp 0x30/0x48 nonzero). Wi-Fi needs FujiMod #378 + #379, which are not in our pin: NOT-EXERCISED.
- Regression 1,952 passed. Reports: `X100T_M34_*.md` (8).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 35: Wi-Fi PR audit, direct-pick row fix, stock rechecks

- FujiMod #378 (Wi-Fi button = KEY_FUNCTION, row 61) and #379 (`capability_reply`) are verified as open. The isolated Wi-Fi spike was not built: our pin's MT5931 model has no capability-body support, which came from upstream main commits outside both PRs. Wi-Fi: NOT-EXERCISED.
- Hidden-film rows now follow every menu or popup close: a hidden film leaves the pickers as soon as the camera leaves it.
- Stock sessions: 0 candidate writes; the Wi-Fi key is refused by the stock transport. Movie refusal reconfirmed.
- Regression 1,971 passed. Reports: `X100T_M35_HANDOFF.md`, `X100T_M35_WIFI_AUDIT.md`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 36: Wi-Fi dependency chain, Fn and custom pickers, edited-slot fix, movie fields

- Wi-Fi: the MT5931 reply support is `4ccdaf0582` (in the PRs' base, 247 commits after our pin). No toolchain is available: BLOCKED. Wi-Fi: NOT-EXERCISED.
- Fn picker (Fn1 = KEY_FUNCTION3 assigned to FILM SIMULATION) and custom picker (C1 edit) exercised. Fixed: a hidden film stored in the edited slot now keeps its row.
- Card-film workflow, restart and EXIF regression pass. Movie warp fields mapped; NOT-EXERCISED. Section-table constant stores ruled out statically.
- Regression 1,995 passed. Reports: `X100T_M36_*.md` (7).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-21, milestone 37: custom picker save and restart, section-table stores, flash sites, movie refusals

- Custom picker: found stock's live-film and C1–C7 slot bytes. OK/Cancel on a hidden stored film keeps the slot; a change commits only at the save dialog; recall and restart keep it, including a hidden card film. New display defect (not fixed): the slot list shows a hidden stored film with the PROVIA icon.
- An emulator crash at power-off after a change-to-PROVIA flow, only with the mod loaded (inside protected FujiMod; not fixed).
- Section table: no constant or locally derived table-pointer store into it; 490,397 stores unbounded. Flash: 7 conditional, 1 observed outside, 2 UNKNOWN, 0 proven.
- Movie: the warp and scaler refusals are independent; NOT-EXERCISED. Wi-Fi: NOT-EXERCISED.
- Regression 2,039 passed. Reports: `X100T_M37_*.md` (8).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-21, milestone 38: custom-setting list icon fixed; power-off crash localized

- Icon: both slot lists took a hidden or missing stored film's icon from stock's lookup in the pruned picker rows, which falls back to row 0. The mod now gives each slot its stored film's own icon, or none when that film has no row. Rows, hiding, order and storage are unchanged.
- Power-off crash: still reproducible with the fix. It is deterministic and needs a hidden film, the saved change, the recall and the shot. The host faults at guest `0x92f980` (`mov r5, r0`) with no device deadline due. No evidence of mod corruption. Not fixed (protected native code).
- New: since 2026-11-21 ~02:00, power-offs end in a bus1 model refusal, with or without the mod; cause unidentified.
- Regression 2,073 passed. Reports: `X100T_M38_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-22, milestone 39: power-off refusal explained; host recipe library; FujiMod 0.2.0 parity

- The "universal" bus1 refusal came from launching runs without `fork_env.sh`. They loaded the workspace emulator, which has no model for bus1 device 0x0A, accessed at every auto power-off. On the project's fork emulator, stock and mod power-offs complete. No code was changed for this.
- The native crash still reproduces (both emulators, with the icon fix). It is independent of the refusal and not explained.
- The icon fix is re-verified on the fork. F11 is now CONDITIONAL_BOUND; F14 stays UNKNOWN. Section-table forward flow: 0 stores from 16 accessor calls (not a bound).
- New host recipe library (255 recipes, 7 favorites), with exact exchange-format round trips. The FujiMod 0.2.0 inventory has 56 features; none is documented for the X100T.
- Regression 2,137 passed. Reports: `X100T_M39_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 40: emulator identity enforced; upstream reconciled

- The approved fork is selected and verified by its complete SHA-256 in every project process (`x100t_dev` import, shims hook, pytest); a fresh shell runs it through `x100t-run.sh`. Stock and mod power-offs complete on it.
- The crash needs the saved change, the recall and the shot (not a hidden film); no mod corruption found; not fixed.
- Upstream (a private upstream change) has the X100T base, but its film, recipe and still-pass mods are blocked on locations this project has; the seven `lib/films` facts are prepared (not sent).
- Host: recipe browser and editor; original host grain.
- Regression 2,203 passed. Reports: `X100T_M40_*.md` (6).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 41: upstream film-library and still-pass contribution prepared

- Upstream's X100T `facts.json` already locates five of the seven M40 film facts at our addresses. What is new from us is:
  - the compatibility keys and rules (one shared consumer, `0x8a1dd4` ≈ X70 `0x8a22d0`);
  - the per-mode bracket layout (three slots; `target_libs` → `films/brackets-per-mode`);
  - all five still-pass fields (4896/3264/9888, RAF preview 1920, timer reload 30000).
- Mod blockers, a private upstream change route, a PR description and a message draft: `X100T_M41_UPSTREAM_CONTRIBUTION.md`. Nothing sent.
- Regression 2,217 passed, 0 failed, 0 skipped. Reports: `X100T_M41_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 42: native exceptions explained; shutdown crash fixed

- The 78–79 faulthandler "access violation" notices per regression are Unicorn's on-demand commits of its translated-code buffer (handled).
- The M38–M40 shutdown crash is the same commit at the end of the 128 MiB cache, where Unicorn's request runs past the reservation. It is fixed locally (`src/x100t_dev/code_buffer_commit.py`); the reproducer now completes its power-off.
- Film brackets: no change needed. Compatibility tables: 1 × 12, one rule (inputs 4, 6 → PROVIA); our installer is consistent.
- Added films change the captured JPEG's pixels and repeat exactly; all recorded captures are L 3:2.
- Regression 2,238 passed, 0 failed, 0 skipped. Reports: `X100T_M42_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 43: native grain in the camera JPEG; all image sizes

- The GRAIN menu (OFF/WEAK/STRONG, SMALL/LARGE) drives Taylor's grain on the still plane in the emulated camera. It changes the JPEG measurably and persists over power-off and recall.
- All nine IMAGE SIZE combinations were exercised: the still pass always sees the full 4896 × 3264 plane; crop and resize happen at encode.
- The code-buffer correction's gate now identifies Unicorn's allocation, not the faulting code (a C-runtime write had crashed S 3:2). Both shutdown variants complete.
- Reports: `X100T_M43_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 44: native halation and Color Chrome; reference chart

- Halation, Color Chrome and FX Blue (Taylor's engines, authorized by Bryce) change the emulated camera JPEG from the native rows, combine with grain, persist, recall and work at all nine sizes.
- RAW sensor samples are unaffected.
- A reference chart replaces the mostly black test scene.
- The effect menus overflow SHOOTING MENU 5 and misalign values, so the effects stay EMULATOR PARTIAL.
- Feature inventory: `reports/m44-prov/feature_inventory.generated.json`.
- Reports: `X100T_M44_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 45: menu architecture diagnosed; photographic reliability

- **Stock menus:** full (SHOOTING 35, SETUP 21); the tab registry and availability-driven visibility are found. Bryce chose a genuine sixth SHOOTING tab, which is the dedicated M46. The three M44 menu defects remain until then.
- **Chart route:** bounded by stock's descriptor, correct in RAW+JPEG, reproduces M44 exactly.
- **RAW+JPEG:** clean; RAW samples untouched.
- **Grain seed:** mixes stock's clock, so it varies across power-ons.
- **Halation:** flooding confirmed as engine design.
- **Films:** a camera-side reference scene with seven films.
- Reports: `X100T_M45_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-29, milestone 46: native menu architecture

- **Sixth SHOOTING tab:** registered in stock's tab registry (key `0xd7`, SHOOTING 3-5 availability); six-tab column with a tab-6 icon from stock artwork; nine tabs scroll in the eight slots.
- **FILM EFFECTS:** stock MOVIE SET-UP-style pages (GRAIN EFFECT, HALATION EFFECT, COLOR CHROME EFFECT, FX BLUE) with their own menu groups; SHOOTING 5 is stock again.
- **Values:** right-aligned from measured widths; current values on every page.
- **Photographic:** values set through the pages give a pixel-identical JPEG to M44's; cold boot restores them.
- **Inventory:** Color Chrome / FX Blue EMULATOR VERIFIED.
- Reports: `X100T_M46_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 47: advanced photographic effects

- **Halation SIZE** (REALISTIC, MEDIUM, LARGE) and **ULTRA**: original extensions of the engine's configuration; REALISTIC is pixel-identical to M45. Glow radius 245/333/426 px; ULTRA +25% with no new clipping.
- **CLARITY** +5..-5: an original approximation; broad local structure only, luma only; 0 is bit-identical to OFF.
- **Grain TEXTURE:** blocked (the manual lists no options). **Smooth skin:** undocumented.
- **Native pages:** HALATION EFFECT STRENGTH/COLOR/SIZE; FILM EFFECTS CLARITY; values right-aligned.
- **Verified:** nine IMAGE SIZEs; RAW+JPEG; C1-C7; cold boot; recipes. SHOOTING MENU RESET leaves effects alone.
- **Inventory:** EMULATOR VERIFIED 4 -> 8.
- Reports: `X100T_M47_*.md` (3).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 48: clarity performance and FILM EFFECTS RESET

- **Clarity:** the same arithmetic, restructured. The pass fell from 1,038 M to about 540 M emulated instructions (−48 %); every effect together fell from 1,660 M to 1,163 M. Every JPEG and RAF is byte-identical to M47.
- **FILM EFFECTS RESET:** a RESET row on the FILM EFFECTS page opens stock's confirmation (FILM EFFECTS RESET / RESET FILM EFFECTS OK?). OK returns the eight effects to OFF/defaults; CANCEL and BACK change nothing. The reset persists across restart; C1–C7 and stock SHOOTING MENU RESET are unchanged.
- **Blocked:**
  - native recipe EXIF (APP1 has 67 bytes of headroom; the buffer capacity is unverified);
  - extended NR (the emulator models no NR pixels).
- **Not implemented:** extended tone (no reference beyond ±2).
- **Inventory:** BLOCKED 14 -> 15 (NR), NOT IMPLEMENTED 33 -> 32.
- Reports: `X100T_M48_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 49: native recipe library

- **RECIPES** on SHOOTING MENU 6: stock's choice list of the card's `FUJIMOD/RECIPES` files (up to 32, by file name), with each name and its favorite slot. OK applies a recipe all or nothing; BACK changes nothing.
- **Applied shots** are pixel-identical to the same settings chosen by hand: stock, added, card and hidden films; every effect; RAW+JPEG (JPEG and CFA). They persist through restart.
- **Bad files** (malformed, truncated, wrong version, missing card film, unapplied keys) are left out and counted. Stock startup and menus are unaffected.
- **Not native:** create, edit, name, delete, favorite assignment, import, export. These stay host tools (the card is the exchange).
- **Recipe EXIF:** the camera builds the whole JPEG contiguously in DRAM, with APP2 straight after APP1; the buffer's capacity is unidentified, so it stays blocked.
- **Inventory:** Recipe browsing HOST ONLY -> EMULATOR PARTIAL.
- Reports: `X100T_M49_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 50: native recipe management

- **SAVE CURRENT SETTINGS** on SHOOTING MENU 6:
  - the live settings saved as RECnnnnn.JSN through stock's confirmation;
  - never replaces a file; read back and verified before it is listed;
  - defined outcomes for cancel, no card, full card, 32 recipes and power cuts.
- **FAVORITE RECIPES:** C1-C7 assign, replace and remove the last applied recipe; only SETTINGS.JSN's `recipes` member is rewritten; recall verified after a cold boot.
- **Card film 200 is correct.** The chart is written after film processing; on the camera-side scene, base-only card films equal their bases.
- **Capture EXIF:** header order found; APP1 fixed at 65,468 bytes; the destination's allocation is unknown, so it stays blocked.
- **Upstream:** reconciled; the same film tables. Our native save and favorites are independent.
- Reports: `X100T_M50_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 51: memory architecture and mod capacity

- **Exact budget:** the mod image, by section, object and symbol. M50's +24,448 bytes are explained (mostly the recipe save serializer and buffers).
- **−23,072 bytes:** the management sources are compiled for size. Image 322,500 → 299,428 bytes; headroom 5,180 → 28,252. Output, RAW, card files and pass cost are unchanged.
- **Layout checks:** `memory_layout.py` refuses overruns and overlaps at build and at install; every run reports its layout.
- **Upstream's `0x2488000` range:** untouched in every watched path; an opt-in emulator experiment moves 191 KB of per-pass state there with identical output. **UNKNOWN for hardware; not used by default.**
- **Architecture:** allocation classes, owners, lifetimes, growth rules; no loader.
- Reports: `X100T_M51_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 52: film simulation accuracy

- **Reference method:** film accuracy is measured on the camera-side scene (before film processing), never on the bounded chart.
- **Inventory:** 11 stock films, 9 added in the native picker, Neutral editor-only, 16 card slots; provenance and accuracy class for each.
- **Defect fixed:** the four X100VI ports (ETERNA, Bleach Bypass, Nostalgic Neg., REALA ACE) carried X100VI's toe and sensor correction and rendered lifted blacks. They are now carried relative to PROVIA.
- **Method evidence:** the same transfer reproduces X100T's own versions of the five films both bodies share, at mean ΔE76 2.3 against 7.6 for the old method (model), and 3.1–3.4 against 7.8–9.0 in the emulator.
- **Unchanged:** stock films pixel-identical; memory and pass cost unchanged; still approximations; no X100T calibration exists.
- Reports: `X100T_M52_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 53: recipe management and persistence

- **Restart discrepancy resolved:** the harness saved media before stock's power-off, the only point where stock persists the film. `--save-media` now powers off first; films persist.
- **DUPLICATE RECIPE and DELETE RECIPE** on SHOOTING 6, through stock's choice lists and confirmation:
  - duplicate: a byte-identical new `RECnnnnn.JSN`, verified;
  - delete: stock's delete request, verified; refused while a favorite references the recipe.
- **Naming:** stock's character sets found, but its entry screen was not reached; default names kept. Editing is not implemented. Recipe EXIF stays blocked.
- Reports: `X100T_M53_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 54: creative effects and menu reliability

- **SET-UP navigation:** M53's issue was our key sequence. The tab cursor reads 9-11 for SET-UP 1-3; all tabs reach. SET-UP 3 has EDIT FILE NAME (stock text entry), noted for later.
- **LIGHT LEAKS** (with EXPIRED, as FujiMod defines it): an original engine after halation, verified in the emulator through a test control.
  - OFF is identical; the RAF is unchanged.
  - Leaks sit in the saved window at every aspect; monochrome films get luminance only.
  - Not yet a native setting.
- **FILM BORDERS and DATE STAMP:** defined from FujiMod's documentation, not started.
- Reports: `X100T_M54_*.md` (4).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 55: native LIGHT LEAKS

- **LIGHT LEAKS is a camera feature:** SHOOTING MENU 6 > FILM EFFECTS > LIGHT LEAKS (LEAKS OFF/SUBTLE/STRONG, COLOR WARM/RED/RAINBOW, EXPIRED OFF/ON).
  - It is saved, recalled with C1-C7, written to and read from recipes with FujiMod's keys, and reset by FILM EFFECTS RESET.
  - It survives a restart, and native output equals the validated engine.
- **Settings architecture:** extended once (values 8-10) with every old file and recipe reading the defaults.
- **FILM BORDERS and DATE STAMP:** deferred.
- **Inventory:** LIGHT LEAKS is EMULATOR VERIFIED (9 / 7 / 3 / 15 / 31).
- Reports: `X100T_M55_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 56: native FILM BORDERS

- **FILM BORDERS is a camera feature:** SHOOTING MENU 6 > CREATIVE EFFECTS > FILM BORDERS (BORDERS, STYLE: 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120).
  - It draws in place in the saved window at every size; FujiMod's proportions; RAF unchanged.
  - Recipes, C1-C7, reset and restart all work.
- **DATE STAMP:** blocked by settings capacity (16 values per set).
- **Inventory:** FILM BORDERS is EMULATOR VERIFIED (10 / 7 / 3 / 15 / 30).
- Reports: `X100T_M56_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-03, milestone 57: settings format 3 and native DATE STAMP

- **Settings:** format 3 holds 32 values per set; M56 files, C1-C7, favorites and hidden films migrate with nothing lost. Damaged, truncated, missing and future files and power cuts are tested.
- **Memory:** 37,968 bytes of image headroom, by moving the halation tables into mod state (no algorithm changes; spill off).
- **DATE STAMP is a camera feature:** SHOOTING MENU 6 > CREATIVE EFFECTS > DATE STAMP (STAMP, STYLE, FORMAT, CORNER), drawn after borders from the camera's clock.
  - Recipes, C1-C7, reset and restart all work; RAW CFA unchanged.
- **NEGATIVE:** not implemented; requirements documented.
- **Inventory:** DATE STAMP is EMULATOR VERIFIED (11 / 7 / 3 / 15 / 29).
- Reports: `X100T_M57_*.md` (5).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
