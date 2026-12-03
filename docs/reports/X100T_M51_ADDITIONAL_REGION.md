# X100T M51: upstream's additional region (`0x2488000–0x2568000`)

*X100T research and development by Bryce Joles. The claim is itsties' (Ties) upstream work; it was read, not copied, and nothing was sent upstream.*

2026-12-01. Evidence level: static analysis of the 1.11 firmware, emulator watches, one emulator-only experiment. **Classification: UNKNOWN for hardware. Not adopted for the default build.**

## The claim

Upstream commit `<private rev>` (itsties, 2026-11-28), file `targets/x100t-111.json` (private source), read only in Jake's checkout with `GIT_NO_LAZY_FETCH=1`:
- a `spill_regions` entry named "cache-pre-text" at `0x2488000`, size `0xe0000` (917,504 bytes);
- it is described as untouched in a write watch over the strict cold boot to REC and the menu path, outside every memory reservation and the SD image's regions, and zeroed by the early runtime initializer (`initialization: runtime-zero`);
- its I/O policy says never to use it as an SD or NAND read destination.

Upstream has 41 newer commits since M50's `<private rev>`; none mention X100T, spill or bss. The claim is upstream's evidence, not ours. We verified it independently.

## Static analysis (`reports/m51-prov/spill-static.txt`)

- **Position:** the range lies above every firmware image; the overlay arena ends at `0x1f40000`.
- **movw/movt pairs:** none forms an address in `0x2400000–0x2600000`, the claimed range included.
- **Data words:** 11,600 words over the 224 claimed pages hold values in the range (about 52 per page). The 288 pages around it hold about 63 per page. The density is the same inside and outside, which looks like incidental table values, not pointers into the range. **Inconclusive:** no code was found that uses the range, but code can compute addresses in ways this scan does not see.

## Dynamic watches (`reports/m51-prov/spill-watch.json`)

**Scope:**
- CPU and modeled-bus reads and writes;
- physical addresses, uncached alias included;
- from the first instruction to the end of each run, default build, and `--halt` on the first access.

| Run | Path | Records |
|---|---|---|
| `m51-watch-menus` | every effect, recipe apply, save, favorite, PLAYBACK, auto power-off | **0** |
| `m51-watch-raw` | RAW+JPEG capture, power-off | **0** |
| `m51-watch-scene` | camera-side scene, card film 200, power-off | **0** |
| `m51-watch-control` | the same watch plus our STATE page `0x5f0000` | 2,000,000 (STATE writes; the watch works) |

## The experiment (emulator only, scope fixed before it ran)

**Scope:**
- `X100T_FX_SPILL=1` only; the default build is unchanged;
- zero-initialized still-pass state only (grain and the still-effects tables). Their contents are rebuilt every pass, so none needs initialized data;
- nothing is read from SD or NAND into the range.

**How it works:**
- linked as `.spill` (NOLOAD) at `0x2488000–0x24b6b64` (191,332 bytes);
- the installer checks that the range is zero and then zero-fills it itself, without relying on upstream's runtime-zero.

**Result:**
- the image drops from 299,428 to 108,081 bytes (headroom 219,599);
- every spill run equals its default-layout run (pixels, RAW, values, counters): manual every effect, RAW+JPEG, scene card 200, library, save (`reports/m51-prov/m51.json`, "spill");
- `m51-s-watch`: every recorded write is inside the `.spill` extent, by mod code (`0x5a0000–0x5f0000`) or the installer's zero-fill. The watch hit its 2M-record bound, because grain touches its state constantly;
- `m51-s-watch-rest` watched the rest of the claim, `0x24b7000–0x2568000`, through RAW+JPEG and power-off: **0 records** (`m51.json`, "spill_watch_rest").

## Classification

**UNKNOWN for hardware.** Untouched in these emulated paths only. Not exercised:
- movie, burst, Wi-Fi, HDMI and firmware update;
- real DMA timing;
- anything the emulator does not model.

The emulator can show that a firmware path we ran did not touch the range. It cannot show that the camera never does. The default build does not use the range, and the spill layout stays an emulator experiment (`memory_layout.SPILL`). Adopting it needs hardware evidence under the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
