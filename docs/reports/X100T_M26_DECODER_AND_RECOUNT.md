# X100T milestone 26: decoder fixes and the controlled recount (Gate 2)

*X100T research and development by Bryce Joles.*

2026-11-16. Tools: `reports/m26_tools/oracle_v2.py`, `transfer_v2.py`, `paired_recount.py`. Records: `reports/m26-prov/recount_summary.json`, `recount_main_changes.jsonl`, `recount_boot_overlays_changes.jsonl`, `recount_attribution.json`, `former_may_watchlist.json`, and `recount-attempt1-invalidated/`. **NO SAFE REGION VERIFIED. No camera.**

## Summary

The decoder fixes landed. Reviewing the recount then exposed **soundness defects in the register-transfer function every census since M18 has used**. The first recount's v2 arm is therefore invalidated. A corrected recount was run, and every change it makes is attributed record by record.

**Corrected result:** 0 DEFINITE_OVERLAP and 0 MAY_OVERLAP in both populations. **All four former MAY sites became UNKNOWN**, which means less information, not more safety. **5,233 sites earlier milestones called NO_OVERLAP are not supported** by the sound pipeline.

## 1. Oracle v2 (decoder fixes)

v1 (`reports/m20_tools/arm_memory_oracle.py`) is unchanged so M20–M25 stay reproducible.

| Defect in v1 | Kind | Fix in v2 |
|---|---|---|
| Every coprocessor-space word (bits[27:25]=110) treated as LDC/STC | over-count (conservative) | op1 = bits[25:20]: `00000x` UNDEFINED and `00010x` MCRR/MRRC/VMOV are **not memory** |
| VFP `VLDR`/`VSTR`: imm8 used as a register **count** at Rn instead of an **offset** (Rn ± imm8×4, one 4- or 8-byte element) | **unsound**: the real footprint can lie outside the modeled one. Example: `vldr d0,[r1,#16]` with r1 = 0x4CFFF0 reads 0x4D0000…; v1 said NO_OVERLAP, v2 says OVERLAP (pinned by a test) | P/U/W addressing: offset, decrement-before (VPUSH/VSTMDB), increment-after |
| Generic LDC/STC: transfer length is coprocessor-defined, but v1 expanded it by imm8 | precision/soundness | footprint marked unknown, so the effect is UNKNOWN |
| LDM/STM with Rn = PC treated as a general register (TOP) | precision | exact base = instruction address + 8, with IA/IB/DA/DB layout |

Unchanged: single-transfer PC-relative and PC-based accesses, and coprocessor transfers with Rn = PC, remain outside the candidate-relevant population (the M20 definition). VFP double-word stride (fixed in M22) was rechecked.

## 2. CFG v2

- A block leader after **every** control transfer, not only after immediate branches.
- **No fall-through edge after an unconditional return or register transfer of control** (`pop`/`ldm` with pc, `bx`, `mov pc`, `ldr pc`).
- Conditional forms keep their fall-through.

v1 placed the code after `pop {…, pc}` in the same block, so register state "flowed" through a return into unrelated code. Unreachable blocks start with every register TOP, as before.

## 3. Transfer v2: defects found in the shared M18–M25 transfer function

The M18/M19 `Analyzer.transfer` (unchanged in its file) was found to be **unsound**:

1. **Base writeback ignored.** After `ldrb ip,[r1,#1]!` r1 kept its old value. A pointer-walking loop therefore kept its base exact.
2. **Stale load destinations.** `ldrb`, `ldrh` and `ldrd` returned before clearing their destination. `ldm`/`pop` and `umull` cleared only the first register.
3. **Conditional writes applied unconditionally.** `movwne r1,#k` made r1 exactly k on both paths.
4. **An unstated ABI assumption.** Calls clobber only r0–r3, r12 and lr, so AAPCS preservation of r4–r11 and sp **is assumed**. M18 and M20 reports said it was not; that statement was wrong. M26 keeps the assumption and states it (`transfer_v2.ASSUMPTION`). A firmware routine that breaks AAPCS could invalidate results that depend on it.

`transfer_v2` fixes 1–3: every unmodeled written register becomes TOP; loads clear all destinations except the M18 immutable-firmware `ldr` case; writeback is applied; a conditional instruction joins each new value with the old one. It is checked against v1 on eight defect fixtures (`test_transfer_v1_defects_and_v2_fixes`) and on a writeback loop.

## 4. Attempt 1: invalidated

The first paired run (20:07–20:12) used oracle v2 and CFG v2 with the **old** transfer. Its v1 control was valid. Its v2 arm moved 0x9B2560 **MAY → NO_OVERLAP**, and investigation showed why: removing the infeasible edge was correct, but the missing writeback froze the loop base at exactly 0xB48218. **The conclusion may be true, but the proof was invalid.** No attempt-1 v2 number is adopted; the run is preserved with `INVALIDATED.md`.

