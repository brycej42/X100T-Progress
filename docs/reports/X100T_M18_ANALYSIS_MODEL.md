# X100T milestone 18: analysis model

*X100T research and development by Bryce Joles.*

2026-11-12. The full model statement required for every M18 proof. **HOST STATIC ANALYSIS. No camera.**

| Model element | M18 choice |
|---|---|
| Firmware hash | `8c84b29e…f3dd3d` (fail-closed) |
| Decoder | Capstone 5.0.7 ARM; independent reference decoder (`reports/m17_tools/m17_fixture_oracle.py`) for fixtures |
| Instruction population | canonical **286,968** non-PC-base memory accesses (PC-base = literal load, excluded) |
| ISA state | ARM only (`firmware.json` "ARMv7 ARM state"); Thumb not assumed |
| CFG | intra-function blocks split at branches/targets; worklist fixpoint + widening |
| Function boundaries | split at `push`/`stmdb sp!,{…lr}` (heuristic) |
| Entry state | arguments r0–r3 = TOP at function entry |
| Call model | `bl`/`blx` havoc caller-saved; r0 set from a one-pass exact return summary when available, else TOP |
| Memory model | immutable-firmware loads (from an EXACT address in a read-only resident region) read the image word; mutable/unknown loads → TOP |
| Interrupt model | none (async writers → loaded pointers from such memory stay TOP) |
| DMA model | none (DMA destinations caller-supplied / UNKNOWN) |
| Endian | little-endian (for firmware word reads only) |
| Alignment | not assumed; full byte footprint tested |
| Wraparound | 32-bit modular (`interval_domain`) |
| Mutable memory | loads from mutable RAM → TOP (join of unknown writers) |
| Unsupported instructions | LDM/STM/LDRD partial element effects not individually modeled → UNKNOWN |
| Unsupported control flow | indirect calls/branches → caller-saved havoc, UNKNOWN result |
| Widening | interval growth → TOP |
| Points-to limit | immutable-firmware only; no general points-to for mutable globals |
| Context sensitivity | **functional summaries with callsite-specific r0 instantiation**, 1-level (exact-return only); no k-call-string |

Proof wording used: "**NO_OVERLAP under the M18 abstract machine and stated assumptions**", never "physically safe".
