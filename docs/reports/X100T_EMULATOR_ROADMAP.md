# X100T emulator roadmap

*FujiMod by Jake. X100T research and development by Bryce Joles.*

## The 15 emulator milestones

Four emulator stages plus eleven stock feature rows, from `tools.bringup x100t --plan` and
`fujimod/catalog/progress/x100t/1.11/progress.generated.json`.

| Milestone | Recorded | Observed in this workspace |
|---|---|---|
| rec | pass | **Reproduced:** UI 3 / system 1 after retained-media restart |
| menu | pass | Native keys reproduce menu and cursor movement |
| emulator-sd-boot | not run | Not attempted; excluded by the no-SD-image rule |
| emulator-updater | not run | Not attempted |
| record-picture | not run | **Stock capture saves a JPEG**, with borrowed X-E2 data |
| record-movie | not run | Blocked: no codec model |
| control-input | not run | Rear keys work; full set not tested |
| focus | not run | Not tested |
| lens | not run | Not tested |
| film-simulations | not run | **All 11 selected in real REC; no progress record written** |
| playback-picture | not run | Not tested; a JPEG now exists to play back |
| playback-movie | not run | Blocked by capture |
| develop-raw | not run | Blocked by capture |
| sd | not run | **Stock FORMAT and file writing work** |
| control-layout | not run | Not tested |

No passing or failing result was recorded by this work. A failing test here is not a stage failure.

## X100T against X70

| Area | Finding | Status |
|---|---|---|
| Processor | Same SoC id `exr2`, 512 MiB declared | Verified in catalog; DRAM population unmeasured |
| Firmware mapping | Different section sizes; key tables `-0x11590`, curves `+0x3000` | Verified |
| Settings | fsim at `+0x88` (X70 `+0x8C`); `+0x8C` is DRange | Verified |
| Display | Top-level `display` null; graph has scanout; 720×480 framebuffer | Verified by capture |
| Controls | 25 controls; aperture ring and EVF/OVF lever are X100T-specific | Verified in catalog |
| Storage | Top-level `nand` null; graph has `NandController`; erased medium boots | Verified |
| Sensor | No sensor block in catalog; X-E2 data used in memory | Verified absent; borrowed data works |
| Lens | Mixed-width dual counter, not X70 banked lens | Verified in catalog |
| Image pipeline | Catalog has no still chain; shared X-E2 graph devices work in memory | Verified |
| Bus 1 | Three endpoints; address 10 unmodeled | Verified |

Device kinds only in X70: AFExtractionControl, ApproximateJPEGEncodeControl, AvcCodecControl,
BankedLensController, ImageCombination, ImageScaler, ImageTransferControl, ImageWarpControl,
MemoryReadback, PrefilterControl, PulseTimerControl, RawStatisticsControl, WindowAnalysisControl,
X70SensorCaptureDMA, X70StillISPControl.

## Next milestones, in order

Done: bank-to-shadow comparison; system mode 1; virtual card; 11-film sweep in real REC; stock capture.

1. **Load the first mod in the emulator** from the local target candidate, starting with `film-sims`.
2. **Trace the setter to shadow path** in execution with instruction points on the seven candidates.
3. **Record `film-simulations` properly.** Adapt `tools.walkthroughs stock` for X100T. Needs your approval, since it writes shared progress records.
4. **Correct symbols** in a local mod target, then load one mod in the emulator.
5. **Port the still chain** from X70 only with X100T-specific evidence.

## Closest step to a working X100T emulator

Item 1. Stock X100T now boots, shows live view, formats a card and takes a photograph in the emulator. The next major step is running FujiMod code on it.
