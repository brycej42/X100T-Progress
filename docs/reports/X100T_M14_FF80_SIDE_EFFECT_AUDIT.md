# X100T milestone 14: FF80 service side-effect audit

*FujiMod and the FF80/app80 research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static X100T firmware and public catalog behavior. Extends `X100T_M13_FF80_SERVICE_AUDIT.md`. **No hardware operated. No live command byte sequences or operational procedure are produced.**

## Standard applied

The upstream service layer is conservative: unknown commands stay opaque, cancellation does not prove the camera stopped work, a successful USB transfer does not prove physical success, and some operations erase, format, write configuration or start async work. This audit holds X100T entries to the same standard.

## The memory-word handler is address-validated (VERIFIED IN ORIGINAL X100T FIRMWARE)

`service_media_memory_word` (`0x24`, handler `0x10e2ee4`) — the "read a word" path — does **not** blindly dereference. It:

1. reads four 16-bit request fields (`ldrh [r0,#4/6/8/0xa]`), decodes each via `0x947ad0`, and assembles a 32-bit address;
2. **rejects a misaligned address** (`tst r5,#3; bne reject`);
3. **range-checks the address** (`add r3,r5,#0xc0000000; cmn r5,#0xe0000001; cmnhi r3,#0xe0000001; bhi reject`) before acting.

So even the read path has guards. This is a real control, but it is a *word* read/write through a validated address, **not** a jump-to-RAM: no app80 entry transfers execution to a caller address.

## The bulk-read callback is session-gated (VERIFIED IN ORIGINAL X100T FIRMWARE)

`0x10aa3c8` first tests a session flag at `0x153648`; if set it clears the flag and returns `0x100` (stop). It then checks `0x163347c` and `0x17c7b38`. The read is gated on service-session state, not freely callable.

## Per-entry side-effect classification (relevant entries)

| Code | Label | Direct side effect | Persistent write | Async / reboot | Class |
|---|---|---|---|---|---|
| `0x24` | memory_word | validated word read/write | none by itself | none | guarded RAM access |
| `0x30` | storage_status | status read | none | none | read |
| `0x28` | erase_storage | **erases storage** | **yes** | possibly async | **DESTRUCTIVE — excluded** |
| `0x31` | format_storage | **formats storage** | **yes** | possibly async | **DESTRUCTIVE — excluded** |
| `0x60`/`0x62` | parameter load/store | per-unit parameter R/W | **yes (store)** | none | calibration-touching — handle with care |
| `0x61` | parameter reset | resets a parameter | **yes** | none | **DESTRUCTIVE — excluded** |
| `0xb1` | adjustment_request_reset | requests reset, `next_mode` 1 | maybe | **reboot/restart** | restart effect |
| `0xa3` | update_select_mode | selects update mode | maybe | mode change | update-related |

## Why no X100T workflow is called "read-only"

For a purported read-only operation, all of these must be reviewed: session entry, command setup, diagnostic pointer setup, shared helper calls, the completion callback, and the **service exit**. On the X100T:

- the handler body and address guards are reviewed (above),
- the session gate is located,
- but **the service exit is unreviewed for X100T** (`research/service-exit/` has no X100T entry; the X70 required restoring the debug gate `0xf7` on exit), and the completion callback chain is not fully traced.

Because one phase (exit) is unreviewed, **no FF80 workflow is classified read-only** for the X100T. The destructive classes stay excluded. No command bytes, pointer-setup sequence or operational camera procedure is produced here.

## Scope

All of the above is **VERIFIED IN ORIGINAL X100T FIRMWARE** (static main firmware) for the code, and **UNKNOWN** for any hardware behavior — no X100T FF80 session has run.
