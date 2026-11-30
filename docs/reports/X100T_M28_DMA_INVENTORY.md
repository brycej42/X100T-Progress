# X100T milestone 28: DMA and memory-writer inventory (Gate 2)

*X100T research and development by Bryce Joles. Block identities from FujiMod's EXR II SoC catalog by Jake Teton-Landis (GPL-2.0; `fujimod/catalog/soc/exr2/soc.json` at the submodule pin `8ecd0309`). SD0 location first reported by andywot (a private upstream change).*

2026-11-18. **NO SAFE REGION VERIFIED. No camera.**

## 1. Headline: a stock writer inside the stated candidate

**Finding.** Stock X100T 1.11 loads a language text bank from NAND into **[0x600000, 0x640000)**, the top 256 KiB of the stated candidate [0x4D0000, 0x640000).

| Evidence | Detail |
|---|---|
| Static | Load table at `0xaecfb0`, referenced at `0x94e2d0`. 35 of its 38 rows are (2 pages of 0x20000, destination `0x600000`, flash offset). The loader call is `0x94e2f4: bl 0x94cd3c`, with r1 = destination and r2 = flash offset, beside `flashloader_overlay_action` (`0x94e35c`). |
| Emulator, stock only | `reports/custom-run/m28-cand-purestock`: `still_effects --control` **without `--native`**, so no harness install, no card and no shot. All 64 pages of [0x600000, 0x640000) hold UTF-16 menu text with self-relative pointers. **[0x4D0000, 0x600000) is all zero.** |
| Census | 0 definite and 0 possible overlaps. The destination is a table word loaded at run time, so the instruction-level census sees an UNKNOWN base. This is a concrete instance of "0 definite overlap is not safety". |

Records: `reports/m28-prov/hazard_language_bank.json` and the pure-stock run. Test: `test_language_bank_hazard_is_recorded_from_firmware`.

**Consequence.** [0x600000, 0x640000) is **not free**. What remains of the candidate is [0x4D0000, 0x600000), the same as upstream's mod region in public facts. It is **still not proven safe**.

Our own emulator harness places code and data in [0x4D0000, 0x600000): the film adapter at `0x4d0000`, film-menu data at `0x510000`, mod code at `0x5a0000` and state at `0x5f0000`. Harness runs therefore cannot show stock behavior there; only the pure-stock run can.

## 2. Correction to M15/M16: the SD host

- **M15/M16 said:** "SD host controller `0xfff44000` / `0xfff48000`".
- **The catalog says:** `0xfff48000` is `image-combination` and `0xfff44000` is `still-processor-6`.
- **X100T code shows the SD card host at `0xfff50000` (SDHCI).** `0x97db50: mvn r3,#0xaf000` gives `0xFFF50FFF`, then `ldr [r3,#-0xfdb]` reads `0xFFF50024` (present state); test `test_sd0_present_state_read_is_an_mvn_construction`.
- **Why the old scan missed it.** M15 scanned movw/movt pairs only, and this address is built with `mvn`.
- **The M15 "storage" routines** `0x94ca88`/`0x94cbcc` are NAND routines (flash offsets, updater flag `0xb66c9c`), not SD.

## 3. MMIO reference census (static)

Tool: `reports/m28_tools/mmio_census.py`; record `reports/m28-prov/mmio_census.json`.

**Method.** One forward sweep per executable unit with the M27 straight-line evaluator, so `mvn`, movw/movt, arithmetic and literals are all followed. **64 MMIO pages** are referenced, each tallied by reads and writes and named from the SoC catalog.

**DMA-capable masters** (catalog kinds `dma`, sd, nand, usb, imaging, display, jpeg/avc):

| Master | Base | X100T references (R/W) | Destination control |
|---|---|---|---|
| Memory DMA (and memory-dma-1) | `0xfff02000`, `0xfff02300` | 3 / 12 | run time; **UNKNOWN** |
| Audio DMA | `0xfff02040` | (same page) | run time; UNKNOWN |
| SD card host (SDHCI) | `0xfff50000` | 4 / 2 | run time; UNKNOWN |
| SDIO host (Wi-Fi path) | `0xfff51000` | 4 / 3 (overlay 4b) | run time; UNKNOWN |
| NAND | `0xfff52000` | 55 / 39 | table-driven. **Writes [0x600000, 0x640000)** (§1) |
| USB core/PHY | `0xfff54000`/`55000` | 2 / 0, 12 / 26 | run time; UNKNOWN |
| Image input/output, statistics, still processors, raw conversion, decompressor, combination, scaler, warp, transfer | `0xfff10000`–`0xfff65000` | many (see record) | run time; UNKNOWN |
| JPEG encoder/decoder, AVC codec | `0xfff62000`, `0xfff63000`, `0xfff60000` | 4 / 23, 8 / 17, 165 / 118 | run time; UNKNOWN |
| Display scanout, formatter, graphics, HDMI | `0xfff69000`–`0xfff78000` | many | run time; UNKNOWN |

**Constant candidate address written to MMIO: none.** No store writes a constant in [0x4D0000, 0x640000), or its DMA alias, into an MMIO register. Destinations computed at run time are invisible to this census, so this is **not** evidence of absence.

**Address mapping.** The catalog's `dma-map-02` maps device address `0x40000000` onto DRAM physical 0. A DMA master can therefore reach the candidate as `0x404D0000…`. The census checks both forms.

## 4. Emulator check (Gate 2 step 3)

| Run | Mode | Candidate result |
|---|---|---|
| `m28-cand-purestock` | stock only | §1 |
| `m28-cand-nocard` | control + harness | pages identical to pure stock outside the harness's own placements |
| `m28-cand-shot` | control + harness, a JPEG written to the virtual card | pages identical to pure stock outside the harness's own placements; 13 bytes differ, all in the harness's film-adapter page `0x4d0000` |

**What this shows.** In emulation, the SD write path for one shot did not touch the candidate outside our own pages.

**Limits.**

- It covers one boot, one shot and the English default.
- Other languages load other rows of the same table. All 35 rows of that table target `0x600000`; the font bank (a private upstream change) targets `0x6e0000`.
- Device models write only where firmware tells them, so this is no evidence about real DMA engines.

## 5. Other peripherals

| Peripheral | Status |
|---|---|
| Wi-Fi (MT5931 over SDIO, `0xfff51000`; overlay 4b) | UNKNOWN |
| Audio DMA | UNKNOWN |
| USB | UNKNOWN |
| HDMI | UNKNOWN |
| AVC codec | UNKNOWN |
| Face detector, phase detection, statistics engines (write their results to memory) | UNKNOWN |

No peripheral is treated as inactive.

## Outcome

Every region, including what remains of the candidate, stays **NOT_PROVEN** and **PHYSICAL-BLOCKED** in the safety case. **[0x600000, 0x640000) is now a known stock-used region.**
