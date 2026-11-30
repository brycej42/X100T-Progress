# X100T native ISO trace

*FujiMod by Jake, whose X70 decomp and recipe notes were research references only. X100T research and development by Bryce Joles.*

2026-11-06. Camera: Fujifilm X100T. Firmware 1.11. `FPUPDATE.DAT` SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d`. Instruction mode: ARM (32-bit words, APCS prologues) throughout. **Nothing here ran on a camera.**

Addresses are runtime addresses. Image offset is address minus the unit base: `0x8a0400` (0x33e120 bytes) for `0x8a…` to `0xbd…`, and `0xf52b00` (0x5d3660 bytes) for `0xf5…` to `0x152…`. Units come from the checked load map in `src/x100t_dev/stock_image.py`.

Labels: VERIFIED IN STOCK FIRMWARE (read from X100T bytes), VERIFIED IN EMULATION (observed on an unmodified emulated boot), INFERRED, UNKNOWN, BLOCKED, NOT SUPPORTED.

## Corrections to earlier records

| Earlier statement | Finding | Label |
|---|---|---|
| "`ISO_PSAM` at offset `0x1D0`" | `0x1d0` is a stock **setting ID**, not a structure offset. Its value is a byte in the profile store, below | VERIFIED IN STOCK FIRMWARE |
| "The expected code table is absent", as a blocker | No per-mode ISO setting has a table on X100T. Stock maps every ISO value through generic setting `0x1ce` (`0x91530c`, `0x915294`, `0x9151dc`). Nothing is missing | VERIFIED IN STOCK FIRMWARE |
| Fact `ui_input_set_iso` = `0x9031fc` | Wrong. That routine writes input `+0x88`, the film word, and is called from the film apply routine. The ISO input setter is `0x901368`, writing `+0x84`. The body matched X70 only because input setters share one shape | VERIFIED IN STOCK FIRMWARE |
| `0x8a1464` as a settings snapshot (said in passing during this work) | It copies `0xc8c0e0` to `0xc93578`, 0x1354 bytes: menu cursor state. ISO changes there only move cursor fields (`reports/iso-trace/field-d`) | VERIFIED IN EMULATION |
| X70's per-mode banks | X100T's key table sends modes 0, 29, 31 to 36 to `0x1d0`, and 44 to `0x1d4`. X70's separate multiple exposure and panorama ISO banks do not transfer | VERIFIED IN STOCK FIRMWARE |

## The chain

Unmodified emulated boot, English media, P mode (record mode 33). Evidence: `reports/iso-trace/trace-d`, `sweep-d`, `dr-d`, `cancel-e`, plus `reports/iso_chain*.py` and `iso_static*.py`.

| Step | Routine | Evidence |
|---|---|---|
| Key event in the popup moves the row | Stock menu | Each cursor move applies at once |
| Menu handler | `0xf95174`: `bl 0x10810bc` with setting and row read from frame state `+0xb0d0`, `+0xb0d4` | Trace: `apply_setting 0x1ce 0x9 lr 0xf95178` |
| `ui_apply_setting(setting, row)` | `0x10810bc`, 3-column map at entry, then a switch | Trace, disassembly |
| ISO case | `0x1083928` | Disassembly below |
| Save | `0x91530c(mode, row)`: key = `[0xabcdbc + override(mode)×4]`; code = `map(0x1ce, row, 0, 1)`; `0x8a090c(key, code, 0)` | Trace: `setter 0x1d0 0xc` |
| Profile write | `0x8a9bb8(0x1d0, code, 0, 7)` | Trace |
| Apply | `0x90c8bc(mode)`: reads, checks, then `0x901368` (ISO), `0x9013d8` (limit), `0x901448` (slow shutter) | Trace: `input_set_iso 0xb` |
| Reconcile | `0x9136d0(0x38)`: reapplies ISO, then `0x90cc04` for dynamic range | Trace |
| Follow-up | `0x90eb78(mode)` | Disassembly; role UNKNOWN (move detect on X70) |
| Live word | `0xca2788` = input `+0x84`, one writer: `0x9013d0` | VERIFIED IN STOCK FIRMWARE |
| Dynamic range live word | `0xca2790` = input `+0x8c`, set by `0x9033bc` | Trace |
| Consumers | EXIF ISO follows the live state; readers of the word include `0x107d6e4`, `0x10857a0`, `0x108bc04` | EXIF VERIFIED IN EMULATION; the scan is partial, since it only catches `base + 0x84` near the base load |

At `0x1083928`–`0x1083954` the ISO menu commit path loads the record-mode word at `0x00ca2704` and makes four calls in order: the save routine `0x91530c` (record mode, selected table row), the apply routine `0x90c8bc` (record mode), the reconcile routine `0x9136d0` (the constant `0x38`) and `0x90eb78` (record mode). It then branches to the handler's common exit at `0x1084c18`.

The save routine `0x91530c` first calls `0x9148c0`, which returns the record mode after stock's forced override. It uses that mode to index a table of word pointers at `0x00abcdbc`, and returns without saving when the entry is zero. Otherwise it calls `0x8a1600` with the setting id `0x1ce`, the table row, 0 and 1, which converts the row to its profile code and stores it.

A separate branch before the case maps values when a frame state field equals 7, as X70's `field_ce08` does. Not reached in these runs; its condition on X100T is UNKNOWN.

The same handler serves every shooting mode: the mode only selects the profile key. Modes other than P were not run.

## Data format

Code table `0xa82ae8`, 31 rows of 16 bytes, on setting `0x1ce`. Equal to X70's. Columns: 0 is the row index, 1 is word 0 (profile code), 3 is word 2 (input, and the live word for manual values). Word 3 is the display number where one exists.

| Menu cursor | Label | Table row | Profile code | Live word |
|---|---|---|---|---|
| 19 | L(100) | 7 | 10 | 8 |
| 18 to 3 | 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400 | 8 to 23 | 11 to 26 | 10 to 25 |
| 2 | H(12800) | 25 | 28 | 27 |
| 1 | H(25600) | 26 | 29 | 28 |
| 0 | H(51200) | 27 | 30 | 29 |
| 20 | Not selectable: the cursor skips it | | | |
| 21, 22, 23 | AUTO1, AUTO2, AUTO3 | 28, 29, 30 | 1, 2, 3 | 2, 3, 4 |

Every row above was selected on stock and read back (`reports/iso-trace/sweep-d`). Labels were read from panels. Table rows 0 to 6 and 24 are not offered in P mode, and a recipe cannot reach them. Three representations exist: table row (menu, availability), profile code (storage), and live word (consumers). Display numbers come from word 3 and resources.

## `ISO_PSAM`

| Question | Answer | Label |
|---|---|---|
| Base structure | Profile store `0xc97ae4`, bank stride `0x1710` | VERIFIED IN STOCK FIRMWARE |
| Current value | Byte at `base + bank×0x1710 + 0xdb`: `0xc97bbf` bank 0, `0xc992cf` bank 1 | Handlers `0x8ae2ac`, `0x8a63a4`, and a RAM diff agree |
| Slot value | Byte at `base + bank×0x1710 + slot×0x100 + 0xf46` | VERIFIED IN STOCK FIRMWARE |
| Width | 8 bits (`ldrb`, `strb`) | VERIFIED IN STOCK FIRMWARE |
| Default | Code 11, ISO 200, for the current slot | Handler `0x8a63dc` |
| Holds | The requested profile code. Auto presets are codes 1 to 3 | VERIFIED IN EMULATION |
| Writers | `0x91530c` through `0x8a090c`, stock's profile copy `0x8b46ec` | Trace, code |
| Readers | `0x9151dc`, `0x915294`, BASE store `0x107df0c`, others in `reports/iso-trace/static3.txt` | Code; `mov #0x1d0` also matches unrelated constants |
| Persistence | Listed in stock's custom copy, and survives power off | Code; emulated cold boot in `X100T_ISO_EMULATOR_VALIDATION.md` |
| Preview or committed | Bank 0 changes on every cursor move. Bank 1 follows only on OK | VERIFIED IN EMULATION |
| Additional fields | The live word, and the Auto preset settings below | VERIFIED IN STOCK FIRMWARE |

