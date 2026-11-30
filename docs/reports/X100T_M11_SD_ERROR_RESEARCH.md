# X100T milestone 11: SD read-error limitation

*FujiMod's emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Unmodified stock with the milestone 10 mod loaded, one fresh boot. Script `reports/m11_sd_fault.py`; record `reports/m11-sd/f1/fault.json`. **The limitation stays: no emulator change, no fabricated response.**

## Sequence (VERIFIED THROUGH EMULATION)

1. One read CRC fault armed on the card, then the mod installed; the load starts.
2. The fault hits a multi-block read: command 18, sector 10,334, 0 bytes transferred (`fault_history`).
3. The emulator's SD host (`emulator-ip/src/sdhci/host.rs`, `data_error`) sets the data CRC error bit (`0x20` in `0x32`), raises the error interrupt, and **ends the request**.
4. Stock's handler reads normal interrupt status `0xfff50030` = `0x8000` (error interrupt) at `0x97dce0`, error status `0xfff50032` = `0x20` at `0x97dd30`, clears both by writing them back (`0x97dd0c`, `0x97dcbc`).
5. At 232,939,451 instructions, stock reads the buffer data port `0xfff50020` from `0x97dedc`. With no request the model refuses: "SD PIO without request" (`host.rs:926`).

## Stock code (VERIFIED IN STOCK FIRMWARE)

The routine at `0x97ded0` reads one word. It forms the address `0xfff50020`, the SD host's buffer data port, from a complemented immediate and a negative offset, loads one word from it, and stores the word at the pointer passed in r0.

Callers: `0x9b51c0` and `0x9b530c`. The first is a read loop:

Its first caller is a block-read loop at `0x9b5190`–`0x9b51c0`. The loop loads a wait timeout of `0x4e20` (20,000) and calls `0x9b45b4` to wait for a controller event, passing the timeout, an event buffer in its stack frame (offset −`0x3c`) and the value 4. It leaves the loop when the wait returns non-zero. On success it calls `0x9b3ed0`, advances the destination by `0x200` (one 512-byte block), and calls `0x97ded0` to read the port word by word.

So stock reads the port only after its wait returns success. After the CRC error, that wait still returned success on this path; the handler had cleared the error bits first. Why the wait succeeds, and whether stock would then discard the block, is **UNKNOWN**: `0x9b45b4` was not traced.

## Why the emulator is not changed

The SD host specification leaves a buffer-port read without Buffer Read Enable undefined. The emulator's rule is to refuse unmodeled hardware rather than answer. A "fix" would have to choose the data and the status a real controller returns after a CRC error, which needs a hardware measurement. **BLOCKED** until one exists. The card film loader is not changed to avoid stock's error path.

## What would settle it

1. Trace `0x9b45b4` and its event source under emulation to see which bit satisfies the wait.
2. A hardware register trace of a forced CRC error, which this project cannot make.
