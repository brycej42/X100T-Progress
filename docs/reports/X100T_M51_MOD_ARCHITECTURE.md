# X100T M51: mod memory architecture

*X100T research and development by Bryce Joles. Grain, halation and Color Chrome are Taylor Chapman's engines (unchanged).*

2026-12-01. This design covers how the mod uses memory today and how it can grow without a loader. The model and its checks live in `src/x100t_dev/memory_layout.py`; every install writes the result (`reports/m51-prov/memory-layout.json`).

## Allocation classes

Allocations are kept in separate classes. None moves between them without new evidence.

| Class | Meaning | Members today |
|---|---|---|
| **Physically verified** | shown safe on a camera | **none**. NO SAFE REGION VERIFIED |
| **Candidate** (emulator-tested, physically unverified) | used by the default build; untouched by stock in every emulated path we ran | `0x4d0000–0x600000`: film adapter, menu data, mod image, mod state |
| **Stock lease** | memory stock allocates and returns | the 503,168-byte scratch lease from resource group `0x22`, held only during a still pass |
| **Experiment** | emulator-only, opt-in, never the default | `0x2488000–0x2568000` (`X100T_FX_SPILL=1`), UNKNOWN for hardware (`X100T_M51_ADDITIONAL_REGION.md`) |

## Regions and owners

The four candidate regions tile `0x4d0000–0x600000` with no gaps. Each has exactly one allocator, and each region's end is where the next one starts.

| Region | Range | Owner | Lifetime | Used / headroom (M51) |
|---|---|---|---|---|
| Film adapter | `0x4d0000–0x510000` | `film_processing_mod.py` | boot to power-off | 5,420 / 256,724 |
| Menu data | `0x510000–0x5a0000` | `film_menu.py`, `fx_menu.py` (`menu.place`) | boot to power-off | 147,320 / 442,504 |
| Mod image | `0x5a0000–0x5f0000` | `still_effects.build` | boot to power-off | 299,428 / 28,252 |
| Mod state | `0x5f0000–0x600000` | `still_effects.install`: 26 named STATE blocks | boot to power-off | 10,688 / 54,848 |

**STATE blocks** (`memory_layout.STATE_BLOCKS`) are the interface between mod and host. Each has an offset, a size, an owner and a lifetime. A new block is added to that table, and the overlap check rejects one that collides.

## Resident and per-pass state

Today everything in the mod image is resident from boot to power-off. Its state falls into two kinds:
- **Resident by need:** settings, recipes, favorites, menu state, card-film plan, parser tokens and file buffers. These must survive between passes or menu visits.
- **Per-pass by use:** Color Chrome `tables` (50,372), halation tables (36,168) and grain buffers (104,460), 191,000 bytes in total. Each pass rebuilds them before reading them, so nothing carries over between shots. They are resident only because `.bss` is part of the image.

This is where future capacity comes from. The per-pass state could move without changing what any pass computes, either:
1. **into the stock lease:** it fits in time, but it would raise the 503,168-byte requirement. It needs its own measurement of what stock leaves free in group `0x22`, so it is not done yet; or
2. **into a verified second region:** the spill experiment shows the mechanism works and the output is identical. It is blocked until a region is verified on hardware.

Either one frees up to 191 KB of the image without removing a function.

## Rules for growth

1. A new feature states its bytes, region, owner and lifetime, and the build and install checks enforce them.
2. Code that does not run inside the still pass is compiled for size (`SIZE_OPTIMIZED`). The photographic path stays at `-O2`.
3. Per-pass buffers are written before they are read. They hold no state between shots, so they can move later.
4. Resident buffers are kept to what must persist. A new resident buffer needs a reason in the budget.
5. No region is extended past its neighbor. A larger need means a new region with its own evidence.

## No loader

**There is no overlay or on-demand loader, and none is planned.** The image is installed whole and stays resident. Headroom is 28,252 bytes, and moving per-pass state gives up to 191 KB more. A loader would add card I/O, failure paths and code-placement risk for space the mod does not need.

## Failure behavior

- **Build:** a section outside `0x5a0000–0x5f0000`, overlapping sections, or an image file longer than the region raises `LayoutError`. Nothing is installed.
- **Install:** an adapter, menu data, image or STATE overrun, or overlapping STATE blocks, raises `LayoutError` before any write.
- **Spill experiment:** `.spill` outside its range fails the build. A non-zero range fails the install.
- **On a camera:** nothing applies. No physical install exists.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
