# X100T M65: UPDATE RECIPE failure recovery

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track D.

**Status:**
- **Write faults during the replace:** the update still completes and is verified, with 1–8 injected faults (11 of 11 checks, `reports/m65-prov/checks/update-faults.json`). These ran in the **experimental emulator**, with opt-in fault injection.
- **Restore paths −47, −48 and −49: NOT EXERCISED.** Injection is not faithful past 8 faults (§4).
- The inventory keeps UPDATE RECIPE's write-failure path unverified.

## 1. Transaction (M64, unchanged)

The steps are in `mod/x100t_fx_recipes.c`; see `X100T_M64_RECIPE_UPDATE.md` §2.
1. Read the file into RAM.
2. Write UPDATE.BAK and verify it (−48 on failure).
3. Truncate and write the recipe, then read it back and parse it.
4. Adopt the new recipe.
5. Delete UPDATE.BAK.

On a replace failure, the mod restores the original from RAM: −47 if the restore verified, −49 if it did not.

## 2. Why M64's three attempts failed, and the correction

| M64 attempt | Why it failed | M65 correction |
|---|---|---|
| `-pass1`: card write-protected at boot | stock's menu does not open | not repeated |
| `-pass2`: protect after boot (`LOCK`) | the approved emulator refuses CMD25 to a protected card as unmodeled | not repeated |
| `-pass3`: data fault declared before the load | an earlier settings write consumed it; stock's error handling was then refused | **phase-targeted injection:** arm the fault only once the update reaches its replace step |

**The injection** (experimental build 4, `experimental/m63_loader/run.py`):
- **`ARM:addr:value:path[@limit]`** runs 0.2 M-instruction slices until the word at `addr` equals `value`.
  - Here that is the UPDATE step word 51 at 0x5f14cc = 2, the replace.
  - Then, every 20,000 instructions, it retries `card_data_fault('sd', …)` with the card JSON at `path` until the emulator accepts it. The host must be idle.
- **Fault kinds:** `card_data_fault` matches CMD25 multi-block writes only.
- **Reporting:** `report['arms']` records the match and injection instructions and the refusals.
- **Opt-in only:** the step exists only in the experimental runner. The default build, the approved emulator and its executable are unchanged.

**Card files:** `reports/m65-prov/cards/write-*.json`, e.g. `[{"direction": "write", "sector": null, "after_sectors": 0, "occurrences": N}]`.

## 3. Matrix (`reports/m65_tools/update_fault_check.py`)

The card is M49's library. The live settings are those of M64's `m64-u-update`. A_PROV.JSN is updated in every run.

| Run | Faults | Result |
|---|---|---|
| `m65-d-ok` | 0 | done, status 0, 796 bytes, step 2; A_PROV sha `e00eeca9…` (control) |
| `m65-d-replace-once`, `-2`, `-3` | 1, 2, 3 | faults on sector 8224; stock's driver retries; done, status 0, A_PROV equal to the control, no UPDATE.BAK, no restore |
| `m65-d-replace-5` | 5 | 4 on sector 8224, 1 on 10271; same result |
| `m65-d-replace-8` | 8 | 4 on 8224, 4 on 10271; same result |
| `m65-d-replace-9`, `-10`, `-12`, `-all` | 9+ | `NativeError: SD PIO without request`: the emulator refuses stock's error handling (boundary) |
| `m65-d-backup-all` | all, armed at step 1 | the same boundary |

In every run the fault was armed at instruction 1,611,450,000 and injected at 1,612,270,000, after 41 refusals while the host was busy.

## 4. Boundary

- Stock's SD driver retries a failed write 4 times per sector. It absorbs up to 8 faults over the two sectors the replace writes.
- The 9th fault enters stock's error path. Experimental build 4 refuses that path, because it does not model PIO after an aborted request.
- The mod's own −47, −48 and −49 paths are therefore not reached in either emulator. They remain covered only by M64's host-tier order checks.

**Recorded, not passed:** modeling the error path is emulator work, and it was not done in M65. The approved emulator is not modified.

## 5. Not done

- −47, −48 and −49 in an emulator.
- Power loss during the replace.
- Not camera verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