**On the "exactly one recount" rule:** it was exceeded once. A soundness defect found during review of the authorized recount required a corrected run. The corrected run cannot turn a withdrawn claim back into NO_OVERLAP: it uses the same oracle and CFG, and only the transfer became more conservative, except for exact block writeback.

## 5. Corrected recount (attempt 2): results

v1 control: reproduces the recorded censuses **exactly** in both populations.

| | Main, v1 → v2 | Boot + overlays, v1 → v2 |
|---|---|---|
| Sites | 645,926 → **624,796** | 559,940 → **558,682** |
| DEFINITE_OVERLAP | 0 → **0** | 0 → **0** |
| MAY_OVERLAP | 3 → **0** (all → UNKNOWN) | 1 → **0** (→ UNKNOWN) |
| NO_OVERLAP sites | 86,059 → 84,972 | 27,585 → 27,128 |
| UNKNOWN sites | 559,864 → 539,824 | 532,354 → 531,554 |
| Effects | 4,966,142 → **1,214,231** | 1,641,998 → **727,217** |
| Effect classes v2 | NO 102,062 / UNKNOWN 1,112,169 | NO 29,379 / UNKNOWN 697,838 |

**Correction to M25.** The boot+overlay effect total is **1,641,998**. The M25 integrity report printed 1,643,998; its own per-unit numbers sum to 1,641,998.

## 6. Record-level attribution (`recount_attribution.json`)

**Main population:**

| Transition | Sites | Cause |
|---|---|---|
| UNKNOWN → not a site | 21,127 | oracle v2: non-memory coprocessor |
| NO_OVERLAP → not a site | 3 | oracle v2: non-memory coprocessor |
| UNKNOWN → NO_OVERLAP | 2,358 | oracle v2: exact PC-based blocks (the same 2,358 M25 found independently) |
| UNKNOWN → NO_OVERLAP | 825 | transfer v2 / CFG v2 (exact block writeback; infeasible edges no longer widen joins) |
| **NO_OVERLAP → UNKNOWN** | **4,267** | transfer v2 / CFG v2: **v1 claims withdrawn** |
| MAY → UNKNOWN | 3 | transfer v2 / CFG v2 |
| class unchanged, effect count changed | 26,864 (+33) | VFP addressing; generic LDC/STC footprint |

**Effect delta: −3,751,911.** Generic LDC/STC accounts for −2,938,694, removed non-memory sites for −714,253, and VFP addressing for −98,964. The sum equals v1 − v2 exactly.

**Boot + overlays:**

| Change | Count |
|---|---|
| UNKNOWN → not a site | 1,258 |
| UNKNOWN → NO_OVERLAP (PC-based blocks) | 306 |
| UNKNOWN → NO_OVERLAP (transfer/CFG) | 203 |
| **NO_OVERLAP → UNKNOWN** | **966** (962 transfer/CFG, 4 generic coprocessor) |
| MAY → UNKNOWN | 1 |
| Effect delta | −914,781, also exactly attributed |

**Conservation.** v2 sites = v1 sites − removed non-memory sites. No site appears in v2 that v1 lacked. Transitions sum to the v1 population. v2 class sums equal the v2 site and effect totals. The two populations are address-disjoint, so nothing is double-counted (`test_populations_are_address_disjoint`).

## 7. What this changes in earlier claims

- **NO_OVERLAP counts from M18–M25 are overstated.** 4,267 main-population sites and 966 boot/overlay sites (5,233 in total) lose NO_OVERLAP under a sound transfer. Any earlier statement of the form "N accesses proven NO_OVERLAP" should read "N under the M18 transfer, which M26 found unsound."
- **MAY_OVERLAP:** 0x9B2560, 0xBC860C, 0x10AA438 and 0x1D0E158 are now UNKNOWN and stay on `former_may_watchlist.json`. None was proven safe.
- **New NO_OVERLAP claims** (2,358 + 825 main; 306 + 203 boot/overlays):
  - The PC-based block sites (2,358 + 306) are encoding-exact and are kept.
  - The 825 + 203 transfer/CFG sites rest on the v2 analyzer plus the stated AAPCS assumption. Under Gate 6 they are held as **PENDING_WITNESS** and counted as UNKNOWN in the safety ledger (`unk_to_no_pending_witness.json`; see `X100T_M26_MEMORY_SAFETY_AND_TESTS.md`).
  - Independent re-checking of those witnesses is an M27 item.
- **0 definite overlap** still holds in the enumerated, analyzed populations. That is **not** a safe region.
