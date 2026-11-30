# X100T milestone 28: the 83 unresolved candidate-range values (Gate 5)

*X100T research and development by Bryce Joles.*

2026-11-18. **No camera.**

Tools:

- `reports/m28_tools/unresolved_values.py` (table)
- `reports/m28_tools/follow_readers.py` (reader follow-up)

Records: `reports/m28-prov/unresolved_values.json` (one row per value) and `follow_readers.json`.

## Method

For each of the 83 UNRESOLVED sites, the unchanged M26 explorer is re-run with a hook that collects **every** global store of the value, not just the first. The tool refuses unless the events equal the M26 record.

**Store addresses.** Each store's address is evaluated by the M27 straight-line checker. When it is exact, a whole-image sweep lists the loads whose exact footprint covers the same bytes.

**Readers.** Each such reader's destination register is tainted and explored forward with the same explorer (depth 4).

## Results

| | Count |
|---|---|
| Values | 83 |
| Dereferenced on an explored path | **0** |
| Used as a pointer (evidence) | 0 |
| Reasons (a value can have several) | STORED_GLOBAL 65, UNRESOLVED_CONTROL 35, FRAME_LOST 14, ADDRESS_ESCAPE 7, STORED_STACK_PUSH 4, DEPTH_LIMIT 3 |
| Global store sites | 92: 37 at exact addresses, 55 not exact |
| Exact stores with an exact-address reader | **37 of 37** |
| Distinct readers followed | 8: **5 proven non-pointer**, 3 unresolved, **0 dereferenced** |

## Status

All 83 stay **UNKNOWN**.

- A stored value has readers, and some readers are unresolved.
- Non-exact stores and readers that are indirect, DMA-driven or computed at run time are not covered.
- No value is shown to be harmless in every use.

**0x10BB480 ("A:\")** stays UNKNOWN: ADDRESS_ESCAPE through `bl 0x10ae438`. A synthetic use of 0x5C3A41 as a base is flagged as an overlap.

**DMA.** None of the 83 values was found written to an MMIO register as a constant (MMIO census, Gate 2). Run-time DMA descriptors are not analyzed, so this is no evidence that they are not DMA addresses.
