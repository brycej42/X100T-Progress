# Safety

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

This repository is for development, reverse engineering and emulator experimentation. It is **not** firmware for a
camera, and nothing in it has been run on a physical X100T.

- **Emulator only.** All results come from an emulated X100T. Emulator timing is not camera timing, and the still model uses borrowed X-E2 sensor data, so colors say nothing about the X100T's accuracy.
- **Unverified memory.** The modification lives in a candidate region `[0x4D0000, 0x600000)` that is **not verified** safe on hardware. Effect working memory is leased from stock's image-resource group `0x22`; that the slot is free is inferred from emulated sessions only. The mod image is 311,529 bytes (16,151 bytes of headroom), checked at build and
install. An additional range at `0x2488000`, from an upstream claim, is UNKNOWN for hardware and off by default. See `docs/reports/X100T_MEMORY_SAFETY.md` and `X100T_PHYSICAL_TEST_READINESS.md`.
- **Open unknowns:**
  - flash ledger entry F14 is UNKNOWN;
  - the uncached-memory bit `0x40000000` is inferred;
  - movie files are not saved in emulation; phone transfer and PC AUTO SAVE run only in experimental emulator builds;
  - continuous bursts skip the effects by design.
- **Not published:** no firmware, no modified firmware, no installer, and no boot-media tooling.
- **Use on a camera** would need hardware evidence this project has not gathered: the gates in `docs/reports/X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md`. Do not try it.
