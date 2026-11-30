# X100T milestone 29: memory safety: narrowed candidate, table-driven DMA, writers, ABI (Gates 1, 2, 4, 5)

*X100T research and development by Bryce Joles. SoC block names from FujiMod's EXR II catalog (Jake Teton-Landis, GPL-2.0; read in place, not copied).*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.**

## Gate 1: the candidate is [0x4D0000, 0x600000)

`reports/m29_tools/regions.py` is now the single definition:

| Region | Range | Bytes | Status |
|---|---|---|---|
| RETAINED | [0x4D0000, 0x600000) | 0x130000 = 1,245,184 | the candidate, **unproven** |
| EXCLUDED | [0x600000, 0x640000) | 0x40000 = 262,144 | **stock-covered hazard**, never safe |
| RETIRED | [0x4D0000, 0x640000) | — | the M14–M28 candidate, kept so old records reproduce |

`classify()` reports a range touching the retained interval as OVERLAP_RETAINED, a range touching only the bank as STOCK_COVERED_HAZARD, and anything else as OUTSIDE. Seven boundary tests cover it.

**Census on the narrowed interval.** `retained_census.py` runs oracle v3 + CFG v2 + transfer v2, with only the interval changed. Records: `reports/m29-prov/retained_census.json`.

| Population | Sites | Control (retired) | Retained | Excluded |
|---|---|---|---|---|
| Main | 624,796 | NO 84,972 / UNK 539,824 | **identical** | identical |
| Boot + overlays | 558,682 | NO 27,128 / UNK 531,554 | **identical** | identical |

- The control reproduced the recorded census.
- Retained: **0 definite, 0 possible.** Transitions are only NO→NO and UNK→UNK, so narrowing is monotonic.
- The classes are identical because every v2 site is either a TOP base (UNKNOWN for any interval) or NO_OVERLAP for the whole old range.
- `test_interval_switch_changes_classification_of_an_exact_access` shows the switch itself works: an exact access at 0x620000 is OVERLAP / NO_OVERLAP / OVERLAP across the three intervals.
- Analyzer-only upgrades stay PENDING_WITNESS as before: 1,028 sites, counted UNKNOWN in the ledger (main NO 84,147 / UNK 540,649; boot+overlays NO 26,925 / UNK 531,757).

**Conservation.** Sites and effects are the same population in every arm; the per-interval class sums equal the site totals (test). The brief's "total candidate bytes = sum of site widths" is not a census identity: sites are instructions, and their footprints do not tile the candidate. The identities used are site and effect conservation per population.

## Gate 2: the table-driven copy, modeled independently

`reports/m29_tools/table_copy.py` shares no code with the census. Records: `reports/m29-prov/table_copy.json`.

**The loader.** `0x94e248(language)` rejects index > `0x22` (35 languages). It reads:

- the **text row** at `0xaecfb8 + 12·i`: (flash, blocks, destination);
- the **font row** via `0xaed1d4[i]` → `0xaed260 + 16·k`: (flash, blocks, destination, enabled).

Both are passed to `0x94cd3c(flash>>17, blocks, dest, 0)` → NAND reader `0x94cc64`. A block is 0x20000 bytes.

**Results:**

- **Text: 35 rows, all 2 blocks to [0x600000, 0x640000).** Region STOCK_COVERED_HAZARD for all 35; **none touches the retained candidate**.
- **Font: 35 rows**, enabled = 0 in every row, so this path loads none. a private upstream change font bank is loaded by another routine.
- **Emulator corroboration** (`watch-memory`): exactly two device writes (`model-bus-write`, i.e. DMA) of 0x20000 each, at 0x600000 and 0x620000.
- **Every NAND-reader call site (24):**
  - 5 exact, all outside the candidate: four to [0xc6c0e0, 0xc8c0e0) and one to 0x290c800 with length 0;
  - 1 exact destination with unknown length (`0x449c4000`, outside);
  - 18 with run-time destinations. Two of those are the modeled language loads, so **16 stay UNKNOWN**. They are table- or descriptor-driven like the language load; M30 should model them the same way.

**Hazard tests** (`test_m29_gates.py`):

