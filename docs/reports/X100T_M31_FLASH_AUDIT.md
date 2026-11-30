# X100T milestone 31: flash→RAM ledger (Gate 1)

*X100T research and development by Bryce Joles. Font-bank location first published by Christopher Rudmin (a private upstream change).*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.** Candidate: [0x4D0000, 0x600000) (`reports/m29_tools/regions.py`).

## The ledger

| Item | Location |
|---|---|
| Tool | `reports/m31_tools/flash_ledger.py` |
| Record | `reports/m31-prov/flash_ledger.json` (schema `m31-flash-ledger-1`) |
| Sites | the 24 reader call sites of `reports/m29-prov/table_copy.json` |

The ledger has **one row per call site** and exactly one category per row. Every call chain ends at the NAND reader `0x94cc64`, either directly or through the wrapper `0x94cd3c`.

Table rows are re-read from firmware words on every build. A patched word therefore changes the result, which the metamorphic tests use.

| Category | Sites | Members |
|---|---|---|
| OVERLAP_RETAINED | **0** | — |
| LANGUAGE_BANK | 1 | F18 `0x94e2f4`: loader 0x94e248, table `0xaecfb8`, 35 rows, all within [0x600000, 0x640000) |
| FONT_BANK | 1 | F20 `0x94e394`: `flashloader_overlay_action` 0x94e35c, table `0xaed180`, 7 rows within [0x6e0000, 0x840000) |
| FIXED_OTHER | 1 | F23 `0x94e498`: 0x94e444, table `0xaecf94`, 3 rows within [0x840000, 0x8a0000) |
| TABLE_ROWS_DISABLED | 1 | F17 `0x94e2b4`: the font path of 0x94e248 (map `0xaed1d4` → rows `0xaed260`, stride 16); 0 of the 35 mapped rows are enabled |
| EXACT | 8 | F03/F04 `0x94d3cc`/`0x94d41c` → `0x449c4000` (physical 0x49c4000, unknown length, above the candidate by monotonicity); F07, F09, F10, F12 and F13 → `0xc6c0e0` + 1 block; F15 `0x94e1e8` → `0x290c800`, 0 blocks |
| WRAPPER | 1 | F01 `0x94cd50` (inside 0x94cd3c; forwards its caller's destination) |
| RUNTIME_UNKNOWN | 11 | 8 argument destinations (0x94d208, 0x94d56c, 0x94d6ec, 0x94de5c, 0x94e138, 0x94e3a4, 0x94e404, 0x94f944); 3 object fields (`[r4+4]` at 0x94d4e0; `[obj+4]` from `0x920974(3)` at 0x94e23c and 0x94e350) |
| **Total** | **24** | |

**Stated assumption (from M30).** The reader fills upward and a transfer is under 128 MiB. This is why a destination physically at or above 0x600000 cannot reach the candidate. It is used only for F03/F04.

## Reconciling M30's counts

M30's text mixed two units, sites and modeled rows. The M30 record `reports/m30-prov/nand_model.json` holds **64 rows**:

| Kind | Rows |
|---|---|
| Table rows, language hazard | 35 |
| Table rows, font | 7 |
| Table rows, other fixed | 3 |
| Argument rows above the candidate (0x426fe000) | 2 |
| Exact rows | 2 |
| UNKNOWN (11 argument rows + 3 object rows) | 14 |
| Wrapper | 1 |
| **Total** | **64** |

The M30 report's own table sums to 64 (45 + 13 + 3 + 2 + 1), but its text said **59**. The brief's "35+7+3+5+14" put the wrapper into the "5". The correct split is **35 + 7 + 3 + 4 + 14 + 1 = 64**.

The M31 site ledger and the M30 row model are different units: one row per site against one row per (site, caller). Both have 0 rows in the candidate.

M30 also printed the physical address of `0x449c4000` as `0x9c4000`. The model computes **`0x49c4000`**. Both are above the candidate, so no conclusion changes. Both errors are logged in the corrections table in `X100T_M31_HANDOFF.md`.

## The language bank reloads at run time

This corrects the brief's boot-only assumption.

- 0x94e248 has two direct callers, `0x919bb8` and `0x9dc3c0`.
- At `0x919bb0`/`0x919bb4`, 0x919bb8 compares the requested language with `0xc69d0c` and skips with `beq` only when it is unchanged. A language change therefore re-runs the loader.
- Every reload targets the same 35 rows in [0x600000, 0x640000), the excluded bank. It never targets the candidate.

Test: `test_language_bank_reloads_on_language_change`.

## Hazard tests (`tests/test_m31_gates.py`)

| Test | Checks |
|---|---|
| `test_ledger_has_24_mutually_exclusive_sites` | count, uniqueness, every chain ends at 0x94cc64 |
| `test_ledger_rebuild_from_firmware_matches_the_record` | a rebuild from firmware words equals the record |
| `test_patched_language_row_into_the_candidate_is_flagged` ×3 | row 9's destination patched to 0x5C0000, 0x4D0000 or 0x5E0000 gives OVERLAP_RETAINED |
| `test_patched_font_map_enabling_a_row_into_the_candidate_is_flagged` | enabling a disabled font row with destination 0x5A0000 gives OVERLAP_RETAINED |
| `test_runtime_destination_forced_into_the_candidate_is_flagged` | a synthetic caller passing 0x5C0000 is evaluated to OVERLAP_RETAINED, and to UNKNOWN_LENGTH_MAY_REACH with unknown length |
| `test_exact_sites_are_in_the_instructions` ×2 | `0x449c4000` and `0xc6c0e0` are built by movw/mov + movt before the call |

## Result

**0 sites reach the candidate.** 11 sites are RUNTIME_UNKNOWN; their destinations are formed at run time and are not proven. This is not a proof that the candidate is free of flash reads.
