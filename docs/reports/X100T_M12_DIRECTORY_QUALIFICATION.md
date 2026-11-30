# X100T milestone 12: directory enumeration qualification

*FujiMod's `lib/directory` and its `film_file_id` rule by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Source `mod/x100t_fx_directory.c`; emulated runs at sixteen films (`reports/m12-life/`). Milestone 11 limits: `X100T_M11_DIRECTORY_SCAN_LIMITS.md`.

## Accepted filename rule (VERIFIED IN SOURCE, `fx_card_id`)

A `FUJIMOD/FILMS` entry claims an ID when its name, as stock returns it, is 7 to 12 characters, starts with three digits, and ends in `.JSN` or `.JSO` (any case). The ID is the three digits. IDs 200–215 map to slots 0–15 (film values 24–39); other IDs are ignored; IDs inside the range but beyond the build's slot count are counted as `beyond`. Names longer than 12 characters are ignored before classification.

| Name | Outcome |
|---|---|
| `200.JSN`, `207.JSN`, `200L00.JSN` | Claims its ID |
| `205A.JSN` + `205B.JSO` | Both claim 205 → **duplicated**, both excluded |
| `206.JSN` + `206.JSO` | Same → 206 excluded |
| `216X.JSN`, `199X.JSN` | ID out of range → ignored |
| `2XX.JSN` | Not three digits → ignored |
| `215ZZZZZZ.JSN` (long name) | **New finding**: its 8.3 alias claims 215 and duplicates `215.JSN` (VERIFIED THROUGH EMULATION, `l-bad2`: `duplicated` = `0x8060` = 205, 206, 215) |

## Run `l-bad2` (VERIFIED THROUGH EMULATION)

`bad16.json`: 22 files. Directory report: status 6 (stock's end), seen 23, candidates 19, duplicates 6, ignored 4, beyond 0, claimed `0xffff`, duplicated `0x8060`. Valid films after parsing: `0x7f81` (200, 207–214); 201 (not JSON), 202 (truncated), 203 (unknown base) and 204 (8-entry matrix) are claimed but rejected by the parser (`recipe_status` 9 loaded, 4 rejected). Shots on 200 and 214 match their references at 0 px.

Seen is one more than the file count and ignored is one more than the three bad names. INFERRED: stock reports the long-named file twice, once by its 13-character long name (ignored by length) and once by its alias (claims 215). Which entry is the extra one is UNKNOWN; the outcome does not depend on it.

## Order independence

Duplicates mark the ID as soon as a second claimant arrives, and both files stay out whatever their order (VERIFIED IN SOURCE: `claimed`/`duplicated` bits; `fx_card_file` refuses a duplicated slot). Milestone 11 observed entries in creation order in every run. Host tests in `tests/test_card_discovery.py` cover order: `test_slots_follow_ids_not_order` (four slots) and `test_every_jake_id_has_a_slot_at_sixteen` (reversed listing). `test_sixteen_slots_and_duplicates_do_not_depend_on_order` (added this milestone, four shuffles, host) checks claims, duplicates (205, 215 via an alias-form name) and ignored names in any order.

## Bound and errors

| Condition | Behavior | Evidence |
|---|---|---|
| Up to 1,024 entries | Walk ends at stock's status 6 | M11 `sc-crowd300` (302 entries) |
| More than 1,024 entries | Walk ends at the bound with status −1, visible in the report | Source; not reachable with the card tool (BLOCKED above one cluster) |
| Empty `FILMS` | seen 1, ignored 1, no candidates, mask 0 | `l-empty` |
| Missing files | Their IDs are unclaimed; slots fall back to Provia | `l-gone` |
| Read errors mid-walk | Milestone 10 fault cards (`read-once`, `read-many`) | Not rerun at sixteen this milestone |

## Supported conditions

Up to 1,024 entries in `FUJIMOD/FILMS`; one file per ID; 8.3 names. A long file name is supported only in the sense that its alias is classified: users should not rely on long names, since an alias such as `215ZZZ~1.JSN` claims an ID the user may not expect.

## Tool limits

The card tool cannot build a directory larger than one cluster, so entries beyond about 1,100 are untested. Long names were built for the first time this milestone (`215ZZZZZZ.JSN`).
