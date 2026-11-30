# X100T milestone 26: memory-safety review and adversarial tests (Gates 6–7)

*X100T research and development by Bryce Joles.*

2026-11-16. **NO SAFE REGION VERIFIED.** The candidate region [0x004D0000, 0x00640000) is **not** proven safe. **No camera.**

## Gate 6 review

**1. No UNKNOWN → NO_OVERLAP without a formal proof.**

`reports/m26_tools/pending_witness.py` splits the recount's upgrades and cross-checks the split against `recount_attribution.json`. Records: `reports/m26-prov/unk_to_no_pending_witness.json`.

| Upgrade | Main | Boot + overlays | Ledger treatment |
|---|---|---|---|
| PC-based block transfer | 2,358 | 306 | **NO_OVERLAP kept.** The base is the instruction address + 8, fixed by the encoding, and the footprint follows from the register list. |
| transfer v2 / CFG v2 | 825 | 203 | **PENDING_WITNESS, counted as UNKNOWN.** These rest on analyzer soundness plus the AAPCS assumption. This milestone found six soundness defects in a sibling analyzer, so they are not accepted without an independent witness check (M27). |

**Safety-ledger site counts.** Recount v2 with pending sites counted as UNKNOWN:

| Population | NO_OVERLAP | UNKNOWN | MAY | DEFINITE |
|---|---|---|---|---|
| Main | 84,147 | 540,649 | 0 | 0 |
| Boot + overlays | 26,925 | 531,757 | 0 | 0 |

**2. MAY sites stay flagged.**

- The four former MAY sites (0x9B2560, 0xBC860C, 0x10AA438, 0x1D0E158) are UNKNOWN under the sound pipeline and stay on `former_may_watchlist.json`.
- MAY_OVERLAP = 0 means less information, not more safety (`test_former_may_watchlist_keeps_all_four`, `test_v2_no_definite_and_no_may_promoted_to_safe`).

**3. Overlay/main double counting.**

- The resident, kernel and module regions and the boot, overlay48, overlay4a and overlay4b units are address-disjoint (`test_populations_are_address_disjoint`).
- The recount asserts that no site is counted twice within a population.
- Totals are reported per population and never summed into one "proven" figure.

**4. DMA.**

- A destination pointer read from a descriptor in memory is TOP, so a store through it is UNKNOWN (`test_dma_descriptor_pointer_field_stays_unknown`).
- No DMA engine's targets are bounded by this analysis. Device-initiated writes into the candidate region remain unexamined and are a standing blocker.

**5. Candidate-pointer analysis.**

- 77 proven non-pointer, 83 unresolved, 0 dereferenced on explored paths (`X100T_M26_CANDIDATE_POINTER_PROOF.md`).
- Six soundness defects were found and fixed; each fix only withdrew proofs.

## Corrections to earlier milestones (recorded here; earlier files unchanged)

- **M25 arithmetic.** The boot+overlay effect total is 1,641,998, not 1,643,998.
- **M18–M25 NO_OVERLAP.** Overstated by 5,233 sites: 4,267 main and 966 boot/overlays, which the sound transfer withdraws.
- **AAPCS.** M18 and M20 said the analysis did not assume AAPCS callee-saved registers. It did; M26 states the assumption (`transfer_v2.ASSUMPTION`).
- **M26's own first pointer report** claimed 90 proven, including 0x10BB480. That was wrong and has been rewritten from the final records.

## Gate 7: adversarial tests added in M26

All in `tests/test_m26_analysis.py` (host tier) and `tests/test_m26_recipe_recall.py` (replay tier).

**Decoder:**

- non-memory coprocessor words;
- VLDR offset soundness, v1 against v2, including a negative offset;
- VPUSH layout;
- generic LDC unknown footprint;
- PC-based block exact and at the edge;
- PC literal still excluded.

**Transfer and CFG:**

- eight v1-defect fixtures;
- the explicit call assumption;
- writeback loop widening;
- no fall-through after an unconditional `pop {pc}`, while a conditional pop keeps it.

**Pointer analysis:**

- conditional-kill fixtures (6);
- callee dereference;
- stack round trip;
- global store;
- slot-address escape through writeback;
- frame and store soundness (8);
- slot adjacency and overlap;
- byte-granular slots (4 assertions);
- no proof gained by the soundness fixes.

**Records:**

- v1 control exact;
- v2 conservation;
- attribution conservation;
- disjoint populations;
- watchlist;
- pending-witness split;
- M25 records unchanged;
- attempt 1 preserved;
- CLI overwrite guard;
- tracker invariants.

**Recipes:** see the Gate 4 report.

**Regression count:** TEST_RESULTS.md records it as printed by the runner.

## Exit matrix

| Gate | Result |
|---|---|
| 0 Baseline | PASS. 1,516 passed; hashes verified; Jake's checkout unchanged. |
| 1 Upstream | PASS. No new X100T commits, issues or PRs. |
| 2 Decoder and recount | PASS with deviation. Two recounts: attempt 1 invalidated for a documented soundness defect. Every delta is attributed. |
| 3 Pointer analysis | PASS, bounded. 77 / 83 / 0. Six soundness defects fixed with fixtures; 12 FRAME_LOST withdrawals kept conservative. |
| 4 Recipe editor | PASS in the emulator. 21 valid, 23 invalid or refused; 20 integration tests. Stock-rule refusal found and handled. |
| 5 Tracker | PASS. 0 status changes; 3 roadmap stubs. |
| 6 Memory safety | PASS as a review. 1,028 analyzer upgrades held as PENDING_WITNESS. **No safe region.** |
| 7 Tests | See TEST_RESULTS.md. |
| 8 Reports | This set plus the handoff. |

**Physical-test readiness: NOT READY.**
