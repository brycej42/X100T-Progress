# X100T milestone 39: the universal power-off refusal (Gate 1)

*X100T research and development by Bryce Joles. The native emulators are FujiMod's (Jake Teton-Landis, GPL-2.0), protected and read only here. Emulator only; no camera.*

2026-11-22. **Root cause established. Classification: an emulator configuration difference. The M38 runs loaded a different native emulator build from M37's, and that build has no model for one bus1 device. Under the project's usual emulator (the local fork), stock-only and mod-loaded power-offs complete. No code was changed to get this result.**

## The exact failure (workspace emulator)

- **Minimal reproducer:**
  - stock firmware only (`--control`), fresh state (default NAND and card);
  - no keys, no shot;
  - stock auto power-off (`--halt`).
  - Run: `m39-bus1-stock-fresh-boot`; inputs are in its `run.json` and `.events.jsonl`.
- **Refusal:** second 116 of the idle power-off. `unmodeled MMIO write4 at 0xfff85044, CPU0 PC=0x94abc0 value=0x14: Unknown bus1 transmit 0x14 in phase awaiting-address`.
- **The write:** 4 bytes, value `0x14`, to the transmit register (`+4`) of the secondary I2C controller at `0xFFF85040` (bus1). The byte is an I2C address byte: device **`0x0A`**, write.
- **Firmware path** (frame-pointer backtrace at the write, `m39-bus1-stock-fresh-boot-trace`):
  - `0x11dc148` … `0x11da47c` (a table-driven state machine) → `0x11df600` → `0x960790` → `0x961028`;
  - → `0x96090c(1)`: read device `0x0A` register `0x0C`, set bit 4, write it back;
  - → I2C transfer `0x94aa0c` → `0x94abc0`.
- **Stock's I2C device table** at `0xaee3a0` (12-byte entries): entry 8 = address `0x0A` on channel 1, and the call site passes index 8.
- **Guards:** both checks before the access (`0x9608d4`, `0x960ae0`) are MMIO writes that always return 0. Once the power-off reaches `0x11df600`, the access always happens.
- **Only access:** device `0x0A` is addressed **exactly once per run**, at the end of auto power-off, in every run of the matrix.
- **Registers at the write:** r1 = `0x14` (byte), r2 = 1 (channel); `.events.jsonl` has the entry registers of every I2C call.
- **Last handled bus1 events:** the device's transaction log before power-off (`*.bus1-state.json`) shows only `0x72` and `0x30` traffic.

## Comparison matrix (workspace emulator `e9d6c57f…`)

| Run | Outcome | Device-`0x0A` writes |
|---|---|---|
| stock, fresh, after boot | refused, s116 | 1 |
| stock, saved (`build7`), after boot | refused, s118 | 1 |
| mod, fresh, after boot | refused, s116 | 1 |
| mod, saved, after boot | refused, s118 | 1 |
| stock, saved, after a menu | refused, s117 | 1 |
| stock, saved, after a shot | refused, s106 | 1 |
| stock, saved, after a custom recall | refused, s116 | 1 |
| mod, saved, recall and shot | refused, s106 | 1 |

## Finding the change

| Hypothesis | Test | Result |
|---|---|---|
| Our harness (`still_effects.py` changed in M38) | M37's control drive run with the **sealed M37 harness** (isolated copy `.tools/x100t-m37src`) and with the current one | **both refused**, with mode records identical to M37's run up to second 105. Ruled out |
| A changed input file | modification times of everything a run reads, outside and inside the hashed trees, including `target/` and user caches, between the last clean run (01:49) and the first refusal (02:42) | nothing. Ruled out |
| Host clock or date | the harness pins the emulated clock (`clock_seconds_2000=0`); no emulator device reads host time | ruled out |
| Host load or threads | the emulator core spawns no threads; repeated runs are identical | ruled out |
| **Which native emulator is loaded** | M37's runs were launched with `env.sh` **and `fork_env.sh`** (1,617 launches in the transcript). After the conversation resumed at about 02:00 on 2026-11-21, runs were launched with `env.sh` only | **confirmed** below |

`fork_env.sh` puts `fork/fujimod` first on `PYTHONPATH`. Its own comment says it is there for the "usbcharge bank at bus 1 address 10".

| Native module | SHA-256 | bus1 device `0x0A` |
|---|---|---|
| `fork/fujimod/…/_native.pyd` (2026-11-05) | `bd5b709e…` | modeled. `secondary.rs`: "Local X100T fork: USB charge controller at address 10, banked at register keys 0x80 + r" |
| workspace `fujimod/…/_native.pyd` (2026-11-03) | `e9d6c57f…` | not modeled (no `CHARGE_BANK`); the address is in the topology but has no contract, so the model refuses |

**Confirmation:**
- `m39-bus1-fork-stock-fresh-boot`, the minimal reproducer on the fork: **supply-off at second 117**.
  - Same guest path, same backtrace, and the same `0x14` write at the same instruction (11,973,658,774).
  - The fork logs it as `0x72` register `0x8c` (`0x80 | 0x0C`): read `0x00`, then write `0x10`.
- `m39-bus1-fork-mod-saved-recall-shot`: **supply-off at second 106**.

**Classification:**
- **Overall:** an *emulator configuration or state difference*. The runner's environment selected a different emulator build.
- **On the workspace build:** a *reproducible emulator-model limitation*. The missing behavior is bus1 device `0x0A`: an address-write `0x14`, a register-`0x0C` read, and a write with bit 4 set during power-off.
- **Not** a previously unexercised firmware path: the firmware makes this access on every auto power-off.

The refusal is not hidden or accepted. Both emulator builds are unchanged. The project's runs must load the fork:
- **Recorded in the run:** the bus1 probe writes the loaded module's path and hash into each `.events.jsonl`.
- **Recorded at launch only:** the M39 fork crash and icon runs were started from a shell whose import check printed the fork's path. Their own records do not name the module.

## Effect on M38's evidence

- **Every M38 emulator run loaded the workspace emulator:** the icon-fix runs, the exchange runs and the crash runs.
- **Icon fix:** re-verified on the fork in M39 (`X100T_M39_HANDOFF.md`).
- **Crash:** reproduced on the fork (`X100T_M39_NATIVE_CRASH.md`).
- **Regression suite:** both milestones ran it with `env.sh` only, so it is unaffected.
