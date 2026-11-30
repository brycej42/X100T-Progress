# X100T milestone 18: abstract memory model

*X100T research and development by Bryce Joles.*

2026-11-12. The store/load model. **HOST STATIC ANALYSIS. No camera.**

## Objects

| Object class | Load behavior |
|---|---|
| Read-only firmware image (resident code/data regions) | load returns the **actual image word** (immutable points-to) |
| Mutable RAM globals | load → **TOP** (join of unknown writers) |
| Stack slots | **content** not modelled → load → TOP; stack-slot *address* (sp/fp-relative) is distinguished but unpinned → TOP |
| Allocator pools | no bounded pool proof → TOP |
| MMIO | load → TOP (device value) |
| Unknown address | load → TOP |

## Soundness of the immutable-firmware read

A load `ldr rb,[rt,#imm]` with `rt` an EXACT address inside a resident region reads the firmware byte. This is sound **only under the stated assumption** that those image bytes are not rewritten in the analyzed model by relocation, overlay, DMA or another master. That assumption is recorded (`X100T_M18_ANALYSIS_MODEL.md`); it is **not** a hardware guarantee. If an asynchronous writer could reach the region, the value would have to be TOP — the model assumes the resident image is immutable offline, consistent with prior milestones' sentinel evidence but not a physical proof.

## Partial writes / endianness

The model does **not** retain an exact pointer value across a possibly-aliasing `strb`/`strh`/unknown-width/DMA write to the same object — because mutable-object loads are already TOP, there is no stale exact value to carry. Multi-byte pointer reconstruction from the firmware image uses little-endian (verified for image reads only); for mutable memory, reconstructed pointers stay TOP (endianness of a runtime-written value is not assumed from host order).

## Limitation

This is **not** a full memory-SSA. It is a conservative two-class store (immutable firmware = exact, everything else = TOP). It gains precision only on firmware-constant pointer tables; it is sound by making every other load TOP.
