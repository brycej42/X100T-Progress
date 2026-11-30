# X100T milestone 28: calling-convention audit of the held sites (Gate 1)

*X100T research and development by Bryce Joles.*

2026-11-18. **NO SAFE REGION VERIFIED. No camera.**

Tools:

- `reports/m28_tools/held_sites.py`
- `reports/m28_tools/callee_save.py`
- the M27 checker `reports/m27_tools/witness_independent.py`, with the fix in §3

Records: `reports/m28-prov/held_sites.json` and `held_sites.csv`, one row per site for all 1,028, with status and justification.

## 1. Reproduction

The independent checker was re-run on every one of the 1,028 PENDING_WITNESS sites in both modes. The tool refuses unless every result equals the M27 record, and **0 differences** were found.

| | Main | Boot + overlays |
|---|---|---|
| STRICT NO_OVERLAP (no calling-convention assumption) | **0** | **0** |
| AAPCS_CONFIRMED | 223 | 78 |
| Neither | 602 | 125 |

## 2. Structural callee-save audit

All 301 AAPCS_CONFIRMED proofs cross only **direct** calls, to 123 distinct callees. `callee_save.Auditor` explores every path of each callee, with nested callees checked recursively, and applies these rules:

- sp is tracked exactly;
- pushes must be undone by matching pops at the same sp;
- r4–r11 may be written only while a push holds them;
- no store may reach a save slot;
- the only returns allowed are `pop {…pc}` and `bx lr` with a balanced frame;
- bounded switch tables (`cmp rX,#n` + `ldrls pc` or `addls pc`) are followed;
- indirect calls, `svc`, other computed jumps, recursion and budget overruns fail.

| Result | Count |
|---|---|
| Callees pass | **72 of 123** |
| Callees fail | 40 indirect call, 10 svc, 1 register-bounded switch |
| Sites whose every crossed callee passes (`CALLEES_STRUCTURALLY_PRESERVE`) | **184** (123 main + 61 boot/overlays) |
| Sites with a failing callee (`CALLEE_UNCHECKED`) | 117 |

**Residual assumption.** No store through some other register aliases a callee's save slots. That would need the frame address to escape, which this audit does not check. The result is therefore **evidence, not proof**. **Promoted: 0.** All 1,028 stay UNKNOWN in the ledger.

**Adversarial fixtures** (`tests/test_m28_gates.py`):

- push/pop frame and leaf (pass);
- unsaved r4 write, mismatched pop, sp imbalance, store into a save slot, store reaching up into the save area, indirect call, svc (fail);
- a local store below the frame (pass);
- a bounded switch (followed) and an unbounded one (fail);
- a nested failure (propagates);
- recursion (fails).

## 3. Checker fix: supervisor calls

The M27 checker treated only `bl`/`blx` as calls, so a value survived an `svc` in STRICT mode. That is an unstated handler-preservation assumption. `svc`, `swi` and `bkpt` now clear registers like a call.

- **Impact:** no proof window contains one, so 0 of the 1,028 results change.
- **Pinned by:** `test_svc_is_a_call_for_the_strict_checker`.
- The pre-fix copy is preserved at `reports/m28-prov/witness_independent.py.m27`.

## 4. 0x10BB480

Re-checked in Gate 5: still UNRESOLVED, because the stack-slot address escapes (`bl 0x10ae438`). If the value 0x5C3A41 is ever used as a base, the checker reports VERIFIED_OVERLAP (`test_unresolved_value_0x5c3a41_used_as_a_base_is_an_overlap`).

## Conservation

The witness rows cover exactly the 1,028 pending addresses in order. The census ledger is unchanged:

| Population | NO_OVERLAP | UNKNOWN | MAY | DEFINITE |
|---|---|---|---|---|
| Main | 84,147 | 540,649 | 0 | 0 |
| Boot + overlays | 26,925 | 531,757 | 0 | 0 |
