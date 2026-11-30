# X100T_M19_STACK_MODEL — X100T milestone 19

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

Stack: sp/fp-relative access bases are distinguished from stored pointer values but not pinned to a concrete value -> UNKNOWN (never falsely NO_OVERLAP). SP deltas, frame-pointer aliases, slot identity, and escape are designed but implemented conservatively (TOP). An escaped stack address (stored globally, passed to an unknown callee, returned, DMA-visible) retains no local-only assumption. Control: argument/stack bases are UNKNOWN, tested in tests/test_m19_controls.py.
