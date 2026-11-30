# X100T storage fault qualification

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. **Simulated faults in the emulator. Not a physical power-loss guarantee.** The emulated card writes whole sectors in order; real cards may reorder, buffer or tear writes. Commands: `python reports/storage_batch.py cuts|boots|readonly`, `python reports/storage_compare.py`. Records `reports/custom-run/storage10.json`, `readonly10.json`.

## Effects persistence: power cut during a save

Ten fresh boots each changed grain from its stored value and were stopped (`CUT<n>`) n instructions after the save began; the card and NAND were saved as they stood; ten more fresh boots started from them.

| Cut point (instructions into the save) | Card left | Next boot loaded | Image |
|---|---|---|---|
| 0, 100k, 300k, 500k, 600k, 700k, 800k, 1M, 2M | Previous record intact | Previous settings, generation 30, from the second file | Identical to each other: 0 differing values |
| 5M | New record complete | New settings, generation 31, from the first file | Differs, as the setting changed |

No cut produced a partial record, a failed load or an Off fallback (VERIFIED IN EMULATION). The two-file design (`EFFECTS.BIN`, `EFFECTS.ALT`, generation numbers) keeps one whole record across the cut.

Changed since the 2026-11-05 series (`X100T_CUSTOM_SETTINGS.md`): the new record now becomes the loaded one between 2M and 5M instructions, where it was 600k before. Cause not traced; both outcomes remain whole records.

## Cases required by the milestone

| Case | Persistent data changed | Recovery | Matches stock? | Previous valid state survives | UI |
|---|---|---|---|---|---|
| Before writing | None | Previous record | Stock writes nothing here | Yes | Responsive at next boot |
| During an incomplete write | Partial new file at most | Previous record by generation | n/a | Yes | Yes |
| After writing, before flush | New file possibly whole | Whichever whole record is newest | n/a | Yes | Yes |
| After flush, before readback | New record | New record | n/a | n/a | Yes |
| During card film enumeration | **None: a load writes nothing** | Next boot loads again | n/a | Yes | Yes |
| During a reload | None (5 reloads, card byte-identical) | Next boot loads again | n/a | Yes | Yes |
| While restoring a missing card film | None: restoring is a load | Next boot | n/a | Yes | Yes |

Read-only proof: a card formatted with three films hashed `7d8bae63…` before and after one load, and after one load plus five reloads (`pc-load-only`, `pc-load-reload`; formatting itself is deterministic). VERIFIED IN EMULATION.

The "before flush" and "incomplete write" rows are inferred from the cut series, which stops at instruction counts rather than named phases: the cut points straddle the write, and every one recovered.

## Stock settings in NAND

Not cut this milestone. The 2026-11-05 `interrupted` runs (`X100T_POWER_CYCLE_REPORT.md`) stop NAND changes during stock's power-off; stock's own behavior there is stock's.

## Not qualified

| Case | Why |
|---|---|
| Card read or write errors | The emulator refuses stock's recovery after an injected data CRC fault ("SD PIO without request"), so stock's handling cannot be observed |
| Torn sectors, card-internal caching | Not modeled |
| Long file names | Card tool refuses them |
| Physical power loss | Not attempted |

**No claim of power-loss atomicity on a camera.**
