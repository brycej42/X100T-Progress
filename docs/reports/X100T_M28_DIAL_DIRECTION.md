# X100T milestone 28: command-dial direction (Gate 4)

*X100T research and development by Bryce Joles. Encoder decoder data first published by itsties (justjake/fujimod #378, open), on Jake Teton-Landis's FujiMod catalog.*

2026-11-18. **Static and emulator evidence. No camera.**

## Established

**1. Firmware descriptor, located by us in the X100T image.** At `0xb66be4` the words are `0x30008, 0x30009, 1, 4, 0xb66c3c, 0, 0x945d20`:

- the command dial is GPIO **port 3 pin 8** and **port 3 pin 9**, the pins our provisional dial already used;
- its transition table is at `0xb66c3c`;
- `0x945d20` is a stub that returns 0.

**2. Transition table.** At `0xb66c3c`: `[0,1,0,0, 2,0,0,0, 0,0,0,2, 0,0,1,0]`, indexed by (previous phase, current phase). It is unique in the image and identical to upstream's `encoder-43` / `encoder-44` data. Each full phase cycle carries two event entries per direction.

**3. Emulator semantics.** The recorded probes are `reports/qfn/dial1` and `dial2`, using our provisional wiring, where "increase" means quadrature cycle sign −1. Read against the Q list order taken from the running board:

- every modeled detent moves the Q selection **two rows**;
- "increase" moves toward the start of the list, "decrease" toward the end.

Test: `test_dial_probe_steps_two_q_rows_per_modeled_detent`.

## Not established (left for M29)

- **Which decoder result posts which key.** The table yields results 1 and 2, and upstream maps them to events 43 (CMD_LEFT) and 44 (CMD_RIGHT). We have not traced that link in the generic driver.
- **Physical sense.** Which phase order a clockwise turn produces is a wiring fact. It needs a camera observation or a schematic, and **no guess is made**.
- **Detent calibration.** One click producing two rows in emulation suggests the shared encoder model (`phase_ticks` 120000, `rest_phase` 3, the same in ours and upstream's) emits a full cycle per detent where the hardware may emit half. This is unverified.

## Effect on the emulator

None. The provisional dial stays a local overlay, and no mapping was changed.
