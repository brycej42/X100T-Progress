# X100T milestone 26: interprocedural candidate-pointer analysis (Gate 3)

*X100T research and development by Bryce Joles.*

2026-11-16. Tool: `reports/m26_tools/pointer_scope_ip.py`, which reuses the M25 construction scan unchanged.

Final records:

- `reports/m26-prov/pointer_scope_ip_sites.jsonl` (SHA-256 `b84c1bcf…34bf7be1`)
- `pointer_scope_ip_summary.json` (`c0f517cd…5355a59`)
- run log `reports/m26-pointer-ip-final.out`

Superseded runs, preserved:

- `pre-refinement/`
- `pre-frame-fix/`
- `intermediate-escape-only/`
- `intermediate-word-slots/`

The brief asked for these paths to be documented in the M25 report. That report is historical and unchanged, so this report supersedes it for M26. **No camera.**

## Result

| M25 class | → M26 class | Sites |
|---|---|---|
| PROVEN_NON_POINTER_INTRAPROCEDURAL | PROVEN_NON_POINTER_INTERPROCEDURAL | 56 |
| UNRESOLVED_ESCAPE | **PROVEN_NON_POINTER_INTERPROCEDURAL** | **21** (escapes followed into callees and shown harmless) |
| UNRESOLVED_ESCAPE | UNRESOLVED | 83 |
| any | CANDIDATE_POINTER_DEREFERENCED | **0** |

Totals: **77 proven non-pointer, 83 unresolved, 0 dereferenced.**

All 83 unresolved sites stay **UNKNOWN**: 42 in overlay4b, 36 in overlay48, 2 in section4, 2 in section5 and 1 in overlay4a.

Unresolved reasons (a site can have several):

| Reason | Sites |
|---|---|
| STORED_GLOBAL | 65 |
| UNRESOLVED_CONTROL | 35 |
| FRAME_LOST | 14 |
| ADDRESS_ESCAPE | 7 |
| STORED_STACK_PUSH | 4 |
| DEPTH_LIMIT | 3 |

## Method

The M25 scan's 160 candidate-range constructions are re-explored with these rules:

- **Direct calls followed.** At `bl #imm` with tainted r0–r3, the callee is explored with those registers tainted (depth ≤ 4, 4,000 states per site). A tainted return value re-taints r0 in the caller.
- **Byte-granular frame slots.** A tainted store to `[sp|fp,#k]` taints exactly the bytes written. A load reading any tainted byte re-taints its destination(s), both registers for `ldrd`. An unconditional untainted store clears exactly the bytes it writes.
- **Frame addresses.** Any register computed, rather than loaded, from sp, fp or another frame address is a frame address at an unknown offset. That covers arithmetic, copies and store writeback.
  - A load through such a register, through an indexed frame address, or by `pop`/`ldm` from the frame counts as loading taint whenever any slot holds taint.
  - Passing, storing or returning such a register while any slot holds taint is ADDRESS_ESCAPE.
- **Writeback.** A written-back base (pre/post-index, `push`/`pop`, `ldm`/`stm`) takes the taint of the base and index only, never the data.
  - sp slots shift by a statically known sp change: `push`/`pop`, `add`/`sub sp,#k`, or sp writeback.
  - An unknown or conditional sp change, or any fp change, while tainted slots exist on that base is **FRAME_LOST** (unresolved).
- **Stores.** Each of these is STORED_GLOBAL (unresolved):
  - a tainted store to a non-frame address, including the second register of `strd`;
  - any other store form carrying tainted data: `strex`, VFP/NEON stores (`vstr`, `vstm`, `vpush`), `stc`.

  A `push` of taint is STORED_STACK_PUSH (unresolved).
- **Other unresolved cases.** Indirect calls, unresolved control flow, and depth or step limits.
- **Conditional-kill rule.** Explained below.
- **Flags excluded.** Status registers carry no pointer values and are excluded from taint.

## Soundness defects found and fixed during M26

Each fix only withdraws proofs. `test_pointer_ip_final_records_after_soundness_fixes` checks that no site gained PROVEN after a fix.

1. **Missed slot-address escape (0x10BB480, the `"A:\"` site).**
   - The first interprocedural run called this site PROVEN with no events. Frame addresses were tracked only when formed by `add`/`sub rX, sp|fp, #k` and compared as exact slots.
   - Here `sub r2,fp,#0xc` is moved onto the tainted slot by the writeback of `strb r3,[r2,#-4]!` and then passed to `0x10ae438`.
   - Fix: generic frame-address tracking. Fixture: `test_slot_address_escape_through_writeback_is_caught`.
2. **Data taint leaking into written-back bases.**
   - `push {r1,r2,r3}` with a tainted r1 marked sp as tainted. The old add/sub-frame branch had hidden this until fix 1 exposed it as three false DEREFERENCED sites (`intermediate-escape-only/`).
   - Fix: a writeback base takes base and index taint only.
