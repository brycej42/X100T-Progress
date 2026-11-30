# X100T milestone 35: Wi-Fi PR audit and the isolated-spike feasibility (Gates 1–6)

*Read-only `gh api`, 2026-11-19 (`reports/m35-prov/upstream/`). Upstream work by itsties (FujiMod #378/#379) on Jake Teton-Landis's FujiMod (GPL-2.0). Nothing was fetched, cloned, merged or built; no FujiMod or the private upstream repository file was changed.*

## Gate 1: the PRs (verified)

| | #378 | #379 |
|---|---|---|
| Title | [1/2] X100T: catalog body, sensor, lens and controls | [2/2] X100T: ND filter, EVF panel, eye sensor, display switch and Wi-Fi reply |
| Author | itsties | itsties |
| State | **open**, not merged, not a draft | **open**, not merged, not a draft |
| Head | `itsties/fujimod:fujimod-x100t-v2` @ `2ed87ded979a3372a4e56f8c99ebb72a3518ba85` | `itsties/fujimod:x100t-features-v2` @ `e8a9178b8d90690b61624524995da5ec1ae6efec` |
| Base | `main` @ `2bf962cc` | `main` @ `2bf962cc` |
| Size | 25 commits, 22 files, +3,109/−150 | 49 commits, 33 files, +3,813/−152 |

**#378 precedes #379:** #379 contains #378 (24 commits ahead, 0 behind). **Correction to the brief:** they are on **different branches** (`fujimod-x100t-v2` and `x100t-features-v2`), not both on `itsties/fujimod-x100t-v2`.

**The Wi-Fi button binding.** Commit `c259aa8bc2` (#378, 2026-11-12) reads "Bind the X100T's command dial, VIEW MODE and Wi-Fi buttons to their rows". Wi-Fi was bound to `WLAN`, a debug key with no scanner row. It becomes **`KEY_FUNCTION` on GPIO 2.11, scanner row 61** (control `wifi_button`). The brief's claim is confirmed. The commit is catalog data only: `controls.json` (+16/−6), `control-ids.generated.json` (+12/−10) and `generation.generated.json` (+8/−8).

**The reply.** Commit `e0fa9c3e01` (#379, 2026-11-17) reads "Let a run declare the MT5931 capability reply".

- It adds the option `capability_reply: Option<[u8; 20]>` in `crates/catalog-run-inputs/src/options.rs` (+4), plus schemas, Python types and one overlay that declares 20 zero bytes.
- Its message says the X100T browser camera then "reaches its WIRELESS COMMUNICATION screen". That is upstream's observation, not ours.

**License:** FujiMod GPL-2.0. Nothing was copied into our tree.

## Gate 2: why the isolated spike was not built (stop)

| Need | Finding |
|---|---|
| A Rust toolchain | none in our workspace (`.tools/rust-native` was not copied when the workspace was made). Jake's checkout has one (rustc 1.99.1, 0.67 GB rustup + 0.69 GB cargo cache). Copying it is possible but was not done without your approval |
| The reply in the emulator | **#379 only plumbs the option.** The MT5931 model must already accept a capability body. **Our pin's model refuses query 0x80 unconditionally** (`mt5931.rs:155`), and its README says extended capability words need protocol evidence. Upstream's model gained its MT5931 changes on `main` (virtual access point, WPA2-PSK, NTP, HIF fixes, 2026-11-05 to 11-13), **outside #378/#379**. Applying "only the #378/#379 changes" to our pin cannot produce a working reply |
| The button | The binding is catalog data. Our key transport resolves controls through **two catalogs**: the workspace `fujimod/catalog` and the fork bindings' catalog resolver. Generated files (`control-ids`, generation hashes) would need regenerating against a catalog about 1,300 commits older than the one the commit was written for |

The brief says to stop rather than run a spike whose result could be wrong for reasons unrelated to Wi-Fi. Gates 4 and 5 were therefore **not run**. **Wi-Fi stays NOT-EXERCISED.**

**What would work (needs your decision):**

1. **Spike on upstream's own tree.** Download #379's source at `e8a9178b` (a read-only archive; its size to be stated before download) into a directory outside the workspace, copy the toolchain (1.36 GB), and build. Its Cargo.lock is newer, so crate downloads are likely. Our harness (the private upstream repository tools at `<private rev>`) may not match that FujiMod API without a private upstream change/#990.
2. **A full pin move** (rejected for M35 by your decision): the same build inside the workspace, followed by a full regression.

## Gate 3: negative test on the stock emulator (run)

The stock main session (`reports/m35-prov/stock-main/`) presses the WLAN key. **The stock key transport refuses it before any input reaches the firmware:** "Physical key lacks one checked body input: WLAN". No MT5931 query occurs, and no Wi-Fi menu appears.

**Correction to the brief:** the stock emulator does not "stop with an MT5931 query error". It cannot press the button at all. The MT5931 refusal is what upstream saw after binding the button.

All other stages pass (see `X100T_M35_HANDOFF.md`).

## Gate 6

The memory watch over the whole candidate ran in every Gate 3 and Gate 9 session. Results are in the handoff.
