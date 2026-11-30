# X100T clean shutdown and film persistence

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. Emulator only. Each cold start ran in a new process from saved media files. Reports are in `reports/shutdown` and `reports/persist`.

## Results

| Requirement | Result |
|---|---|
| Stock shutdown | Works from REC through auto power-off, ending in stock's power hold release |
| 1. Setting reaches storage | **Yes.** NAND `0x6f411eb` holds the value |
| 2. Firmware reads it at startup | **Yes.** Velvia control and stored ETERNA both return |
| 3. Adapter ready before first use | **Yes, in staged boot install** |
| 4. Native menu shows ETERNA after restart | **Yes** |
| 5. ETERNA parameters reach the ISP | **Yes.** All predicted words at REC, no menu use |
| 6. 11 stock films identical | **Yes.** Words, uploads and pixels, with boot install |
| No adapter, stored 14–21 | **Safe PROVIA fallback** in every case tested |

**The key limit:** shutdown needs one modeled device whose values are not X100T measurements. See below.

## Phase 1: shutdown

X70's recipe could not be reused as it stands. It uses `mcu_status` R60, and X100T declares no `power_control` part, so stock's register does not exist in this model: `serial input requires a declared external status register`. I did not borrow that switch input.

Auto power-off needs no invented input. Trace from REC:

| Step | Evidence |
|---|---|
| Idle in REC | About 113 emulated seconds to UI 14 (POWOFF) at about 11.6–13.3 billion instructions |
| First refusal, stock board | `0xfff85044` at PC `0x94abc0`, value `0x14`: write to I²C address `0x0A` on bus 1 |
| Stack | `0x96090c` ← `0x96105c` ← `0x96079c` ← syscont `0x11df610` |
| Device | USB charge controller. `0x96090c` matches X70 `usb_charge_set_register_c_flag` (`0x95e9b4`) by normalized code. Jake's note `research/emulator-rom/control-bus-endpoint8-purpose.md` ties this endpoint to the `usbcharge` task |
| Power-off routine | `0x11de6b0`, 64 words equal to X70 `0x11e377c` after normalization; halt `0x11de77c` |
| Journal write | Stock's profile append path; X70 decomp `profile_prepare_storage` calls `record_append_request`. X100T address was not separately traced |
| End | `supply off: power hold FFF88084 bit 0 released for 100000 ticks`; one run was sampled at the halt `0x11de77c` just before that |

### The one emulator change

Jake's X70 board declares this chip as bus 1's register target: zero values, modes 1 and 9. X100T's register slot is already used by a chip at `0x72`, and the native model allows one. So `.tools/x100t-dev/fork` holds a copy of `fujimod` with a second bank at address 10, stored at register keys `0x80 + r` (`reports/fork_patch.py`, three edits in `secondary.rs`). `power_cycle.py` adds X70's contract through the profile.

Limits of this change:
- Register contents are X70's **unmeasured zeros**. X100T's chip identity and defaults are unknown.
- It was derived for shutdown. Startup does not reach this chip here.
- The fork uses a process-global flag for bank selection, not checkpointed state.
- Tracked `fujimod/` and its `_native.pyd` are unchanged. Earlier tests still use the stock build.

The physical power switch was not modeled. Auto power-off is the only tested route.

## Phase 2: persistence

Stored film byte, found by comparing RAM after cold starts, then matched to NAND:

| Item | Value |
|---|---|
| New record byte | NAND `0x6f411eb` |
| Previous record byte | NAND `0x6f401eb` |
| RAM profile images | `0xd05613`, `0xd06613` (`0x1000` apart) |

Values on NAND after shutdown: Velvia 3, ETERNA 14, then 15–21 as selected.

| Cold start | At REC | After menu | Photo |
|---|---|---|---|
| Velvia, no adapter (control) | 3 | 3 | Velvia |
| ETERNA, adapter at boot | **14** | 14 | ETERNA values |
| ETERNA, adapter at REC | 0 | 14 | ETERNA values |

Installing at REC is too late: stock has already resolved the value to 0 by then, though the stored record still holds 14.

After restart with the boot adapter, the shooting menu shows ETERNA and the picker highlights it (`reports/persist/restart-sheet.png`).

## Phase 3: no adapter

| Stored value | Result | At REC | Photo | Refusal |
|---|---|---|---|---|
| 14–19 added films | PROVIA | 0 | PROVIA values | None |
| 20, 21 (no recipe; stored through test menu entries) | PROVIA | 0 | PROVIA values | None |

- **Menu:** shows PROVIA, and the picker opens on PROVIA.
- **Processing:** PROVIA words and pixels.
- **Later saves:** a full no-adapter session and shutdown left 14 on NAND, and a later boot with the adapter restored ETERNA. Stock appends only when the profile image changes, which fits, but selecting a stock film in such a session was not tested and would be expected to overwrite it.
- **Mechanism:** the fallback happens because the value is missing from stock's conversion table. Inferred from adapter timing; the exact routine was not traced.

Values above 21, values at card-film range (200+) and stored bytes outside the menu path were not tested. Injecting them into NAND would need a checksum-aware edit, and the record checksum is not decoded.

### Interrupted saves

Stopped at the Nth NAND change after POWOFF, between completed writes:

| Stopped after change | New byte on NAND | Restored value |
|---|---|---|
| 1 | No | 0 (previous) |
| 2 | No | 0 (previous) |
| 3 | Yes | 0 (previous) |
| 4 | Yes | 14 |

Stock keeps the previous setting until the record is committed. Only clean page boundaries were modeled, not a torn page or partial program.

## Phase 4: boot-time install

`boot_install` in `power_cycle.py` runs from instruction 0. It writes each stock location only when that location holds its expected stock word, so all checks stay in force.

| Stage | Instruction |
|---|---|
| First code unit present; tables, region and first words placed | about 0.5M |
| Second unit: sentinel words and 12 hooks | about 37.6M to 42.8M, as each appears |
| UI overlay and text table | about 81–83M |
| Complete | about 81–83M |

Verified on normal start, stored Velvia, stored ETERNA and stored 15–19. Polling is every 50,000 instructions, so a word could be placed up to that long after it loads. No run showed a missed use, but this is an emulator polling loop, not a real early-init design. No firmware was modified.

## Phase 5: tests

`tests/test_power_cycle.py` plus all earlier tests. Original evidence hashes are pinned:
- `reports/two-boot-2/nand.bin`: `40f6548b…e922`
- `reports/card-1/card.bin`: `e674a418…9cc3`

## Unresolved

1. X100T charge controller values are unmeasured.
2. Physical power switch path is unmodeled.
3. Selecting a stock film during a no-adapter session, then saving.
4. The stock routine that turns unknown values into 0.
5. Torn NAND pages and record checksum format.
6. Whether the transient film-0 state or the charge chip affects anything else.
7. Real camera behavior of everything above.

## Recommendation

**Prioritize playback next.** Added films are stored and photographed, but the JPEG FilmMode tag `0xf100`+ has never been read back by stock. Playback is both the largest user-visible gap and the remaining safety unknown, and it sits behind the same bus 1 refusal area already investigated. Then bracket capture, because selection already works and only capture fails. Q/Fn is cheap and can go in parallel once a dial binding exists. Film icons are polish. RAW conversion is last: it needs RAF support the emulator path lacks.
