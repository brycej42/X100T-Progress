# X100T checkpoint determinism

*FujiMod by Jake, whose emulator provides the keyframes. X100T research and development by Bryce Joles.*

2026-11-10. Emulator only. Contract: `X100T_BOARD_CHECKPOINT_CONTRACT.md`. Runner: `reports/checkpoint_qualify.py`. Records: `reports/checkpoint-qualify/{q-final,b-final,x-final}/qualify.json`, final build, 268,640 bytes of mod code, image SHA-256 `53a9fc1d468d6a4a…`.

## Questions and answers

| Question | Test | Result |
|---|---|---|
| Does a restored test equal a fresh one? | C3 recall, menu read, one shot. The first leg runs straight on from boot; legs 2 to 4 each start from a restore of `installed` | All four equal: whole-board state hash, JPEG SHA-256, every screen, stored values |
| Does repetition drift? | Three restores in a row | No drift: the three restored legs equal each other and the fresh leg |
| Is every mutation undone? | 11 negative controls, below | All 11 changed the digest, restored to the capture digest, and a probe afterwards equaled the clean probe |
| Would a bad restore be noticed? | One byte of mod state changed after a restore | `validate` reported it |
| Do independent processes agree? | `q-final` and `b-final` boot separately to `installed` | Identical state hash `11cdcffa7d600bc8…`, instruction count 376,350,000, ticks 28,866,598, NAND and card hashes |
| Does a checkpoint survive export? | `after-c3` exported from `q-final`, imported in `x-final`, a third process | Identical digest (state, 2,376,350,000 instructions, ticks, NAND, card), and the probe after it equaled `q-final`'s |
| Do nested points work? | `installed`, then `after-c3`, more work, then restore `after-c3`, `installed`, `after-c3` | Every restore matched its capture digest |
| Are bad uses refused? | Restore after `dispose`; capture with a key held | Both refused |

## Negative controls

Each starts from a restore of `installed`. "Changed" lists the digest parts that differed after the mutation. Every control then restored to the capture digest exactly, and the probe that followed (open the shooting menu on ISO, show, exit) produced the same state hash and screens as the clean probe.

| Control | Mutation | Changed |
|---|---|---|
| `iso` | ISO 400 through stock's menu | state, clocks |
| `wb_shift` | Recall C1: Daylight, R+3, B−2 | state, clocks, card |
| `auto_iso_preset` | Stock's AUTO1 popups | state, clocks |
| `film` | Film picker | state, clocks |
| `c3_recipe` | Recall C3: ISO 1600, DR200 | state, clocks, card |
| `nested_menu` | Custom setting popup left open | state, clocks |
| `saved_slot` | Film change, then EDIT/SAVE to C2 | state, clocks, card, **NAND** |
| `card_file` | One shot: a JPEG on the card | state, clocks, card; file tree shrank back from 1,053 to 760 bytes of listing |
| `timer` | 5 s of virtual time | state, clocks |
| `pending_shot` | Half then full press, restored mid-capture with both contacts pressed | state, clocks |
| `key_held` | MENU/OK held, restored while held | state, clocks, host key state |

"Clocks" is the instruction count and virtual ticks. Both recalls changed the card image and its revision; which write did so was not traced. It was undone with the rest.

## What this shows and does not

Shown, under emulation: restoring a checkpoint and replaying gives the same result as running on from a fresh boot, to the last instruction and pixel, for the operations above. RAM, NAND, card, device state, timers and pending input are restored together.

Not shown:

- Behavior on a camera. The emulator's determinism is not the camera's.
- Inputs other than those listed, other modes than P, other scenes.
- Checkpoints across emulator or mod builds. The digest includes the mod's code, so a different build is a different state.

## Earlier run

`q1` and `b1`, the same runner on the build before this milestone's parser change (267,200 bytes), passed every check above; their installed hash was `fb235aa4839ac924…`.