3. **Unsound sp slot keys.**
   - Slots kept their offsets across `push`/`pop` and were silently dropped on other sp writes.
   - Fix: offsets now shift by known deltas; anything else is FRAME_LOST.
4. **Loads through derived frame addresses and indexed frame loads** never re-tainted. Fixed as described in Method.
5. **Store forms not covered:**
   - `strd` checked only its first register;
   - `strex` used its status register as the data;
   - VFP stores of tainted data were not recorded.

   All are fixed.
6. **Slot overlap at word granularity.**
   - Word granularity produced false dereferences: 8 sites in `intermediate-word-slots/`, all traced. One case is a byte store at fp-0x11 "overlapping" a word load at fp-0x10 (`0x1DA64EC`). Another is the 8-byte window wrongly applied to a word load (`0x1E1C8A0`).
   - Fix: byte granularity, which is both more precise and sound. Fixtures: `test_slots_are_byte_granular` and `test_adjacent_slot_is_not_a_hit_but_overlap_is`.

**Cost of soundness.** Relative to the first interprocedural run (90 proven):

- 13 proofs are withdrawn: 0x10BB480 (a real escape), plus 12 sites whose only unresolved reason is FRAME_LOST.
- Each of those 12 FRAME_LOST hits is a callee epilogue `ldm sp!, {fp}` (at `0x1da66c0` or `0x1e37ca0`) that restores fp while the callee's fp slots hold taint.
- Proving them would need the assumption that a restored fp addresses a disjoint frame. M26 does not make that assumption; it is an M27 candidate refinement.

New fixtures (`test_frame_and_store_soundness`, 8 cases):

- push does not taint sp;
- load through a frame-derived register;
- sp slot shifts with push;
- shifted slot no longer at the old offset (precision control);
- unknown sp change;
- `strd` second register;
- `vstr` of a tainted value;
- byte store does not kill a slot.

## The first adverse finding (0xBD6C48), investigated

The first run flagged one CANDIDATE_POINTER_DEREFERENCED: 0x5DB3D6, PC-loaded at 0xBD6C48, reaching the scaled index at 0xBD6C78. It is a false positive caused by imprecision:

- The routine is single-precision float code, and 0x5DB3D6 is a mantissa threshold.
- On the GT path `movgt r3,#0` runs before `strgt r3,[sp,#0x10]`, so the slot holds 0.
- The LE path stores 1.
- The index is therefore 0 or 1.

**Conditional-kill rule.**

- A write of untainted data under condition *c* fixes the register for every later instruction under the same *c*, until the flags change.
- Writes under *c* and its complement kill the register outright.
- A flag update or a call clears these kills.

The rule is validated on six adversarial fixtures (`test_conditional_kill_rule`):

| Fixture | Result |
|---|---|
| The real pattern | clears |
| Intervening `cmp` | stays DEREFERENCED |
| Mismatched condition | stays DEREFERENCED |
| Complement split by `cmp` | stays DEREFERENCED |
| No kill at all | stays DEREFERENCED |
| Complement kill | clears |

No address-specific logic was added anywhere.

## Specific cases from the brief (read from the final records)

| Site | Value | Final class | Evidence |
|---|---|---|---|
| `"A:\"` stack slot, 0x10BB480 | 0x5C3A41 | **UNRESOLVED** | ADDRESS_ESCAPE at `0x10bb4b0: bl #0x10ae438`. The slot's address is passed, so the slot may alias. Semantically it is almost certainly the path string; that is not a proof. |
| Comparison site 0x91FE34 | 0x57619E | PROVEN non-pointer | compared at `0x91fe38: cmp r2, r3`, then dead on every explored path |
| 0x10AC030 | 0x550001 | **UNRESOLVED** | compared, then passed to `0x10abca8`, which spills it with `push {r3, r4, fp, lr}` |
| 0x1184D8C | 0x600001 | PROVEN non-pointer | used as a bit test (`ands r3, r3, r2, lsl r0`), then passed to `0x11ab3f0`. The explored callee neither dereferences nor stores it. |

## Negative controls

- A candidate value passed to a callee that dereferences it is caught (`test_callee_dereference_is_detected`).
- A stack store-and-reload that is then dereferenced is caught.
- A global store stays unresolved.
- The 8 frame/store fixtures and the byte-granularity fixtures listed above hold.
- M25's direct, copy, taken-branch and metamorphic controls still pass.

## Bounded claims

- 77 of 160 constructions are proven not to become pointers along explored paths, including direct callees up to depth 4, under the stated AAPCS assumption.
- None is dereferenced on any explored path.
- 83 remain unresolved and are treated as UNKNOWN.
- Nothing here covers values flowing through mutable globals, indirect calls, callers of the constructing function, DMA, or run-time state.
- **No claim is made that no candidate pointer can form.**
