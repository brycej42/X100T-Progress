# X100T milestone 13: SD boot and nonpersistent execution feasibility

*FujiMod, its SD-boot transform and EXR II recovery research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware and prior emulator runs only. `firmware/x100t/1.11/sd-boot.json` (read only), `research/sd-boot-transform.md`, `research/recovery-flash-free.md`, `research/exr-xpp-sd-boot.md` (read only). **No card was prepared, no boot file built, no camera operated.**

## Classification of each SD-boot mechanism

| Mechanism | Class | Evidence |
|---|---|---|
| X100T SD package layout (`ffsys.bin` header, `ffboot.bin` image) | **VERIFIED IN ORIGINAL X100T CODE** (layout resolves) | `sd-boot.json` `sd_packaging`: header `ffsys.bin`, image `ffboot.bin`, power-hold bit 0 at `+0x10` edit `0x300→0x301` |
| Load map (loader 256 KiB, kernels, units 2–6, section table at `0x89f000`) | **VERIFIED IN ORIGINAL X100T CODE** | `sd-boot.json` `load_map`, `emulator_confirmed: false` |
| Memory load destinations | **VERIFIED IN ORIGINAL X100T CODE** | load-map `address` per unit: loader `0x0`, kernels `0x40000`/`0xd0000`, units up to `0x1980000` |
| Transfer alignment | **VERIFIED IN ORIGINAL X100T CODE** | NAND page 2048, 64 pages/block, `destination_alignment` 32; loader block 131072 |
| Startup entry points / execution addresses | **VERIFIED IN ORIGINAL X100T CODE** | kernel entries `0x40020`/`0xd0020`, app entries `0x9413dc`/`0x10c1f08`, branch `0x1850` |
| Image size constraints | **INFERRED** | section-5 `declared_size` 6,108,768; method4 compression; envelope end `0x032a08ac` (`recovery-flash-free.md`) |
| Media initialization, error/fallback behavior | **VERIFIED ON X70 HARDWARE ONLY** / **UNKNOWN for X100T** | X70 has a demonstrated SD boot; X100T SD entry is unproven |
| Recovery dependencies | **UNKNOWN for X100T** | `sd-boot.json` `qualification.accepted: false`, four gaps |
| Boot-ROM handoff to a card image | **VERIFIED ON RELATED HARDWARE ONLY** (X70) | X70 ROM FAT path `0x8000082c`, handoff `0x80002298` to RAM 0 |
| A working X100T SD boot | **BLOCKED** | No X100T ROM, no X100T run; qualification not accepted |

## The four gaps that keep X100T SD boot unaccepted (VERIFIED IN ORIGINAL X100T CODE, from `sd-boot.json`)

1. Internal storage initialization, settings/calibration reads and writes are **not redirected** to the card.
2. Flash-free emulator equivalence **has not passed**.
3. Blank per-unit storage boot **is not established** by the transform.
4. Section payloads without a RAM destination **have no transport** (unit 7 is `payload-without-RAM-destination`).

This is the same `accepted:false` field the X70's own entry carries in the build gate, so it is a build-qualification state, not a statement that the X70 cannot boot. But for X100T there is additionally no ROM and no run, so the gap is real, not just a gate.

## X70 comparison (mechanism by mechanism)

| Mechanism | X70 status | X100T status | Compatible? |
|---|---|---|---|
| SD package recognized by ROM | DONE on hardware (`fujimod-release-x70-0.0.1.md`: "camera booted from the card") | No ROM, no run | **No evidence**; family inference only |
| Dual-boot card (stock + mod) | DONE on X70 | Not started | Depends on X100T ROM SD path |
| Section-table flag `0x008a0008=1` + suppressed reads | X70 edits traced and card-booted | X100T flag address is `0x89f008`-class (load-map section table at `0x89f000`); edits not built | Structure parallel; **unverified on X100T** |
| Loader byte layout | X70 loader `8a0c9920…` | X100T loader `90ecb72c…`, differs 5,351/262,144 bytes | **Not reusable**; must be regenerated per body |
| DRAM header | X70 header `79859bdd…` | X100T header `f62d62b2…`, one word differs | **Not reusable** unchecked |
| Flash-free card applies official update | DONE on X70 (SD track) | `Not yet` (public), unaccepted (facts) | **No** |

## Nonpersistent execution criteria, applied to X100T

A nonpersistent method would need all of these answered; none is for X100T:

| Criterion | X100T answer |
|---|---|
| How code reaches RAM | UNKNOWN (no proven X100T SD or USB ingress; FF80 reads RAM, does not load executable code via a boot path) |
| Which component authorizes it | UNKNOWN (ROM boot-source select unmeasured) |
| Where the code resides | A candidate scratch range exists (`0x4d0000`–`0x640000`), ownership UNKNOWN |
| How execution is transferred | UNKNOWN (ROM handoff convention unmeasured on X100T) |
| How original state is restored | UNKNOWN |
| Whether persistent storage is untouched | UNKNOWN (SD transform does not redirect storage) |
| Whether interruption bricks the camera | UNKNOWN; loader error traps dead-loop (`0x1f40`…) |
| How it returns to stock | UNKNOWN |
| Whether a failed attempt enters recovery | UNKNOWN |

**Verdict: X100T nonpersistent execution is UNVERIFIED / BLOCKED.** A located loader or USB function is not a method. No payload was created.

## The FF80 read path is not a code-load path

The X100T FF80 diagnostic read callback (`0x010aa3c8`, `X100T_M13_FF80_SERVICE_AUDIT.md`) reads RAM. On the X70 that same family, plus `app80` dispatch, is what the runtime RAM installer uses when stock diagnostic USB is available — but that installer runs inside the **installed application**, so it is not an independent recovery path and not a boot-time code loader. It cannot stand in for a ROM SD/USB ingress.
