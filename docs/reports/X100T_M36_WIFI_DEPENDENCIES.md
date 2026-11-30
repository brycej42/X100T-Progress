# X100T milestone 36: what a working X100T Wi-Fi emulation requires (Gate 1)

*Read-only `gh api`, verified 2026-11-20T01:21:54Z (`reports/m36-prov/upstream/`). Upstream: FujiMod by Jake Teton-Landis (GPL-2.0); the X100T port in #378/#379 by itsties. No source was copied into our tree. The upstream model file is recorded by hash and cited lines only.*

## PR status (re-verified; unchanged since M35)

| PR | State | Head | Branch | Base | Commits |
|---|---|---|---|---|---|
| #378 | open, not merged, not a draft | `2ed87ded979a3372a4e56f8c99ebb72a3518ba85` | `itsties/fujimod:fujimod-x100t-v2` | `main` @ `2bf962cc` | 25 |
| #379 | open, not merged, not a draft | `e8a9178b8d90690b61624524995da5ec1ae6efec` | `itsties/fujimod:x100t-features-v2` | `main` @ `2bf962cc` | 49 |

#379 contains #378. FujiMod `main` is at `fb467534` (2026-11-19).

**Our pins:**

- the workspace `fujimod` (Jake's private upstream repository submodule) is at `8ecd0309`;
- `fork/fujimod` is a locally modified copy of `8ecd0309` (a USB-charge bank, per `fork_env.sh`).

The tree hashes are unchanged from M35.

## The key finding

The MT5931 model's capability-reply support came from **`4ccdaf05829c9aee58ee092d7cf5f3fe61fb6bba`**, "Model the MT5931 open access point and virtual network" (Jake Teton-Landis; authored 2026-11-05, committed 2026-11-08; 8 files, +2,219/−123).

| Relation | Result |
|---|---|
| vs. our pin `8ecd0309` | **247 commits after it**: not in our pin |
| vs. the PR base `2bf962cc` | an ancestor (the base is 1,030 commits after it) |
| vs. #379's head | an ancestor |

So the PR branches *do* contain the model support, **through their base**. That is why their diffs only add plumbing. Blame on main (`crates/emulator-parts-wifi/src/mt5931.rs`, moved there by `175bc3af58`) attributes the capability field (lines 34–60, 65–69, 124–132) and the reply branch (lines 722–743) to `4ccdaf0582`.

## Dependency matrix

| # | Dependency | Old pin `8ecd0309` | #378 | #379 | Later upstream | Evidence |
|---|---|---|---|---|---|---|
| 1 | X100T body input for the Wi-Fi button, and its event | **absent**: no `wifi_button` control in `catalog/bodies/x100t/controls.json` (either catalog); our key transport refuses "WLAN" | **present**: declared (first bound to debug key `WLAN`, then rebound by `c259aa8bc2`) | present (contains #378) | not on main as of `fb467534` (the PR is open); not verified further | `controls.json`; commit `c259aa8bc2` |
| 2 | Scanner row and GPIO | firmware key names only (`KEY_FUNCTION`, `KEY_WLAN` in `control-ids.generated.json`) | **`KEY_FUNCTION`, GPIO 2.11, scanner row 61** | present | as #1 | `c259aa8bc2` message and diff |
| 3 | Both body catalogs and generated data | two catalogs read by our harness: workspace `fujimod/catalog` (resolution of control documents) and the fork bindings' catalog resolver. Generated: `control-ids.generated.json`, `generation.generated.json` | regenerated in `c259aa8bc2` (+12/−10, +8/−8) against #378's own base | present | — | `tools/bringup/reference_inputs.py` (`_control_document_ids`, `_verified_selection`) |
| 4 | Recognition of capability query 0x80 | **present, refusal**: `crates/emulator-parts-io/src/wifi_module/mt5931.rs:155` "NIC capability reply unqualified" | not changed | not changed | present | source |
| 5 | Capability-reply handling | **absent** | not in the diff; **in its base** | not in the diff; **in its base** | **`4ccdaf0582`**: answers 0x80 with `EVENT_CAPABILITY` (0x02) only if `capability_reply` is set **and** the query body is 20 bytes; otherwise refuses | blame on main, lines 722–743 |
| 6 | Configuration schema and option passthrough | absent (`catalog-run-inputs/src/options.rs` has no `capability_reply`) | absent | **`e0fa9c3e01`**: `RunFactoryOptions.capability_reply: Option<[u8; 20]>` (+4), three schemas (+15 each), Python types (+1), the browser-camera overlay declaring 20 zero bytes | — | commit diff |
| 7 | Model dependencies on newer FujiMod | — | in the base | in the base | `4ccdaf0582` adds `virtual_network.rs` (+1,320), `sdio.rs` +30/−5, `Cargo.lock` +105/−19 (new crates), `Cargo.toml` +1, `emulator-parts-io/Cargo.toml` +1. Later moved to the crate `emulator-parts-wifi` | `4ccdaf0582` file list |
| 8 | Build tools and Rust version | pin: `1.99.1` plus `nightly-2026-10-10` (`mise.toml`), `rust-version = 1.88` | — | **`nightly-2026-10-10` only**, for native builds too (`mise.toml` at `e8a9178b`) | — | `mise.toml` |
| 9 | Firmware-visible behavior and test coverage | our stock run: the key is refused by the transport, the firmware gets no input, and no 0x80 query occurs (M35 `stock-main`) | — | upstream says its browser camera "reaches its WIRELESS COMMUNICATION screen" (`e0fa9c3e01` message): **unverified by us** | upstream test `capability_and_unknown_commands_refuse_without_effects` (refusal path) | M35 record; upstream message |
| 10 | Licensing and provenance | FujiMod GPL-2.0 | GPL-2.0 (itsties) | GPL-2.0 (itsties) | GPL-2.0 (Jake Teton-Landis) | repository license |

**On the reply bytes.** In upstream's model the reply's length is fixed at 20 by its type, so a 10- or 30-byte reply cannot even be configured, and its content is not validated. "Any 20 bytes are accepted" is therefore a property of upstream's code, **not evidence about the real MT5931**. The zero body is what upstream's OTA board test uses; it is not a captured device reply.

## Toolchains available

| Location | Status |
|---|---|
| Workspace `.tools/rust-native` | **absent** |
| `~/.cargo`, `~/.rustup`, Program Files | **absent** |
| Jake's checkout `.tools/rust-native` (protected; copying not authorized) | `1.99.1-x86_64-pc-windows-gnullvm` only. **No `nightly-2026-10-10`**, so even a copy could not build #379's tree without a download |

**A build is BLOCKED.**
