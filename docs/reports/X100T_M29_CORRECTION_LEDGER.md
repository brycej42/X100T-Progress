# X100T correction ledger (through milestone 29)

*X100T research and development by Bryce Joles.*

Every earlier claim that was later withdrawn or corrected, with the milestone that corrected it. Earlier reports are left unchanged; this ledger is where the corrections are recorded.

| # | Earlier claim | Correction | Corrected in | Evidence |
|---|---|---|---|---|
| 1 | M14–M28: the candidate is [0x4D0000, 0x640000) | **[0x600000, 0x640000) is stock-used**: the NAND language text bank, loaded by DMA. The candidate is [0x4D0000, 0x600000), still unproven. | M28 found, M29 formalized | `hazard_language_bank.json`, `table_copy.json`, `watch-memory` |
| 2 | M18–M28: "0 definite / 0 possible overlap" in the candidate | Instruction-level census only. It cannot see table- or descriptor-driven DMA. Re-stated for [0x4D0000, 0x600000) together with the table model and the watch. | M28/M29 | this report |
| 3 | M15/M16: SD host at `0xfff44000` / `0xfff48000` | The SD card host is **SDHCI `0xfff50000`**. `0xfff44000` is still-processor-6 and `0xfff48000` is image-combination. | M28 | `mmio_census.json` |
| 4 | M15: `0x94ca88` / `0x94cbcc` are "SD storage" routines | NAND routines (flash offsets, updater flag `0xb66c9c`) | M28 | `X100T_M28_DMA_INVENTORY.md` |
| 5 | M18–M25: NO_OVERLAP counts | 5,233 sites withdrawn (unsound transfer function) | M26 | `recount_attribution.json` |
| 6 | M18, M20: "the analysis does not assume AAPCS" | It does; stated explicitly | M26 | `transfer_v2.ASSUMPTION` |
| 7 | M20–M26: LDM/STM laid out as increment-after | Direction fixed in oracle v3; 0 census sites changed | M27 | `block_direction_summary.json` |
| 8 | M26 (first report): 90 candidate values proven non-pointer, 0x10BB480 included | 77 proven, 83 unresolved; 0x10BB480 unresolved | M26 | `pointer_scope_ip_sites.jsonl` |
| 9 | M25: boot+overlay effects 1,643,998 | 1,641,998 | M26 | `recount_summary.json` |
| 10 | M24: "no candidate pointer forms" | Not supported | M25 | M25 reports |
| 11 | M28: language table rows start at `0xaecfb0` | Rows start at **`0xaecfb8`** (flash, blocks, destination). The 35 destinations are unchanged. | M29 | `table_copy.json` |
| 12 | M28 brief: Jake's checkout "clean" | 20 pre-existing modified entries, 0 untracked | M28 | `records/m28-end/status.txt` |
| 13 | M29 brief: cursor `0x1350` is the dial's cursor | `0x1350` is the menu **active** flag. The row is cursor +0x8, and the Q film tile is separate. | M29 | `test_m27_menu_abi.py` |
| 14 | M27 checker: `svc` was not treated as a call | Fixed; 0 results changed | M28 | `test_svc_is_a_call_for_the_strict_checker` |
| 15 | `records/m26-end/sources.sha256` | Written with CRLF; strip `\r` to verify. Left unchanged. | M27 | `X100T_M27_HANDOFF.md` |
