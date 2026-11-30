# X100T milestone 32: memory-safety audit (Gates 1–5)

*X100T research and development by Bryce Joles. Emulator, native memory watch and EXR II SoC catalog by Jake Teton-Landis (FujiMod, GPL-2.0; fork pinned at `8ecd0309`, read only, nothing copied). Language-font bank by Christopher Rudmin.*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.**

The candidate is [0x4D0000, 0x600000), 1,245,184 bytes. The language bank [0x600000, 0x640000) lies above it and is watched as a control.

## Gate 1: whole-candidate write coverage

Tool: `reports/m32_tools/scenarios_full.py`. Records: `reports/m32-prov/scenarios/`.

These are stock-only sessions: no mod anywhere in RAM. The native watch covers [0x4CF000, 0x641000): the whole candidate, one page on each side, and the bank. A write that touches any candidate byte, including one that straddles 0x4D0000 or 0x600000, counts as CANDIDATE. All inputs are native keys. Menu rows come from the checked x100t-111 menu facts:

- setup tab = root row 8;
- LANGUAGE = setup row 2 (node 0xaa53c0, 35 rows);
- WIRELESS SETTINGS = row 15.

| Stage (main session) | Records | Candidate bytes | Other writes |
|---|---|---|---|
| Boot | 4 | **0** | bank 0x600000 and 0x620000; edge blocks 0x4B0000 and 0x640000 |
| Menu walk (40 rows) | 1,186,973 | **0** | — |
| Photo | 73,192 | **0** | — |
| Extended playback | 143,297 | **0** | — |
| Film bracket | 8,442 | **0** | — |
| Photo after bracket | 73,150 | **0** | — |
| Language change (0 → 0x0d) | 477,780 | **0** | bank reload, 0x40000 bytes |
| Language restore (0x0d → 0) | 473,601 | **0** | bank reload, 0x40000 bytes |
| Wireless settings page | 519,138 | **0** | — (page captured: `wireless-settings-panel.png`) |
| WLAN key | 0 | — | **NOT-EXERCISED**: the transport refuses it ("Physical key lacks one checked body input: WLAN") |
| Card eject | 0 | **0** | the session stops: "supply off: power hold FFF88084 bit 0 released" (the modeled battery/card door) |
| Movie (separate session) | 18,728 | **0** | **NOT-EXERCISED**: refused, "warp geometry exceeds packed422 endpoint law" |

No stage had a watch violation in the stock sessions.

### Positive controls

| Control | Result |
|---|---|
| Device (DMA) writes | The bank loads appear as `model-bus-write` in every session |
| DMA into the candidate (harness RAM patch, session `patched-language`) | All 35 language rows were patched to destination 0x5E0000, 2 blocks, then the language was changed. The watch reports **0x20000 CANDIDATE bytes at 0x5E0000** plus 0x20000 in the bank. The patch is recorded in the report |
| CPU stores into the candidate (mod loaded by design, runs `m32-page-*-c5-full`) | ≈6.86 MB of stores from mod code (PCs from 0x4D0810) across 59 pages. The watch hit its 2,000,000-record bound, so it records saturation; the stores are seen |
| Boundary classifier | Unit tests: straddles at 0x4D0000 and 0x600000 count as CANDIDATE |

### Edge finding

The candidate is bordered by run-time loads with **zero margin**:

| Site | Observed in boot | Blocks | Writes |
|---|---|---|---|
| F16 `0x94e23c` | r2 = 0x130000, 29 blocks | 29 | [0x130000, **0x4D0000**) |
| F19 `0x94e350` | r2 = 0x640000, 5 blocks | 5 | [0x640000, 0x6E0000) |

Both take destination and length from an entry returned by `0x920974(id)`. That function searches 0x24-byte descriptors through the pointer at `0x8A0000`, which is RAM filled at run time. Destination is `[e+4]` and blocks are ceil(`[e+0x18]` / 0x20000). The descriptor's source has not been traced, so both stay **UNKNOWN**. One more block from F16 would write 0x4D0000–0x4EFFFF. Records: `reports/m32-prov/reader-trace/trace.json` (24 sites and the reader entry observed read only).