## Preview, commit, cancel, recall

| Action | What stock does | Evidence |
|---|---|---|
| Move in the popup | Full apply: profile bank 0, live word | `move-17` |
| OK | No ISO write. Bank 1 catches up | `confirm-17`, RAM diff |
| BACK | Bank 0 returns to bank 1's value with no `0x8a090c`, `0x8a9bb8` or profile copy, then `0x9136d0(0)` reapplies | `cancel-e`: byte 15 to 14 within one poll |
| Slot recall | `0x107f4a4`: copy `0x8b46ec` writes 42 settings including `0x1d0`, then `0x107de90` | Earlier traces, code |
| BASE | `0x107df0c(0x51)` restores values stored by `0x107df0c(1)`: ISO, Auto presets, DR, WB, Kelvin, NR, film, tones, color, sharpness near `0x152f3dc` | VERIFIED IN STOCK FIRMWARE. No white balance shift in that list |

The routine that performs the BACK byte restore is UNKNOWN. It runs before `0x10850e0`, and it is not `0x4352c` for that range. The behavior is verified.

There is no single exported "set ISO" routine with a return value. `0x10810bc` is the complete menu path, and `0x91530c` plus `0x107de90` is the path recall already uses.

## ISO and dynamic range

Stock never refuses an ISO because of dynamic range. It keeps the stored value and resolves the effective one. Stock with DR400 stored (`reports/iso-trace/dr-d`):

