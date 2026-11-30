# X100T milestone 27: independent witness check and a new decoder defect

*X100T research and development by Bryce Joles.*

2026-11-18. **NO SAFE REGION VERIFIED.** The candidate [0x004D0000, 0x00640000) is unchanged and not proven safe. **No camera.**

## 1. Independent witness checker

**Tool:** `reports/m27_tools/witness_independent.py`. Records: `reports/m27-prov/witness_independent.json`. A superseded run that used the v2 oracle is kept in `witness-v2-oracle-superseded/`.

**Independence.** It shares no logic with `transfer_v2`, CFG v2 or the M18/M19 analyzer. Each site is proved from a straight-line window that ends at the access and starts with every register unknown. The window cannot cross any of these:

- a direct branch or call target;
- an address-taken code constant (any aligned word, or movw/movt pair, whose value lies in an executable unit);
- a `mov lr,pc` or `add/sub rX,pc` target;
- the word after an unconditional non-fall-through transfer;
- an undecodable word;
- 64 instructions.

**Evaluation.** Only exact constants, copies, simple arithmetic and same-unit PC-literal loads are evaluated. Every other register write, every conditional write and every writeback leaves the register unknown.

**Footprints.** Each footprint is computed twice, from Capstone's operands and from the encoding oracle; any disagreement leaves the site UNVERIFIED.

**Modes:**

- **STRICT:** calls clobber every register. Only STRICT results may be promoted.
- **AAPCS:** r4–r11 and sp survive calls. Reported as corroboration, never promoted.

**Stated residual assumptions:**

1. Code addresses are formed only by the means listed in the window rules.
2. A loaded unit does not rewrite its own literal pool.

| Population | Held sites | STRICT verified | AAPCS verified | Unverified (both) | Overlap found |
|---|---|---|---|---|---|
| Main | 825 | **0** | 223 | 602 | **0** |
| Boot + overlays | 203 | **0** | 78 | 125 | **0** |

**Promoted: 0.** All 1,028 sites stay PENDING_WITNESS and count as UNKNOWN.

What this shows:

- The analyzer's upgrades rest on calling-convention preservation across calls (301 corroborated under AAPCS) or on multi-block dataflow that a straight-line checker cannot reproduce (727).
- No site was found to overlap the candidate.

**Adversarial tests:** `tests/test_m27_witness_independent.py`, 31 tests including record, tracker and block-direction checks. Each category the brief lists:

| Category | Cases |
|---|---|
| VFP address calculation | `vldr d0,[r1,#16]` reaching the candidate |
| Writeback | the base becomes unknown |
| Loops and control-flow uncertainty | a branch target inside the window; an address-taken constant inside the window; an unconditional transfer before the site |
| Indirect calls | strict versus AAPCS; caller-saved registers lost |
| Unmodeled clobber | `mul` |
| Stack escape | a store/reload round trip is not followed |
| Aliasing | a loaded base |
| Conditional execution | `moveq` |
| Block transfers | stmdb at, and across, the start boundary |
| Address boundaries | word ending exactly at 0x4D0000; halfword crossing it; byte at 0x63FFFF; word at 0x640000; negative offset |
| Copy propagation | positive control |

## 2. New soundness defect: block-transfer direction (oracle v1/v2)

The checker's two-decoder cross-check exposed it: `stmdb r1,{r2,r3}` gave different footprints from the two decoders.

**Defect.** For LDM/STM with a general-register base, oracle v1, and therefore v2, lays out every block as increment-after from Rn and ignores P/U.

- The architectural layouts are: IB starts at Rn+4; DA ends at Rn; DB (including every `push`) occupies [Rn−4n, Rn).
- A DB/DA/IB footprint near a boundary could therefore be misclassified. Example: `stmdb` with base 0x640004 really writes 0x63FFFC–0x640003, inside the candidate, while v2 modeled 0x640004–0x64000B.
- M26 had fixed the direction only for PC-based blocks.

**Fix.** `reports/m27_tools/oracle_v3.py` is v2 plus P/U-correct layout. v1 and v2 are unchanged, so M20–M26 stay reproducible. Six layout tests pin v3, and one test pins the v2 defect itself.

**Impact, controlled** (`reports/m27_tools/block_direction_recount.py`; records `reports/m27-prov/block_direction_*`):

- The control arm reproduced the recorded M26 v2 census **exactly** in both populations.
- The v3 arm changed **0 sites** in either population: no NO_OVERLAP, UNKNOWN, MAY or DEFINITE transition.
- A sampled check confirmed that v3 was exercised and laid out all 109 sampled general blocks differently from v2.

So the defect existed but did not affect any X100T census class: no exact-base block transfer lies within reach of a boundary. **The M26 ledger stands:**

| Population | NO_OVERLAP | UNKNOWN (incl. pending) | MAY | DEFINITE |
|---|---|---|---|---|
| Main | 84,147 | 540,649 | 0 | 0 |
| Boot + overlays | 26,925 | 531,757 | 0 | 0 |

**Note on earlier censuses.** Every census from M20 onward used the defective layout. The M27 control shows the defect changes no X100T v2 class. The v1 censuses (M20–M25) were not re-run with corrected blocks; given the v2 result, a change there is unlikely, but it is **not measured**.

## 3. Preserved M26 facts (unchanged)

- 0 definite and 0 possible overlaps.
- All four former MAY sites (0x9B2560, 0xBC860C, 0x10AA438, 0x1D0E158) are UNKNOWN and watchlisted.
- 5,233 non-overlap claims are withdrawn.
- 2,664 non-overlap findings are encoding-backed (PC-based blocks).
- 1,028 sites are held UNKNOWN, now independently checked: 0 promoted.
- Candidate pointers: 160 constructions, 77 proven non-pointer, 83 unresolved, 0 dereferenced.
- 0x10BB480 is unresolved (stack-slot address escape).

## 4. Hazard additions from upstream

- **SD0 host `0xfff50000`** (a private upstream change, static claim): added to the DMA-master inventory, unexamined.
- **Language-font bank `0x6e0000..0x840000`** (a private upstream change, merged): outside the candidate.
- **Menu cursor memset** `0xc8c0e0`, 0x1354 bytes: outside the candidate.
- **Upstream's X100T mod region** [0x4D0000, 0x600000) is "emulator_confirmed strict" in public facts. That is static plus emulator evidence, the same level as ours. It is **not** camera evidence, and a private upstream change's physical sessions never executed code there.
- **No one's SD boot, service-mode session or emulator run is evidence that our candidate is safe.**

## 5. Remaining memory-safety uncertainties

- 1,028 analyzer-only upgrades (0 independently provable without AAPCS).
- 540,649 + 531,757 UNKNOWN sites.
- 83 unresolved candidate constructions.
- DMA masters (NAND `0xfff52000`; SD `0xfff44000`/`0xfff48000`/`0xfff50000`; imaging; USB) with unexamined descriptor sources.
- Interrupts, allocator closure, cache and alias behavior.
- The AAPCS assumption itself is unaudited.

**PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
