# Chinese graphics stop

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, and one stock routine run under emulation.

**Finding: the emulator lacked a legitimate operation.** It is not a firmware fault, a memory problem or an adapter effect, because no adapter was loaded.

## The stop

`unmodeled MMIO write4 at 0xfff79830, CPU0 PC=0xbd1000 value=0x1: Unknown graphics software-profile copy control 0x2`

The write is the copy trigger. `0xbd1000` is the shared register helper; the dispatcher is `0xbd12bc`.

## Comparison

Same session, same keys (`reports/boot/gfx`, `src/x100t_dev/gfx_stop.py`):

| Language | Copies | Control 1, full screen 720×480 | Control 2 | Result |
|---|---|---|---|---|
| Japanese | 51 | 51 | 0 | Completes |
| English | 89 | 89 | 0 | Completes |
| Chinese | 82 | 81 | **1**: 128×32, `0x43247000` to `0x4324b000` | Stopped |

The two buffers are adjacent and exactly one image apart (`0x4000` bytes). What was being drawn is **Unknown**, and why only Chinese asks for it in this session is Unknown.

## Firmware evidence

| Fact | Level |
|---|---|
| Stock builds control as `format << 8 \| format << 12 \| 2` in X70 `0xb6a990` and `0xb721c0`; X100T matches at `0xb6dd80` and `0xb755b0` | Verified statically (X70 reading, unique X100T code match) |
| `0xb721c0` has a CPU branch for the same destination, calling `0xb92ea0`, X100T `0xb96290`, with flip 0 and convert 0 | Verified statically |
| That routine, run on the emulated X100T on six patterns, writes top-down Morton 8×8 tiles with words unchanged. Flip 1 gives bottom-up; convert 1 differs | Verified under emulation (`reports/boot/gfx/tile1`) |
| Hardware control 2 does the same as that CPU routine | **Inferred**: stock treats them as alternatives. Not measured |

## Change

Local fork only: `.tools/x100t-dev/fork/fujimod/crates/`. `start_copy` accepts control 2 exactly, and `render::copy_tile` does the transform. Requirements stay strict: identical dimensions, complete tiles, no overlap, bounded RAM. Format codes other than 0 and every other control still refuse. Completion timing and IRQ reuse control 1's explicit assumptions.

Jake's `fujimod/` is unchanged. Two Rust tests cover the stock layout, and 23 graphics device tests pass.

## Result

Chinese now finishes the same session, and the sentinel and census both complete. See `X100T_MEMORY_SAFETY.md`.
