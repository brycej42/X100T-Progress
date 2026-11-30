# X100T milestone 19: DMA and external writers

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS of code; hardware DMA/cache behavior is PHYSICAL-BLOCKED. No camera.**

## Why this bounds the whole analysis

M19's soundness rests on: a memory object can be written by an **unknown writer** the static model does not see. Three classes:

| Writer class | Modeled? | Effect on an object it may touch |
|---|---|---|
| Another CPU function (indirect store, unresolved target) | partially (indirect store havocs) | TOP |
| Interrupt / RTOS task context switch | no | TOP |
| **DMA engine / bus master** | no (hardware) | TOP |

Because DMA can write RAM with no CPU instruction at all, **no mutable RAM object can be proven immutable by code analysis**. This is the fundamental reason LOADED_POINTER_TOP (168,183 = 81% of UNKNOWN) cannot be driven to NO_OVERLAP offline: a pointer loaded from such an object is TOP.

## SD / descriptor status (from M18, unchanged)

SD bit-30 alias = ALIAS_TRANSFORMED_POINTER; physical identity UNKNOWN. Controllers separated (CPU/alias/descriptor/bus/physical). No descriptor proven to target the candidate; none proven not to.

## Conclusion

External writers keep the mutable-memory residual **sound-UNKNOWN**, not resolvable. This is the correct conservative outcome and a direct reason the candidate stays unverified. **PHYSICAL-BLOCKED** for hardware confirmation.
