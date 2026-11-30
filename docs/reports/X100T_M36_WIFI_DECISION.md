# X100T milestone 36: Wi-Fi integration decision (Gate 2)

*X100T research and development by Bryce Joles. Facts from `X100T_M36_WIFI_DEPENDENCIES.md`.*

2026-11-19. **No experiment was run. Wi-Fi: NOT-EXERCISED.**

**Rejected as solutions (per the brief and the evidence):**

- applying only #378;
- applying only #379;
- applying both without `4ccdaf0582`;
- inventing a reply;
- making the old model ignore 0x80;
- marking Wi-Fi exercised from a configuration test.

| | A: keep the pin, defer Wi-Fi | B: isolated adapter or independent harness | C: plan a migration to a newer FujiMod |
|---|---|---|---|
| Changes | none | Port `4ccdaf0582` (MT5931 reply, the virtual network, SDIO changes) plus `e0fa9c3e01`'s option plumbing onto `8ecd0309` in a separate workspace, and declare the button input (`c259aa8bc2`'s binding plus regenerated catalog data) in both catalogs | Move a separate, isolated FujiMod tree to a reviewed commit containing #378 and #379 (or their merge), then check our harness against it |
| Dependencies | — | 105 lines of new `Cargo.lock` dependencies (crate downloads); `virtual_network.rs` (+1,320); the catalog generator for regenerated files; very likely more upstream API between `8ecd0309` and `4ccdaf0582` (247 commits) | #378 and #379 (open, unmerged), or a later main; the private upstream repository tools may need a private upstream change/#990 (private, facts only: no code copied) |
| Build prerequisites | none | Rust `1.99.1` or the nightly; **none available outside the protected checkout** | **`nightly-2026-10-10`** (not present anywhere locally) plus crate downloads |
| Risks | none to the project; Wi-Fi stays unknown | high: a hand port of 2,200+ lines and generated data written for a newer base could pass for wrong reasons. It would no longer be "our pin" | API drift between our harness (the private upstream repository tools at `<private rev>`) and a newer FujiMod; large regression surface |
| Test coverage it would give | — | button-press delivery and the 0x80 exchange, but only as good as the port | the same, on upstream's own code; still emulator-only |
| Scope | 0 | several milestones; error-prone | one milestone once authorized, mostly mechanical |
| **Feasible now?** | **yes** | **BLOCKED**: no toolchain, no authorization to download crates | **BLOCKED**: no toolchain, no nightly, needs downloads |

## Decision for M36: Option A

Wi-Fi stays **NOT-EXERCISED**:

- no Wi-Fi experiment was run;
- the emulated firmware **did not** receive a Wi-Fi button event (the stock transport refuses the key);
- **no** MT5931 capability exchange occurred.

## What a future Option C experiment would need from you

1. **Written authorization** for an isolated directory outside the workspace, for example `<HOME>\Documents\Fuji-X100T\fujimod-spike`, holding a downloaded FujiMod source archive at a named commit. State the archive's size before downloading.
2. **Toolchain:** authorization to install `nightly-2026-10-10` (rustup, about 1 GB) into that directory, not into Jake's checkout. Copying Jake's 1.99.1 would not be enough.
3. **Crate downloads:** authorization for crates.io for that tree's `Cargo.lock`.
4. **Acceptance tests for that experiment:**
   - the firmware sees a `KEY_FUNCTION` (row 61) press;
   - query 0x80 arrives and is answered by an explicitly configured reply recorded in the run;
   - the WIRELESS COMMUNICATION screen is reached;
   - a whole-candidate stock memory watch shows 0 writes;
   - the reply bytes are reported as an emulator configuration, not as device evidence.