| ISO | Effective DR word |
|---|---|
| 800 to 1600 | 3 (DR400) |
| 400 to 640 | 2 (DR200) |
| L(100), 200 to 320 | 1 (DR100) |
| 2000 to 6400 | 3 |
| H(12800) | 1 |
| AUTO1, AUTO2 | 3 |

Returning to ISO 1600 restores 3, so the stored DR400 survives. With DR400 stored at ISO 200, stock's popup highlights DR100 and grays out DR200 and DR400. Rows disabled at each ISO are measured in `X100T_ISO_EMULATOR_VALIDATION.md`.

`0x90cc04` is X100T's `ui_apply_available_dynamic_range`, and it runs after the ISO step inside `0x9136d0` and `0x107de90`. So stock's order is ISO, then DR. The menu state routine is `0x10857a0`; 2 means disabled.

## Auto ISO

| Finding | Label |
|---|---|
| Selecting AUTO1 to 3 stores code 1 to 3 in `0x1d0`, the same path as manual | VERIFIED IN EMULATION |
| Table rows 28 to 30 have no second column and reuse inputs 0 to 2 | VERIFIED IN STOCK FIRMWARE |
| The live word then holds a value derived from the preset (2, 3, 4 observed), not a manual input | VERIFIED IN EMULATION; derivation by `0x914ccc` INFERRED |
| Preset fields are separate settings through per-mode tables, indexed by mode × 3 + preset: base `0xabc644`, availability `0x1d7` | VERIFIED IN STOCK FIRMWARE |
| Limit word `0xca2d68`, slow shutter word `0xca27b0`, availability `0x1f1` | VERIFIED IN STOCK FIRMWARE |
| Stock shows ISO BASE, ISO LIMIT and minimum shutter on the popup footer (200, 3200, 1/60 on AUTO3) | VERIFIED IN EMULATION |
| Stock's custom copy lists 27 preset settings | Code |

Recipes do **not** apply Auto ISO. `iso` values −1 to −3 and `auto_iso1` to `3` stay `partial`. NOT SUPPORTED this milestone. Needed: map each schema field to stock's three preset settings per mode, check their tables, and define what a preset edit does to slots and BASE.

## Unresolved

- The routine behind the BACK restore.
- `0x90eb78` and the `field_ce08 == 7` branch on X100T.
- Modes other than P. Movie uses `0x1d4`.
- Whether RAW quality changes the extended rows here. Not run.
- Sensor gain and metering: see the validation limits.
