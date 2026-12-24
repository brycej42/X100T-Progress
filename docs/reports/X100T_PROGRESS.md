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

## Update 2026-12-05, milestone 58: NEGATIVE and ULTRAFINE

- **NEGATIVE is a camera feature:** SHOOTING MENU 6 > CREATIVE EFFECTS > NEGATIVE (OFF/ON), its own control after FILM BORDERS. It records an unconverted color negative on an orange base for Negative Lab Pro or similar (an original model). Frames sit on the negative as on film; DATE STAMP stays readable.
  - Recipes, C1-C7, RESET and restart all work; OFF is unchanged from M57; RAW CFA unchanged.
- **RAW+JPEG fix:** a long effect pass could run twice in RAW+JPEG; it now runs once.
- **ULTRAFINE and ULTRAFINE+RAW** in stock IMAGE QUALITY: about 15 % larger than FINE, bounded by FINE's own capacity, global, survives power-off. Not lossless.
- **Framing guidelines, aspect ratios, surround view, desqueeze:** investigated, deferred (paths not established).
- **Inventory:** NEGATIVE and ULTRAFINE are EMULATOR VERIFIED (13 / 7 / 3 / 15 / 27).
- Reports: `X100T_M58_*.md` (8).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-05, milestone 59: emulator qualification

- **Newer FujiMod emulator:** built separately and opt-in, but it cannot start an X100T yet (an upstream data and type gap). Recommendation C: blocked. The approved emulator stays.
- **Blockers rechecked with stock firmware:**
  - RAW-card restart fails in the emulator's card model even without the mod;
  - movie is refused at the scaler as before;
  - CL burst saves nothing;
  - Wi-Fi, focus and OVF are still not modeled.
- **Framing guides:** selection traced; stock's grid is not drawn in the emulator's REC view, so no new guide was added.
- **Inventory:** unchanged (13 / 7 / 3 / 15 / 27).
- Reports: `X100T_M59_*.md` (6).

**NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-05, milestone 60: experimental emulator repair and RAW card capacity

- **Newer FujiMod emulator:** with eleven recorded local corrections (memory-decoder choice, sensor clock, observation facts, startup inputs, lens positions), stock X100T 1.11 boots to REC, shoots a JPEG, plays it back, powers off and cold-boots with the file kept. Its menu keys need the camera's configuration data, so menus, RAW and framing cannot be reached there yet. Recommendation B: opt-in only.
- **RAW card:** the "restart failure" was the test card's 40 MiB host storage budget. With a justified 160 MiB budget, stock and the mod both take several RAW+JPEG shots, restart and keep every file byte for byte.
- **Upstream:** FujiMod PR a private upstream change agrees with our corrections; a private upstream change/#2674/#2100 reviewed; their results stay upstream reported.
- **Inventory:** unchanged (13 / 7 / 3 / 15 / 27).
- Reports: `X100T_M60_*.md` (7).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-05, milestone 61: upstream integration ledger, stock keyboard and key calibration

- **Integration ledger:** every inventory feature and the community candidates now have one record covering source, revision, license, permission, availability, approach (A–F) and status (78 records). Only public FujiMod is redistributable; Jake's and Taylor's code is local use only; Ties' and tho160's X100T ports are permission unknown and not available here.
- **Stock keyboard:** the X100T's own keyboard engine is mapped and driven natively (WIRELESS NAME, EDIT FILE NAME): typing, SET, BACK and reentry with the saved name all work. It only runs inside the wireless screens, so it cannot yet be opened from a recipe row.
- **Recipe naming, RENAME RECIPE, C1–C7 names:** designed (length and character policy, failure-safe rename, name storage), not built. No unfinished control was added.
- **Experimental menu keys:** the X100T keeps its key calibration at address 0, so the newer emulator wrongly treats it as missing. The fix is recorded, not applied.
- **Inventory:** unchanged (13 / 7 / 3 / 15 / 27).
- Reports: `X100T_M61_*.md` (9) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-05, milestone 62: experimental keys repaired and stock RAW CONVERSION

