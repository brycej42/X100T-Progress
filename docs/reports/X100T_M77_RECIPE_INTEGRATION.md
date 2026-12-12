# X100T M77: recipe integration (naming at creation, §20-§22)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Summary

- **The RECIPES text-entry page is now NAME RECIPE.**
  - Its first row is NEW RECIPE. The library's recipes follow, as RENAME RECIPE listed them in M76.
  - SET NAME on NEW RECIPE saves the live settings as a new recipe with the typed name.
  - SET NAME on a recipe renames it, as in M76.
- **Plan:** `reports/m77-prov/plan-name2`, recorded by the approved emulator. Code is 307,940 bytes (+928), headroom 19,740, 12 hooks, 125 install writes, 136 rows.
- **Emulator only.** The camera was not exercised (B-01).

## Rules (§20)

| Rule | How it holds | Evidence |
|---|---|---|
| Cancel creates no file | Nothing is written until SET NAME. BACK leaves the page with the card unchanged. | `m77-n2-cancel` |
| Duplicate names never overwrite | SET compares the typed name with every library recipe's displayed name (`fx_name_taken`, whole cached names, the renamed recipe itself excluded) and refuses with −64 before any request. A named save always goes to the next free RECnnnnn.JSN through the M50 save route, which probes that the file does not exist. | `m77-n2-dup`, `m77-n2-rename-dup`, `m77-n2-twice` |
| No silent truncation | The 25th character is not inserted (the REFUSED counter rises; the text stays 24 characters), so a 24-character name is saved whole. Empty (−61), edge spaces (−62) and characters outside A-Z 0-9 - . space (−63) are refused. | `m77-n2-max`, `m77-n2-empty` |

## Correction found by the runs: save numbering

- **Symptom:** in the first naming plan (plan-name), a second named save in one session planned the first save's file name again. The existence probe refused it (−22, `m77-n-twice`), and nothing was overwritten.
- **Cause:** SAVE CURRENT SETTINGS numbered from the last folder listing only, which an in-session save does not update. DUPLICATE has counted the library's files since M53 (`next_number`).
- **Fix:** `fx_recipe_save_prepare` now uses `next_number` too, which also affects the unnamed SAVE CURRENT SETTINGS row.
- **Result** (`m77-n2-twice`):
  - NIGHT 1 is saved as REC00001;
  - NIGHT 1 again is refused (−64);
  - NIGHT 2 is saved as REC00002.

## Runs (plan-name2; RENAME card as M76)

Card files are diffed against the card image before the run (`reports/m77_tools/name_check.py`, output `reports/m77-prov/name-runs.json`).

| Run | Build | Result |
|---|---|---|
| m77-n2-new | 4 | REC00001.JSN added with `"name": "NIGHT 1"` and the live settings; nothing else changed |
| m77-n2-dup | 4 | STREET 400 refused (−64); no file |
| m77-n2-street | 4 | rename A_STREET to STREET 800; only that file changed |
| m77-n2-twice | 4 | REC00001 NIGHT 1, duplicate refused, REC00002 NIGHT 2 |
| m77-n2-max | 4 | 24 x W saved whole; the 25th refused |
| m77-n2-cancel | 4 | nothing written |
| m77-n2-empty | 4 | refused (−61) |
| m77-n2-rename-dup | 4 | rename to an existing name refused (−64) |
| m77-n25-new, -twice, -street | 5 | same card results as on build 4 |

**Behavior change from M76:** equal display names are now refused at NAME RECIPE (M76's RENAME RECIPE allowed them). DUPLICATE RECIPE (M53) still creates a copy with the same name, as before.

## Upstream recipe items (§22)

| Item | Class | Result |
|---|---|---|
| a private upstream change (WB SHIFT blue row; picker index fix) | ADAPTABLE | Our recipe file keeps both WB shift axes in one value. The picker-index comparison with our list code is open. |
| a private upstream change (unreadable hidden list) | ADAPTABLE | Our loader refuses per file; a hidden-list failure run is open. |
| a private upstream change (SHARPNESS per body in COMPARE) | ALREADY EQUIVALENT | Our COMPARE reads the X100T's own sharpness. |
| a private upstream change (stock-settings on X100T, X30) | RESEARCH ONLY | It uses the upstream library structure, which our mod does not share. |

## Unchanged (§21-§22)

- **C1-C7 custom setting names** stay deferred (B-17).
- **Recovery statuses −47, −48, −49** stay NOT EXERCISED.
- **AUTO-UPDATE CURRENT and SAVE ALL** stay deferred.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
