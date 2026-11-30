# X100T recovery assessment

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Static reading only. Nothing was executed, built or written to a card.

## Artifacts

No third-party X100T service or recovery file is in this workspace (searched `.tools/x100t-dev`). The assessment covers Jake's catalog data and recovery source only. If you have such a file, it still needs a static review before anything else.

## What the evidence covers

| Item | Finding | Grade |
|---|---|---|
| Catalog entry | `fujimod/catalog/recovery/recipes.generated.json` has `x100t-111`, tied to DAT SHA-256 `8c84b29e…`, which matches the verified update | Verified statically |
| Update source | Recovery uses the official DAT unchanged, by design of `fujimod-recovery` | Stated in Jake's README |
| Button hold | `command_dial.press` plus `fn1_button`. X70 documents different buttons, so X70's instructions do not carry over | Catalog fact; never tried on X100T |
| Green LED | Entry exists: GPIO port 2 with 5 code proofs against X100T code | Catalog fact |
| Boot ROM SD path | Shown on X70 only | **Unknown** for X100T |
| `ffsys.bin` header | Source parts located; hash recorded in `sd-boot.json` | Located |
| Independence from internal firmware | The ROM path would be independent if it exists on X100T | **Inferred**, from X70 |
| Interrupted startup | The stock auto-save path was tested only under emulation: saves commit on a later change | Emulator only |
| Failed mod at startup | No X100T behavior known | **Unknown** |
| Settings after failure | No X100T evidence | **Unknown** |
| Service mode exit | `research/service-exit/` has X70 and other bodies. No X100T entry | **Unknown** |

Jake's public site lists X100T's FujiMod status as "Not yet" and its camera status as needing an owner. That wording came through a summary of the page's second half.

## Recipe check

The catalog's `x100t-111` recipe agrees with `firmware/x100t/1.11/sd-boot.json`: same DAT hash, RAM plan size 32,768,000, entry 0, all 9 regions identical, same header hash and parts (Verified statically). Both come from Jake's tooling, so this shows consistency, not independent proof. The recipe has `cold_start` and `firmware_update` set to none, and `sd-boot.json` still marks qualification false.

## Failure conditions

| Condition | Evidence |
|---|---|
| Boot ROM ignores the card | None |
| Button hold wrong | None |
| Card file rejected | None |
| Code faults after handoff | None |
| Battery removal during startup | None |
| High-performance sleep skips SD boot | Reported on X70 only |

## Conclusion

The catalog gives a plausible, X100T-specific starting point, but no X100T recovery path has been shown to work. Nothing here supports physical testing.

## Next

1. Trace how stock responds to a missing or corrupt settings store under emulation.
2. Review any service artifact you supply, statically only.