- **Experimental keys:** M61's diagnosis contained a hex error. With the X100T's real configuration pointer added to the newer emulator's catalog, every stock key works there through the camera's own calibration: menus, the selector, Q, the shutter, playback, the dial and power. Nothing was invented or bypassed.
- **RAW CONVERSION (stock):** in the newer emulator, a RAW+JPEG shot converted with Velvia produced a new JPEG tagged Velvia, and the RAW was kept. The approved emulator refuses this screen. Our added films need the mod in the newer emulator, which cannot load it yet.
- **Keyboard and naming:** the stock keyboard can only be opened in a way that stores into the wireless and file-name settings. RENAME RECIPE, naming at save and C1–C7 names therefore stay blocked.
- **WB SHIFT, MONOCHROMATIC COLOR:** not reached. The monochrome registers are entries of a generic register table. GRAIN TEXTURE already exists as our grain size, so no duplicate was added.
- **Inventory:** unchanged (13 / 7 / 3 / 15 / 27).
- Reports: `X100T_M62_*.md` (8) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (regenerated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-05, milestone 63: the mod runs in the newer emulator

- **Mod in the newer emulator:** the existing mod now loads into the newer FujiMod emulator, unchanged and checked byte for byte against what the approved installer does.
  - Its native menus appear there, in English.
  - GRAIN set from the native menu changes the photo; with effects off the photo is identical to stock.
  - Settings survive a power-off and cold boot. RAW+JPEG works. The added films appear in the film picker and shoot.
- **Intermittent crash:** found to be the same emulator translation-cache defect our approved runtime correction already handles. With that correction the long runs complete.
- **WB SHIFT:** works with an added film (CLASSIC NEG) as with PROVIA, measured on a bright neutral scene. On ACROS it stays exactly black and white.
- **RAW CONVERSION:** still shows only the eleven stock films, even with the mod. Where it gets its list is not found yet.
- **MONOCHROMATIC COLOR:** controls established from the FujiMod manual (WARM-COOL, MAGENTA-GREEN, ±9); a design is recorded, nothing built.
- **GRAIN TEXTURE:** the manual does not say what it does, so nothing was added.
- **Inventory:** unchanged (13 / 7 / 3 / 15 / 27). The new results are experimental-emulator evidence.
- Reports: `X100T_M63_*.md` (8).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Update 2026-12-06, milestone 64: MONOCHROMATIC COLOR, UPDATE RECIPE, WB SHIFT across films

- **MONOCHROMATIC COLOR (new, native):** SHOOTING MENU 6 > CREATIVE EFFECTS > MONOCHROMATIC COLOR, a page with WARM-COOL and MAGENTA-GREEN, −9 to +9.
  - Tones MONOCHROME, its filters and the ACROS films; the brightness of the picture is untouched.
  - Saved in settings, C1–C7 and recipes (`monochromatic_color`). Survives power-off.
  - Built from Taylor Chapman's tone effects, adapted locally.
  - 95 of 95 emulator checks.
- **UPDATE RECIPE (new, native):** SHOOTING MENU 6, after DELETE RECIPE. It rewrites a chosen recipe with the current settings and keeps its file and its name.
  - The original is backed up on the card and checked before the file is replaced. Favorites follow.
  - 14 of 14 emulator checks. A card write failure cannot be produced in the emulator, so that path is checked in the source only.
- **WB SHIFT:** works in the right direction on all nine color films tested: PROVIA, ASTIA, CLASSIC CHROME, ETERNA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE and a card film.
  - On ACROS it changes brightness like a color filter and stays black and white.
  - Measured on a color scene; 65 of 65 checks; no code change needed.
- **RAW CONVERSION:** still the eleven stock films. No stored copy of that list exists, so the picker builds it while running.
- **Framing guidelines:** stock GRID 9, GRID 24 and HD FRAMING can be chosen and are kept, in the newer emulator. The grid on the live view was not seen yet. GOLDEN RATIO is not added.
- **Inventory:** 14 / 7 / 3 / 15 / 26 (MONOCHROMATIC COLOR now emulator verified).
- Reports: `X100T_M64_*.md` (8) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (regenerated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Update 2026-12-06, milestone 65: RAW CONVERSION films, MONOCHROMATIC COLOR availability, room to grow

- **RAW CONVERSION (new films):** the RAW CONVERSION film picker now lists nine added films after SEPIA: ETERNA/CINEMA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE, ACROS, ACROS+Ye, ACROS+R and ACROS+G (keys 11-19).
  - Converting a RAW with one of them gives exactly the picture the camera takes with that film.
  - AS SHOT keeps the added film the RAW was shot with.
  - The RAW file is never changed. Cancel, BACK and a power cycle behave as stock.
  - 21 of 21 checks, in the newer emulator only; the approved emulator cannot open that screen.
- **MONOCHROMATIC COLOR:** the row is grayed out and skipped unless MONOCHROME, ACROS or one of their filters is chosen. Its values are kept for when a black-and-white film is chosen again. 33 of 33 checks.
- **Room to grow:** the menus can now hold 128 setting IDs (95 free), 13 menu pages (5 free) and 64 row icons. A test-only build used every new page, the last IDs and 21 icons through the camera's own keys. 17 of 17 checks.
- **UPDATE RECIPE:** with card write errors injected while the recipe is replaced, the camera retries; up to 8 errors, the update still completes and is verified. 11 of 11 checks. The recovery paths after more errors could not be reached in either emulator.
- **Framing guidelines:** the stored choice is never read in live view; the camera signals a change through an event whose receiver is not found yet. GOLDEN RATIO is not added.
- **Memory:** +800 bytes of code (303,500 of 327,680); no new image buffer.
- **Inventory:** 14 / 8 / 3 / 15 / 25 (RAW CONVERSION additions now emulator partial).
- Reports: `X100T_M65_*.md` (8) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (4 records updated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Update 2026-12-06, milestone 66: card films, WB SHIFT and effects in RAW CONVERSION; SETTING CONTROL

- **RAW CONVERSION, card films:** films loaded from the card (FUJIMOD/FILMS) now follow the twenty built-in films in the RAW CONVERSION film picker.
  - AS SHOT of a picture taken with a card film develops that film instead of falling back to PROVIA without saying so.
  - Each result is exactly the picture the camera takes with that film. 7 of 7 checks.
- **RAW CONVERSION, WB SHIFT:** the shift moves the colors the way the grid says on stock and added films. ACROS stays black and white. The picture's metadata records the shift. 24 of 24 checks.
- **RAW CONVERSION, effects:** a conversion now gets the mod's current effects once: grain, Color Chrome, halation, clarity, light leaks, film borders, NEGATIVE, and MONOCHROMATIC COLOR when converting to a black-and-white film.
  - DATE STAMP is left off, since its time would be the conversion's.
  - Large 3:2 conversions only. 4 of 4 checks: grain, MONOCHROMATIC COLOR, DATE STAMP left off, everything off. The other effects run in the same pass but were not checked one by one in a conversion.
  - All RAW CONVERSION work is checked in the newer emulator only.
- **SETTING CONTROL** (CREATIVE EFFECTS > SETTING CONTROL): each effect group can be set to GLOBAL.
  - A GLOBAL effect keeps its current value when C1–C7 is recalled or a recipe applied, and saving or updating doesn't overwrite it there.
  - FROM CUSTOM SETTING (the default) works as before. 9 of 9 checks.
- **Not added:** extra tone half steps, extra noise reduction modes, SMOOTH SKIN, UNSELECT, COMPARE WITH CURRENT. The camera's own behavior for them isn't established yet. AUTO-UPDATE waits for a current-recipe setting.
- **Framing guidelines:** the "event" found in M65 is the camera's settings dispatcher, and it ignores the guideline setting. The live-view reader is still to be found. GOLDEN RATIO is not added.
- **Memory:** +1,164 bytes (304,664 of 327,680); no new image buffer. M64's report overstated one memory figure by 1,024 bytes; nothing was lost.
- **Tests:** 3,369 passed, nothing changed by the run.
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged.
- **Reports:** `X100T_M66_*.md` (9) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (9 records updated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Update 2026-12-07, milestone 67: RAW conversion sizes and effects, card film identity, UNSELECT and COMPARE WITH CURRENT

- **UNSELECT RECIPE** (CREATIVE EFFECTS, after CREATIVE EFFECTS' row): the camera now remembers which recipe it last applied, for this session.
  - UNSELECT on that recipe forgets it. On any other recipe, or with none selected, it says so and does nothing.
  - Deleting the file, recalling C1–C7, changing cards or turning the camera off also forgets it. Changing a setting by hand does not.
  - 7 of 7 checks.
- **COMPARE WITH CURRENT:** pick a recipe to see how the current settings differ from it, for example "3 DIFFERENT / GRAIN, CHROME, CLARITY".
  - Settings set to GLOBAL are counted apart, because applying the recipe would not change them.
  - Nothing is changed. 5 of 5 checks.
- **RAW CONVERSION sizes:** the camera always converts to Large 3:2, whatever size the RAW was shot at, so the mod's effects cover every conversion. 9 of 9 sizes checked.
- **RAW CONVERSION effects, one at a time:**
  - grain, light leaks and film borders are applied; the film border's frame number is the new file's;
  - DATE STAMP stays off by design;
  - halation and clarity are **not** applied in a conversion yet;
  - Color Chrome and FX Blue could not be shown on the test picture;
  - expired light leaks, NEGATIVE, MONOCHROMATIC COLOR and everything combined took longer than the emulated camera stayed on.
- **Card films in RAW CONVERSION:** the RAW records the card slot, not the film. If the film in that slot is replaced, the new film is used. If the slot is emptied, PROVIA is used, and the camera only shows this if you open FILM SIMULATION. That is still open.
- **SHAPE AND ASPECT:** investigated, not added. How the camera crops its sizes is now known, but what a new shape would need (file sizes, previews, playback) is not.
- **Memory:** +1,504 bytes (306,168 of 327,680); no new image buffer.
- **Tests:** 3,375 passed, nothing changed by the run.
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged.
- **Reports:** `X100T_M67_*.md` (9) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (5 records updated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 68 (2026-12-07): RAW development completed, stock shooting controls verified

- **RAW CONVERSION completes every effect it can:**
  - M67's "camera powered off before the picture was saved" was a test-harness mistake: the STORE press came too early and was lost, and the camera's 2-minute auto power-off followed.
  - With that fixed, expired light leaks, NEGATIVE (applied exactly once), MONOCHROMATIC COLOR and everything combined are all saved.
  - Color Chrome and FX Blue are now shown working on a real test scene: saturated colors deepen, and FX Blue acts only on blues; grays are untouched.
- **Halation and clarity in RAW CONVERSION:** blocked, honestly. The camera keeps no spare memory during a conversion (its only slot holds the output), and the mod does not borrow unverified memory.
- **Missing card film:** the camera develops PROVIA and labels it PROVIA. A visible warning is not added yet: no safe way to show one has been found.
- **Shooting controls (the camera's own, now checked end to end in the emulator):** ISO 100–4000, Auto ISO in manual, Program / Aperture / Shutter / Manual, exposure compensation, ND filter, highlight tone, manual-focus ring and VIEW MODE.
- **Emulator limits found:** test shots get a uniform gray scene, and shutter speeds above 1/500 render wrongly.
- **Memory:** unchanged (306,168 of 327,680); 84 setting IDs, 56 persistent bytes and 4 page groups free.
- **Tests:** 3,375 passed, nothing changed by the run.
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged.
- **Reports:** `X100T_M68_*.md` (10) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md` (3 records updated).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 69 (2026-12-07): wireless menus and module, a real scene at the sensor, sealed history

- **Seal integrity:** M67's "8 changed files" were not tampering. Seals M19 to M68 stored only hashes of files that later milestones kept editing, so checking an old seal against today's files reports drift. All 8 M67 originals were recovered and verified; from M69 on a seal also archives the files' bytes and verifies on its own.
- **Wi-Fi in the emulator:** both native wireless menus load and configure the Wi-Fi module (136,640 bytes of module firmware, every command accepted), with or without the mod. Phone pairing and PC AUTO SAVE stop before connecting: the emulator has no phone, no access-point mode, and its access point cannot be given to the X100T boot yet.
- **Test shots now see a real scene:** a chart fed to the sensor before readout comes out in the JPEG (correlation 0.76), stock and mod alike.
- **Fast shutter speeds:** 1/1000 and 1/2000 still come out too bright. The cause is now located in the emulator's leaf-shutter timing (a negative interval wraps to a long exposure); 1/15 to 1/500 are valid.
- **Fn / Q:** Fn1 (movie by default), the Q menu and its editor work in stock. No mod shortcut was added. The eye sensor cannot be simulated until the emulator wires its proximity model.
- **Storage:** date folders need X100T hooks not yet identified; nothing was added. No AUTO-UPDATE; recipe-restore error paths still not exercised.
- **Memory:** unchanged (306,168 of 327,680).
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged. No camera.

## Milestone 70 (2026-12-07): stock tone and noise reduction measured at the sensor, films rechecked

- **Test scenes:** six original test scenes (tone ramps, color patches, edges, noise, skin, a composed outdoor scene, a flat field) now enter the emulated camera at the sensor. Results are repeatable to the byte.
- **Highlight and shadow tone:** the camera's own −2..+2 settings are measured at every value. They are traced to the exact hardware words they change: a ten-word gain table in the still processor, recorded for all ten values.
- **Half steps (−1.5, −0.5, +0.5, +1.5):** not added. FujiMod's definition of them is not documented anywhere we could read, and the camera's own steps are uneven, so any half step would be guesswork.
- **Noise reduction:** the X100T's image processor has the same noise-reduction controls FujiMod's named modes use, at the same addresses, and the camera's NR setting scales them as documented. The emulator does not simulate noise-reduction pixels (−2 and +2 give identical pictures). So no named mode was added; one could not be checked.
- **Smooth skin, grain texture:** not added (no definition, no permitted source).
- **Films:** all 12 rechecked on new scenes. Stock films are unchanged with the mod loaded, REALA ACE's tone equals PROVIA's, ACROS is fully neutral. No film table changed.
- **Shutter:** linear RAW data shows the emulator's exposure also folds over at 1/30, not only at 1/1000 and faster. Usable range: 1/60 to 1/500.
- **Memory:** unchanged (306,168 of 327,680).
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged.
- Historical limitation (carried): seals m19-end to m68-end were hash-only; 952 entries drifted, 389 were recovered and verified, **563 remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 71 (2026-12-07): the camera's tone pipeline traced to its source; cross-body library indexed

- **Where tone comes from:** traced end to end. The camera's highlight and shadow settings pick one entry from a
  built-in table of 22 gain values, and a single copy routine writes it to the image processor when the picture is
  taken. Changing the setting in the menu writes nothing to the processor; HIGHLIGHT +2 changes only 6 of the
  processor's 1,008 words.
- **Half steps:** the camera already contains a routine that mixes two table entries value by value. M71 defines −1.5,
  −0.5, +0.5 and +1.5 as that mix at the halfway point. This is our own approximation, not FujiMod's definition. On every
  table value it stays inside the hardware's range, between its neighbors and in order. It is not built into the menus
  yet, so no picture has been taken with it.
- **Noise reduction:** the camera's code that writes it is found. The emulator stores the noise-reduction settings but
  does not apply them to pixels, so no named mode was added.
- **Other cameras:** 19 research assets indexed across 13 EXR II bodies. Only the X100T and X70 have firmware bytes
  here. Matching found the X70's versions of the copy routine and the tone encoder.
- **Aspect ratio, keyboard:** not added. The X70's crop method is recorded for reference; the X100T's equivalent hook
  points and a usable text-entry screen are still not found.
- **Memory:** measured; nothing changed (306,168 of 327,680). The only real saving found is 152 bytes.
- **Inventory:** 14 / 8 / 3 / 15 / 25, unchanged.
- Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 72 (2026-12-08): half-step highlight and shadow built and photographed in the emulator

- **Half steps (−1.5, −0.5, +0.5, +1.5):** built. The menus offer them for HIGHLIGHT and SHADOW, Q shows them,
  recipes and custom settings keep them, RESET clears them. Old settings and recipes read exactly as before.
- **Pictures:** taken in the emulated camera with its own processing. Whole steps are identical to an unmodified
  camera. Every half step lands between its two neighbors, for PROVIA, Velvia, CLASSIC CHROME and ACROS. RAW data is
  unchanged.
- **Mistakes found and fixed:** an early build left Velvia at +1 while the menu said +1.5, and a later one left a few
  small table lookups at the whole step. Both are fixed and kept on record.
- **RAW CONVERSION:** develops a file at the whole step its metadata records, since no field can record a half step.
- **Noise reduction:** no named modes added (still not checkable in the emulator).
- **Continuous shooting:** works in the experimental emulator; the first point where it differs from a single shot
  is found.
- **Memory:** 308,156 of 327,680 bytes. A 128-byte saving was measured but not adopted.
- **Inventory:** 14 / 9 / 3 / 15 / 24 (half steps moved from not implemented to emulator partial).
- Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 74 (2026-12-10): persistence, custom slots and film bracketing photographed

- **The M73 RAW difference is explained.** Plan-c and plan-d photograph the same scene the same way. In autofocus the lens is still moving when the picture is taken, so a small timing difference changed the focus. With manual focus the RAW files are byte-identical.
- **Half steps survive turning the camera off and on.** The camera's own shutdown saves them, and pictures afterwards match pictures taken without the restart. Changing the value afterwards works normally.
- **Custom slots C1–C7 keep half steps.** CUSTOM 2 saved at +1.5 shows +1.5 on its page, and recalling it gives the same picture as setting +1.5 by hand, also after a restart.
- **FILM SIMULATION bracketing works with every film in the menu: all 20.** One press gives three pictures, each identical to a single shot of that film, also with half-step tone and Color Chrome, and after a restart. The emulator needed a declared face-detection answer for this. Its timing comes from another camera.
- **Continuous shooting works** (one held press, about 3 frames per second in the emulator). Half-step tone is in every frame, but the mod's effects such as Color Chrome are skipped in continuous frames, as designed. This is now photographed and recorded as a limitation.
- **Not built:** grain bracketing (no defined meaning) and fractional RAW CONVERSION (its menu rows are not traced).
- **Memory:** unchanged, 308,284 of 327,680 bytes.
- **Inventory:** 16 verified, 7 partial, 3 host only, 15 blocked, 24 not implemented.
- Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 79 (2026-12-15): power state explained, native VIGNETTE, playback geometry located

- **B-20 closed:** it is stock AUTO POWER OFF, reproduced on pure stock and moved by the native setting (2 MIN about 102 s, 5 MIN about 282 s, OFF none in more than 1,200 s). It is a legitimate shutdown and was not suppressed (X100T_M79_B20_POWER_STATE.md).
- **VIGNETTE native:** OFF/WEAK/MEDIUM/STRONG as the last row of CREATIVE EFFECTS, with the dithered engine.
  - Every grade, reset, C1, recipes and cold boot were verified in the emulator.
  - Corner falloff on flat gray: 0.32, 0.63 and 0.94 EV.
  - OFF output is pixel-identical to before (X100T_M79_NATIVE_VIGNETTE.md).
- **Playback (a private upstream change):** stock classifies by the decoded JPEG size against a 61-row table that lacks the added sizes. That is why RAW is missing and RAW CONVERSION, RESIZE and CROP are refused. Not corrected yet (X100T_M79_PLAYBACK_GEOMETRY.md).
- **Emulator candidate 9:** FujiMod main unpatched, opt-in. B-19 is fixed upstream. Upstream's X100T PC AUTO SAVE test retrieves a photo on its tree.
- **Deferred:** SMOOTH SKIN, fractional RAW CONVERSION and the smartphone workflow.
- **Memory:** 311,828 of 327,680 bytes (+256).
- Historical limitation (carried): **563 entries remain unrecovered and are not verified**.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 80 (2026-12-15): native playback identity, build 9 runner and memory map

- **Playback table corrected:** M79's 61-row table (0x1390bc0) is the wireless/print classifier. Playback walks the allowed-pairs table 0x1e947b4 in overlay 4b, where no added size is listed, M 4:3 included (X100T_M80_PLAYBACK_SIZE_TABLE.md).
- **Native playback, opt-in (`X100T_PLAYBACK=1`):** adapted from a private upstream change (Christopher Rudmin).
  - All 18 added sizes show the RAW and size icons, and RAW CONVERSION is enabled.
  - A 65:24 RAF develops as a full 3:2 frame, identical on builds 4 and 9.
  - RESIZE of an added size stalls (B-21), so the default build plays back as M79 did (X100T_M80_NATIVE_PLAYBACK.md).
- **RAF:** 10 records at every aspect. The added aspects carry stock 3:2 RAFData, and the RAF is kept stock. No desktop or Lightroom claim (X100T_M80_RAF_COMPATIBILITY.md).
- **Build 9 runner:** a supervisor runs every experimental job as an isolated child with an external watchdog and records AUTO POWER OFF in its manifest.
  - After stock AUTO POWER OFF the runner blocks in the native `Board.screenshot` (B-22).
  - The mod installs and photographs identically on builds 9 and 4 (X100T_M80_BUILD9_RUNNER.md, X100T_M80_BUILD9_MOD_QUALIFICATION.md).
- **Wireless:**
  - PC AUTO SAVE cannot run in our runner: build 9 does not expose the virtual PC to Python (B-23).
  - The smartphone path is unexercised.
- **Memory:**
  - Heap break 0xdf9000–0xe1b000 across boot, menu, shot, playback and RESIZE.
  - The shot's lease is 2,466,592 B; effect scratch takes ≤ 514,696 B of it.
  - RAW CONVERSION has no lease (X100T_M80_RUNTIME_MEMORY.md).
- **Image:** 313,204 of 327,680 bytes (+1,376). Nothing relocated (X100T_M80_FOOTPRINT.md).
- **Deferred:** SMOOTH SKIN, the Chrome table relocation, fractional RAW CONVERSION, native framing and storage.
- **Inventory:** unchanged (65 entries; no class change).
- Historical limitation (carried): **563 entries remain unrecovered and are not verified**.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 81 (2026-12-16): native RESIZE, RAF geometry, power state, PC AUTO SAVE and SMOOTH SKIN

- **RESIZE (B-21 resolved, opt-in hooks):** the stall was the JPEG encoder halting (`0x1cb6b2c`, `b .`) on a size its table at 0x1cbbe20 does not list. The hook `x100t_playback_encode_index` answers the 18 added sizes with their stock frame's index. All six L ratios and M 65:24 now resize at their aspect, with no shift (X100T_M81_NATIVE_RESIZE.md).
- **CROP:** a centered three-step zoom at L 3:2 and L 65:24 writes a valid 3:2 file (X100T_M81_NATIVE_CROP.md).
- **RAF geometry (PARTIAL):**
  - RAFData mapped: the JPEG size is at +0x1388.
  - The opt-in letterbox rewrite (`X100T_RAF_GEOMETRY=1`) writes wide aspects as stock 16:9 does.
  - Emulator RAW CONVERSION develops 4896×3264 even for stock 16:9 (B-25) (X100T_M81_RAF_GEOMETRY.md).
- **Default activation:** playback hooks stay opt-in (X100T_M81_PLAYBACK_ACTIVATION.md).
- **Build 10 (B-22 resolved):** the session power state is exposed, and the runner checks it before every screenshot. AUTO POWER OFF, switch OFF/ON and wake end cleanly (X100T_M81_POWER_STATE_BINDING.md).
- **Wireless:**
  - B-23 corrected: the nested `access_point.pc` already gives a virtual PC.
  - PC AUTO SAVE transferred six genuine X100T files byte for byte (X100T_M81_PC_AUTO_SAVE.md).
  - Smartphone blocked at MT5931 P2P device mode (B-24).
- **Memory:** the in-pass high-water mark is 503,168 B of the 2,466,592 B shot lease (X100T_M81_PIPELINE_MEMORY.md).
- **SMOOTH SKIN (development only):** upstream's engine runs unchanged on one core and tracks the model (X100T_M81_SMOOTH_SKIN.md).
- **Capacity:**
  - The Chrome tables stay, because RAW CONVERSION needs them.
  - Thumb-2 would save 14,978 B; measured, not applied.
  - The image is 314,604 of 327,680 bytes (+1,400 inactive) (X100T_M81_CHROME_TABLE_OPTIMIZATION.md).
- **VIGNETTE:** FILM SIMULATION BKT verified; it is skipped in RAW CONVERSION by design (X100T_M81_VIGNETTE.md).
- **Inventory:** unchanged (65 entries; no class change). Blockers: B-21 and B-22 resolved, B-23 corrected, B-24 and B-25 added.
- Historical limitation (carried): **563 entries remain unrecovered and are not verified**.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 82 (2026-12-16): stock RAW behavior, playback qualification, Thumb-2, native SMOOTH SKIN

- **Stock RAW CONVERSION (B-25 resolved, class A):** unmodified stock 1.11 develops L/M/S 3:2, 16:9 and 1:1 FINE+RAW originals to L 3:2 4896×3264. The pixels are identical across Q, REFLECT and a changed current size. The RAF's crop is recorded and ignored (X100T_M82_STOCK_RAW_BEHAVIOR.md).
- **Playback (opt-in hooks):**
  - CROP completes from all 18 added sizes.
  - ERASE and a mixed card behave.
  - Stock opens no CROP for added sizes.
  - Hooks stay opt-in: cold boot and PROTECT with hooks are unexercised (X100T_M82_PLAYBACK_ACTIVATION.md).
- **Thumb-2 (opt-in, `X100T_THUMB`):**
  - The four files save 14,144 B (image 306,268 B against 320,412 B ARM).
  - Interworking is audited: 15 verified thunks, 0 defects.
  - Functional replay agrees on 19 of 21 sources; the other two fail identically in both states. JPEG pixels and card files are identical, and every difference is timing or layout.
  - Default stays ARM (X100T_M82_THUMB2_OPTIMIZATION.md, X100T_M82_INTERWORKING_AUDIT.md).
- **SMOOTH SKIN (native):**
  - A CREATIVE EFFECTS row (OFF/WEAK/STRONG), stored as value 23 in format 3, with no new record.
  - Supported by RESET, C1–C7, the recipe key `smooth_skin` and COMPARE.
  - Natively chosen levels reproduce M81's pixels.
  - RAW CONVERSION reports status 6 with no lease (X100T_M82_SMOOTH_SKIN.md).
- **Upstream a private upstream change:**
  - 84 setters verified by trace string; our 11 overrides agree.
  - PROVIA icon and WB index defects do not apply (X100T_M82_SETTER_AUDIT.md, X100T_M82_UPSTREAM_3833_RECONCILIATION.md).
- **Stack:** the still pass is bounded at 1,568 B (ARM and Thumb). The SMOOTH SKIN stage is 732 B (X100T_M82_STACK_MEASUREMENTS.md).
- **Chrome:** M68's RAW CONVERSION workflows are pixel-identical; the 50,372 B tables are kept (X100T_M82_CHROME_MEMORY.md).
- **VIGNETTE recipes:** apply, save, COMPARE and C3 verified. A partial recipe is not listed natively (B-26, since M79) (X100T_M82_VIGNETTE_RECIPES.md).
- **Image:** 320,412 of 327,680 bytes (+5,808 against M81's default: native SMOOTH SKIN).
- **Inventory:** unchanged (65 entries; no class change). Blockers: B-25 resolved, B-26 added.
- Historical limitation (carried): **563 entries remain unrecovered and are not verified**.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 83 (2026-12-17/18): default build consolidation, Thumb-2 and playback qualification, partial recipes

- **Archives:**
  - A write guard refused writes into sealed evidence during M83's tools, the Thumb suite and the final regression.
  - The M81 peek.json incident is kept visible; its time was not reset.
  - Before/after snapshots: 71,895 protected files, 0 content or metadata changes, 0 added, 0 missing. m69–m82
    verify with unchanged manifests (X100T_M83_ARCHIVE_PROTECTION.md).
- **Thumb-2 (qualified in emulation, opt-in `X100T_THUMB`):**
  - The whole suite passes with Thumb set: 3,678 passed, 79 handled faults, the same distribution as M82.
  - 21 ARM/Thumb source pairs: 7 identical, 14 with only attributed differences, 0 unexplained. The two stale replay
    routes are repaired.
  - Interworking: 73 crossing edges, 0 defects. The Thumb image has 163 ARM and 225 Thumb functions.
  - a private upstream change's kernel status-write correction is adapted (four words, Thumb only).
  - ARM stays the default (X100T_M83_THUMB2_QUALIFICATION.md, X100T_M83_DEFAULT_CONFIGURATION.md).
- **Playback (opt-in hooks, qualified in emulation):**
  - RESIZE for all 36 added-size transitions, with M81's set rerun on the M83 image.
  - Three mixed cards play back identically to stock except the added sizes' icons, before and after a stock power-off
    and cold boot.
  - PROTECT and ERASE work on stock and added frames.
  - Malformed, foreign and missing-pair files fall through to stock.
  - Stock S 16:9 and S 1:1 develop to L 3:2.
  - M82's 18 CROP sizes were not rerun on the M83 image.
  - The hooks stay opt-in (X100T_M83_NATIVE_PLAYBACK.md).
- **B-26 resolved in emulation:**
  - Partial recipes are listed and applied; DUPLICATE is byte-identical; favorite C2 and UPDATE work.
  - RENAME of a partial recipe is host-tested only (X100T_M83_PARTIAL_RECIPES.md).
- **SMOOTH SKIN portraits:** procedural fixtures only. Cheek texture is 0.92–0.95 of OFF at WEAK and 0.84–0.90 at
  STRONG; the filter is not skin-selective (X100T_M83_SMOOTH_SKIN_PORTRAITS.md).
- **Stack:** a read-only watch found no mod access below the 1,568 B static bound. The owning task's limit is unknown
  (X100T_M83_STACK_MARGIN.md).
- **-Oz:** ARM 317,944 B (−2,756), Thumb 303,704 B (−2,724); measured, not adopted
  (X100T_M83_COMPILER_OPTIMIZATION.md).
- **Framing (B-15 narrowed):** the canvas-packet routine is 0x19aba94. The stock grid bodies run but draw nothing in
  emulation. OVF was not exercised (X100T_M83_NATIVE_FRAMING.md).
- **NR:** +0x48C is one word holding level + 2. No level was added; B-02 stays open (X100T_M83_NOISE_REDUCTION.md).
- **CUSTOM SETTINGS BKT:** root 0xa9f944 and counter +0x16BC verified; design deferred
  (X100T_M83_CUSTOM_SETTINGS_BKT.md).
- **Film calibration:** stage map only; no table changed; a private upstream change's Cr/Cb correction not applied
  (X100T_M83_FILM_CALIBRATION.md).
- **Regression:** 3,687 passed, 0 failed, 0 skipped; 78 handled faults; 0 input mutations. Loader and supervisor: 22
  passed (X100T_M83_REGRESSION.md).
- **Image:** 320,700 of 327,680 bytes (+288 against M82: B-26). Thumb opt-in 306,428 B.
- **Inventory:** unchanged (65 entries; no class change). Blockers: B-26 resolved, B-15 narrowed, none added. The
  ledger has 81 records.
- Historical limitation (carried): **563 entries remain unrecovered and are not verified**.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 84 (2026-12-18/19): default configuration consolidation, framing diagnosis, stack bounds

- **Default configuration adopted (emulator):** native playback hooks and Thumb-2 for the four management files.
  - The image is 306,428 B (21,252 B free), M83's qualified Thumb bytes (0dd055e5).
  - Fallbacks: `X100T_PLAYBACK=0` and `X100T_THUMB=ARM` (320,700 B).
  - CROP passes on all 18 added sizes in ARM and Thumb with identical measurements. On mixed cards, Thumb = ARM, and
    stock frames are unchanged against stock playback.
  - Interworking audit: 0 defects. ARM and Thumb every-effect JPEGs are byte-identical (X100T_M84_PLAYBACK_DEFAULT.md,
    X100T_M84_THUMB_DEFAULT.md).
- **Final regression** on the default, run alone: 3,699 passed, 0 failed, 78 handled faults (M83's distribution), 0
  input mutations. Loader and supervisor: 22 passed. Attempt 1 failed on a source line the framing patch changed; it
  is preserved (X100T_M84_FINAL_REGRESSION.md).
- **B-15 narrowed:** the opt-in framing hook (FUN_01143320) is never called in live view. The clip comes from the
  composer FUN_013113b0 (geometry tables 0x1469158 / 0x146944c / 0x146952c, BL 0x13117a0) through 0x178d79c,
  FUN_01204fd8, FUN_0096af54 and FUN_00964294. Saved JPEGs are correctly shaped, but the preview shows the full 3:2
  frame (X100T_M84_FRAMING.md).
- **Stacks:** the still pass runs on task 27 (priority 9), stack [0xD7DF00, 0xD7EB00), 3,072 B. Its every-effect
  high-water mark is 1,752 B, leaving a 1,320 B margin. Measured passively from stock's id-byte stack fill
  (X100T_M84_TASK_STACK.md).
- **Bracketing:** FILM SIM, ISO and WB BKT develop one acquisition three times; AE and DR make three acquisitions.
  CUSTOM SETTINGS BKT is deferred until the per-development index is known (B-27).
- **NR:** stock −2/0/+2 recorded correctly; pixels identical in emulation (B-02 blocked).
- **Upstream:** read-only review, plus the supplement (openfugaku-tools). Build 10 lacks a private upstream change/#1531/#1507; build 11 is
  ranked for M85.

## Milestone 85 (2026-12-19/20): native framing, experimental build 11, stack owners, recipes

- **B-15 narrowed (emulator, opt-in `X100T_FRAMING=1`):** the composer hook at BL 0x13117a0 (mod/x100t_framing.c) clips
  live view to the six added ratios.
  - On the LCD the clip equals the computed crop. The JPEG covers 97.5–99.2% of the field, centered within 3.2 px,
    the band of stock 3:2/16:9/1:1.
  - The clip holds through half-press, Q, DISP, playback return and recall after a power cycle.
  - On the EVF (experimental build 10, eye sensor) every cut edge matches; AF, MF and exposure indicators stay drawn.
  - OVF: no claim. BLACK only; LINE and SEMI-TRANSPARENT are not implemented. The default is unchanged
    (X100T_M85_FRAMING.md).
- **Experimental build 11** (openfugaku-tools 20f74bcc with 59734163b, a private upstream change, a private upstream change, a private upstream change, a private upstream change, plus the B-22 patch;
  package 6692a8b0): it reproduces build 10's pixels in all 20 JPEG pairs (18 byte-identical) across boots, menus,
  captures, playback, RAW CONVERSION, FILM SIM and DR BKT, AUTO POWER OFF, the power switch and 1/15–1/1000 s.
  - Movie fails identically on both builds.
  - Cache timing changes only virtual timing, by X-E2S costs.
  - Build 10 stays the reference (X100T_M85_BUILD11.md).
- **Stacks:** B-28's FILM SIM BKT route is repaired. Task 27 (priority 9, 3,072 B) peaks at 1,752 B (margin 1,320 B) in
  every effect workflow, including brackets and their -Oz build.
  - RAW CONVERSION does not develop on task 27; task 29 is the candidate.
  - The lowest margin of any task is stock's task 110 (344 B).
  - Counters are balanced over repeated cycles. Starvation and the IRQ stack are unmeasured (X100T_M85_TASK_STACK.md).
- **B-27 narrowed:** three identical stock pass entries per JPEG, interleaved inside a bracket; no slot is read during
  development. CUSTOM SETTINGS BKT is not implemented (X100T_M85_CUSTOM_SETTINGS_BKT.md).
- **Recipes:** C1 and C7 restore a partial favorite, and a partial favorite in C3 survives a cold boot (emulator).
- **FILM ROLL:** the host model counts acquisitions (27 tests).
- **-Oz:** byte-identical and DEFERRED.
- **Grain PRs:** not adopted.
- **Final regression** (default, alone): 3,752 passed, 0 failed, 79 handled faults (M82's distribution), 0 input
  mutations. Loader and supervisor: 22 passed (X100T_M85_FINAL_REGRESSION.md).

## Milestone 86 (2026-12-22): per-photo film records, conversion with effects, phone transfer, new default

- **New default image: 307,576 B, 20,104 B free.** It adds three things to M85's: the BLACK framing mask (560 B), film icons in playback
  (236 B) and the photo record (352 B). Each has a switch that turns it off (`X100T_FRAMING=0`, `X100T_PLAYBACK_ICONS=0`,
  `X100T_PHOTO_RECORD=0`).
- **B-27 resolved.** Stock names each photo's capture stage in the MakerNote call right before that photo is encoded. The mod now takes the film
  from there. All three frames of a film bracket equal separate single shots, pixel for pixel (X100T_M86_DEVELOPMENT_IDENTITY.md).
- **CUSTOM SETTINGS BKT, development only.** CUSTOM SETTINGS BKT works in a development build: one exposure gives three photos, each pixel-identical to a single shot with that custom setting. (X100T_M86_CUSTOM_SETTINGS_BKT.md).
- **B-28 resolved.** The approved emulator drops zero bytes at the start of a RAF preview; stock fails there too. On builds 10 to 12 RAW
  CONVERSION works with the effects, and all 20 films convert to 20 distinct pictures (X100T_M86_RAW_CONVERSION.md).
- **B-24 resolved on experimental build 12.** The emulated camera had no network name and no other network in range. With both, a virtual
  phone joins and receives photos byte for byte (X100T_M86_SMARTPHONE.md, X100T_M86_WIRELESS_TRANSFER.md).
- **B-29 added:** stock's smaller phone copies of the added ratios are cropped to 4:3. RESIZE OFF sends the whole photo.
- **Build 12 is the primary experimental emulator.** It equals build 11 in 18 workflows: 21 files and 189 screens identical.
- **Movie:** recording starts and stock stops it with WRITE ERROR, so no file can be examined. The chosen film survives. *M86 correction:*
  M85's "movie" runs were MOTION PANORAMA (X100T_M86_MOVIE.md).
- **Scheduling:** the interface loop ran 330 times inside one 5.5-second pass and never waited longer than 0.078 s (virtual time).
- **Recipes:** C2, C4, C5 and C6 recall a partial recipe, also after a cold start. A favorite stays in charge of its slot after EDIT/SAVE.
- **-Oz:** 304,820 B on the new default, same screens and pictures in the framing matrix; still an option, not adopted.
- **Final regression:** 3,983 passed, 0 failed, 0 skipped, 0 input mutations; 79 handled emulator faults, the same as M85. Loader and supervisor: 22 passed.

## Milestone 87 (2026-12-24): complete workflows and an optimized default

- **New default image: 311,529 B, 16,151 B free**, plan `5abb7042…`. It adds five features to M86's and builds seven files with -Oz. Each has a switch (`=0`):
  `X100T_PHONE_COPY`, `X100T_FAVORITE_GUARD`, `X100T_RAW_VIGNETTE`, `X100T_CUSTOM_BKT`, `X100T_SLOT_NAMES`, `X100T_OZ_COLD`.
- **B-29 resolved.** Smaller phone copies keep the photo's shape: all nine ratios at L, M and S (X100T_M87_WIRELESS_GEOMETRY.md).
- **CUSTOM SETTINGS BKT is a camera feature.** One press, one exposure, three JPEGs from any three of C1 to C7. Every frame compared equals its single shot, pixel for
  pixel. With RAW it takes one photo, as stock's own brackets do (X100T_M87_CUSTOM_SETTINGS_BKT.md).
- **A favorite is never replaced without asking.** REPLACE C3? with CANCEL chosen first; cancel and menu close keep it (X100T_M87_FAVORITE_PROTECTION.md).
- **C1 to C7 can be named** on the camera, and the names show in stock's lists and the bracket (B-17 resolved; X100T_M87_CUSTOM_PROFILE_NAMES.md).
- **VIGNETTE works in RAW CONVERSION.** CLARITY and HALATION do not: stock lends no memory there (X100T_M87_RAW_CONVERSION.md).
- **Options, off by default:** FILM ROLL with a frame counter in live view, and FRAMING STYLE (LINE, SEMI-TRANSPARENT, OFF), on LCD and finder (B-15 resolved;
  X100T_M87_FILM_ROLL.md, X100T_M87_FRAMING.md). B-30 (optical finder) is split off. B-31 is new: emulated playback stops at its fifth or sixth visit, on stock too.
- **Movie (B-10) narrowed:** only one frame in four reaches the encoder (X100T_M87_MOVIE.md). **RAF preview (B-28):** the approved decoder's 20-byte fault is
  corrected and tested in a copy; the approved emulator itself is unchanged (X100T_M87_RAF_PREVIEW.md).
- **Long sessions:** FILM ROLL of 12, 24, 36 and twice 36 frames, 100 photos with menus and film changes, and 36 photos across every film, slot and bracket, each in one power-on: all complete, no growth (X100T_M87_ENDURANCE.md).
- **Final regression:** 4,226 passed, 0 failed, 0 skipped; 78 handled faults, 0 tests removed, 243 added. Loader and supervisor 23 passed (X100T_M87_FINAL_REGRESSION.md).
