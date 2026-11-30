# X100T boot, recovery and nonpersistent development feasibility

*FujiMod and the EXR II boot research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Static evidence and earlier emulator runs only. **No camera was operated, no boot file was built, no card was prepared. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

Sources: `X100T_BOOT_RESEARCH.md`, `X100T_RECOVERY_ASSESSMENT.md`, `firmware/x100t/1.11/sd-boot.json` (Jake's generated facts, read only), `reports/memory-forensics/cp15.json` (this milestone), and Jake's notes `research/exr2-usb-boot.md`, `research/exr-xpp-sd-boot.md`, `research/bulk-ram/README.md`, `research/boot-entry-paths.md` (read only).

## Classification

| Mechanism | Class | Evidence |
|---|---|---|
| Loader in the update (256 KiB at RAM 0, SHA-256 `90ecb72c…`) | **CONFIRMED IN X100T STOCK CODE** | Present in the verified DAT; vectors at 0; CP15 setup at `0x18c4`, `0x1a58`–`0x1a90` |
| Kernels `0x40000`, `0xd0000`; application entries `0x9413dc`, `0x10c1f08` | **CONFIRMED IN X100T STOCK CODE** | Load map, `sd-boot.json` |
| Loader MPU table (regions 0–4) | **CONFIRMED IN X100T STOCK CODE** (values); final map **UNVERIFIED** | `reports/boot/mpu-regions.json`; runtime writers below |
| Runtime MPU guard windows (regions 5–7) | **CONFIRMED IN X100T STOCK CODE** | `0x8a0700` writes RGNR, DRACR `3`, DRBAR, DRSR (size `<<1 | 1`, subregion mask `<<8`); `0x8a0724` clears a region. These two routines hold all 8 MPU register writes in the loaded application units; the loader at RAM 0 is not in that scan (`reports/cp15_census.py`) |
| Boot ROM | **UNVERIFIED** for X100T | No X100T ROM capture. The EXR II ROM was captured from X70 (`JASM_A_1`, SHA-256 `4ecedfbf…`); applying it to X100T is a processor-family inference |
| SD boot recognition (`ffsys.bin`, `ffboot.bin`) | **CONFIRMED ON RELATED HARDWARE ONLY** (X70) | `sd-boot.json` marks X100T qualification false with four gaps: storage not redirected, flash-free equivalence not passed, blank storage boot not established, payloads without a RAM destination untransported |
| External-to-RAM ROM loader (`0x80000ac0`, engine `0xfff56000`) | **HYPOTHESIS** for X100T | Jake traced it in the X70's EXR II ROM; transport unidentified even there |
| Diagnostic USB bulk RAM read (FF80 family) | **CONFIRMED ON RELATED HARDWARE ONLY**; X100T callback located statically | Jake's tool lists `x100t-111` tag80 base `0x4e6923c0`, read callback `0x010aa3c8`, decoder `0x010aae20`. It reads RAM; it does not execute code |
| Firmware update path (official DAT) | **CONFIRMED IN X100T STOCK CODE** as a reader; accepting a modified file **UNSUPPORTED** here | An accepted checksum is not evidence of a safe image |
| JIG and DISP/BACK update entries | **CONFIRMED ON RELATED HARDWARE ONLY** (X70 static) | `research/boot-entry-paths.md`; both need the installed application's sections 4 and 5 |
| Service mode exit | **UNVERIFIED** | `research/service-exit/` has no X100T entry |
| Recovery recipe (`fujimod-recovery`, catalog `x100t-111`) | **UNVERIFIED** | Catalog consistent with `sd-boot.json`; never run on X100T |
| Overlay demand loading under MPU guards | **EMULATED ONLY** (behavior); routine **CONFIRMED IN X100T STOCK CODE** | Guard values traced in `reports/boot/guard1`; one prefetch abort at boot |
| Executing mod code from scratch RAM | **EMULATED ONLY** | The emulator executes `0x5a0000` after stock's MPU setup. Loader region 0 is `0x303` (no XN) over 1 GiB; hardware **UNVERIFIED** |
| Nonpersistent code execution on X100T | **BLOCKED** | No X100T path that loads code to RAM without writing flash is established |

## Required questions

| # | Question | Answer | Grade |
|---|---|---|---|
| 1 | Boot stages in the package | Loader (with vectors and CP15 setup), two kernels, resident units 2–5, overlay arena, and one payload with no RAM destination | VERIFIED IN STOCK FIRMWARE |
| 2 | Stages assumed in ROM | Reset, the first flash read of the loader, and any SD or USB ingress | UNKNOWN for X100T |
| 3 | Evidence for X100T SD boot | Only that X100T shares the EXR II family and that Jake's SD packaging facts resolve for it. No X100T ROM, no X100T run | INFERRED |
| 4 | What must work before recovery | For the update path: loader, kernels, application sections 4 and 5 (X70 static, same structure on X100T). For a ROM path: only ROM, card controller and DRAM | INFERRED |
| 5 | A documented nonpersistent execution path | On X70 the SD boot path runs card code without flashing. Diagnostic USB on X70 reads RAM only | UPSTREAM SOURCE FACT for X70 |
| 6 | Does it exist on X100T | Not established | UNKNOWN |
| 7 | Recovery that needs intact internal firmware | The official update entry (DISP/BACK, JIG) and diagnostic USB both run in the installed application | INFERRED from X70 |
| 8 | Failures needing board-level recovery | Loader or kernel damage, damaged flash structures read before any card or USB ingress, or a ROM SD path that does not exist on X100T | INFERRED |
| 9 | Evidence needed for a nonpersistent method | An X100T ROM capture or equivalent; a traced, emulated SD or USB ingress with X100T's ROM; confirmed button entry; a read-only first test whose only effect is observable (LED, USB descriptor); an independent review | Requirement |
| 10 | What needs hardware | ROM contents and entry state, button entry, SD path existence, MPU and cache state on entry, DMA engines the emulator lacks, power behavior | UNKNOWN until measured |

## Order any future plan must keep

1. Capture or obtain evidence of the X100T ROM by a read-only method.
2. Emulate that ROM's ingress with a payload that changes nothing persistent.
3. Separate safety review.
4. Never flashing as a first test of an unverified feature.

None of these steps is authorized by this milestone.