- a patched text row to 0x5E0000, or straddling 0x600000 → OVERLAP_RETAINED;
- a row ending exactly at 0x4D0000 → OUTSIDE;
- one word into the candidate → OVERLAP_RETAINED;
- an enabled font row into the candidate → OVERLAP_RETAINED, and disabled → NOT_LOADED;
- the live image's 35 rows and the `cmp r0,#0x22` bound are read from firmware.

**Status of the previous "0 / 0".** It stays true at the instruction level, but it was **incomplete**: it could not see this DMA. The excluded bank is now an explicit hazard. The retained interval has no modeled table-driven write; 16 reader calls remain UNKNOWN.

## Gate 4: hardware map and writers

**Hardware map (corrected in M28).**

- The SD card host is SDHCI at `0xfff50000`.
- `0xfff44000` and `0xfff48000` are still-processor-6 and image-combination, not SD.
- DMA-capable masters (memory and audio DMA, SD, SDIO, NAND, USB, imaging, JPEG/AVC, display) all have run-time destinations: **UNKNOWN**.

**Emulator write watch** (`watch_session.py --no-functions`; stock only, from the first instruction; boot, photo, playback, menus):

- **0 writes in [0x4D0000, 0x600000)** across 57,559 watched accesses.
- 262,144 bytes written to the bank, all by DMA.

**Sentinel** (`sentinel_m29.py`): 0 changed words in the retained candidate after boot, photo and playback.

**Refused by the emulator** (recorded, not worked around):

- card eject (the modeled power-hold line drops);
- the Wi-Fi button (no checked body input in our key facts);
- language switching (no checked menu path in this harness; the table model covers all 35 languages statically);
- movie mode (not exercised).

**Candidate-valued MMIO writes: 15 distinct register/value pairs** in imaging, statistics, decompressor and still-processor blocks (for example `0xfff4303c ← 0x5000a0` ×642).

- 2 were previously inferred to be packed fields (M18 forensics).
- 13 are new and unanalyzed.
- The emulator shows the candidate untouched during these writes, but a device that read one as an address would be unmodeled. **UNKNOWN; listed for M30.**

## Gate 5: calling-convention soundness

**The 51 callees that failed the M28 structural audit:**

- **40 reach an indirect call.**
- **10 reach `svc`.** The run-time SVC vector is `0x401b4` (from a stock-only peek of the vectors).
  - `svc #0` executes `bx r0` (a privileged call to a caller-supplied function), which cannot be bounded statically.
  - Any other immediate saves r0–r11 and calls a handler with r0 = 2 and r1 = sp, apparently a fault or dump path.
- **1 has a register-bounded switch.**
- No static proof was possible for these.

**Emulator trace** (`preservation_trace.py`, instruction points at entries and at the 2,475 return sites):

- 28 of the 51 callees were reached;
- **14,698,654 entry/return comparisons**;
- **0 violations** of r4–r11 or sp.

That covers observed paths only, so it is evidence and not proof. **0 sites promoted.**

**Instrument notes.**

- The native `function_watch` crashed the emulator when given all return sites (exit 139, twice; logs kept).
- Its `returned` record holds only (instructions, r0), so it cannot test preservation. The instruction-point observer was used instead.

**Held sites, unchanged:**

| Category | Count |
|---|---|
| STRICT NO_OVERLAP | 0 |
| AAPCS_CONFIRMED | 301 |
| …all crossed callees structurally audited | 184 |
| Ledger status | UNKNOWN for all 1,028 |

**Negative controls** for the auditor (M28) cover a clobbered callee-saved register, a stack imbalance, a save-slot store, an indirect call, an `svc`, recursion and an unbounded switch.

## Summary

| Item | Status |
|---|---|
| [0x600000, 0x640000) | **excluded, stock-covered hazard** (static table plus DMA observed) |
| [0x4D0000, 0x600000) | 0 definite / 0 possible (instruction level); 0 modeled table writes; 0 emulator writes in one English session. **Not proven safe**: 16 run-time NAND reads, all other DMA masters, 15 candidate-valued MMIO writes, 1,028 held sites, 46 unresolved values in the region, interrupts, allocator and cache all remain UNKNOWN. |