## Gate 2: flash→RAM sites (strict ledger v2)

Tool: `reports/m32_tools/flash_ledger_strict.py`. Record: `reports/m32-prov/flash_ledger_strict.json`.

| Category | Sites |
|---|---|
| OVERLAP_RETAINED | **0** |
| UNKNOWN | **12** (11 from M31, plus F03) |
| EXACT (value in r2 at the call, strict) | 6 |
| BOUNDED_OUTSIDE | 1 (F10, within [0xc60000, 0xc90000)) |
| LANGUAGE_BANK / FONT_BANK / FIXED_OTHER | 1 / 1 / 1 |
| TABLE_ROWS_DISABLED | 1 |
| WRAPPER | 1 |

**Correction of M31.** F03's EXACT relied on r4 surviving two calls whose callees fail the callee-save audit. F10 has a branch target between `movw` and `movt`. M31's supporting test accepted any nearby movw/movt pair, and `test_value_that_must_survive_a_call_is_not_exact` now pins that shape.

In the boot trace, F03 did write to 0x449c4000 (26 blocks). That is observation, not proof.

**Ascending fill.** For EXACT starts with unknown length (F04), the ledger places the write above the candidate. That assumes the reader fills upward. Evidence: every recorded reader write is ascending, in whole blocks. This is emulator evidence, not a device proof.

**Language bank.** All 35 rows target [0x600000, 0x640000). A dynamic change and restore wrote exactly 0x600000 and 0x620000 each time (r2 = 0x600000, 2 blocks, called from 0x919bbc).

## Gate 3: register writes and DMA

- **The 15 candidate-valued register pairs recur** in every M32 stock session. They coexist with 0 candidate writes **in the emulator model**. All 15 stay **UNKNOWN** (see `X100T_M31_REGISTER_AUDIT.md` for formation).
- **DMA masters** (`reports/m32-prov/dma_masters.json`, from the catalog, SHA-256 `c7e37255…`):
  - 3 DMA blocks (`memory-dma`, `memory-dma-1`, `audio-dma`);
  - 26 other bus-capable blocks;
  - 8 DMA maps.
- **`dma-map-01`** (identity [0x4000, 0x20000000)) and **`dma-map-02`** (0x40000000 alias of DRAM) **cover the whole candidate**. In this model no address window keeps a master out. Destinations come from each master's registers at run time.
- **Value mutation: NOT-EXERCISED.** Altering a device register mid-run would need program-driven intervention, which the emulator forbids. No SoC documentation is available (OFFLINE-REQUIRED).

## Gate 5: pointers and ABI

| Item | Result |
|---|---|
| The 46 values | Reproduced with M30's explorer, unchanged (`reports/m32_tools/values_repro.py`): **83 rows, 0 differences**. 1 bounded / 44 UNKNOWN / 1 UNSAFE_ESCAPE. No independent per-value method exists yet; this is a reproduction, not a second method |
| `0x10BB480` | Still ADDRESS_ESCAPE only (the slot address of 0x5c3a41 escapes); never promoted |
| Held ABI sites | 1,028 UNKNOWN; 301 AAPCS-only, never promoted |
| Mutation tests | AAPCS-only load through a clobbered base is refused by STRICT; F03 shape refused; both have positive counterparts that verify without the call. A safe base widened across 0x4D0000, 0x600000 or the 0x40000000 alias is OVERLAP |

## Result

0 candidate writes in all exercised stock stages. 12 UNKNOWN flash sites, two of which border the candidate exactly. 15 UNKNOWN register writes. DMA maps that reach the candidate. 44 UNKNOWN values plus 1 UNSAFE_ESCAPE. 1,028 held sites. **No safe region.**
