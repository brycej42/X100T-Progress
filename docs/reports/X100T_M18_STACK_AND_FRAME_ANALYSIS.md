# X100T milestone 18: stack and frame analysis

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

M18 distinguishes a stack-slot **address** (sp/fp-relative) from a **pointer value stored in** a stack slot. Stack-slot content is not modelled, so a spilled-then-reloaded pointer reloads as TOP. SP/FP are not pinned to a concrete value, so sp/fp-relative access bases are UNKNOWN (never falsely NO_OVERLAP). SP deltas, push/pop, frame-pointer aliases (`mov r7,sp`) and stack escape are **not** precisely tracked in M18 — escaped stack objects and caller-owned buffers are conservatively UNKNOWN. This is the sound, imprecise choice; a precise stack-object model is OFFLINE-REMAINING. Control: `tests/test_m18_controls.py::test_argument_base_is_unknown_not_safe`.
