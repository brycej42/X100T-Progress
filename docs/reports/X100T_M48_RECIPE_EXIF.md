# X100T M48: native recipe EXIF

*Recipe-in-EXIF is a FujiMod feature (FujiMod manual, Recipe in EXIF). The host transformation here is ours (`src/x100t_dev/recipe_exif.py`, M30). X100T research and development by Bryce Joles.*

2026-11-30. Evidence level: emulator JPEGs and static reading of firmware 1.11. No camera.

## Status: in-camera writing BLOCKED

The camera does not write the recipe into EXIF. The host transformation is unchanged and remains the supported path (inventory: RECIPE IN EXIF, HOST ONLY). No firmware code, buffer or allocation was changed for this feature.

## Measured layout of a stock JPEG (emulator, firmware 1.11)

| Item | Value |
|---|---|
| APP1 (Exif) | 65,468 bytes, little-endian TIFF; includes the IFD1 thumbnail |
| Headroom under the 65,535-byte segment limit | **67 bytes** |
| Then | APP2 segments of 136, 52 and 14,208 bytes |
| IFD0 | 12 entries: 0x010F, 0x0110, 0x0112, 0x011A, 0x011B, 0x0128, 0x0131, 0x0132, 0x0213, 0x8298 Copyright (`"    \0"`), 0x8769 Exif pointer, 0xC4A5 PrintIM |
| ImageDescription (0x010E), UserComment | absent |
| MakerNote | 772 bytes; offsets relative to itself |

Firmware strings: `Exif\0\0` at 0x1CB6CB4, 0x1CB6D3C and 0x1CBB1B0; `FUJIFILM` at 0x1CB6D30; PrintIM at 0x1CB6E54.

Code referencing them is in the still overlay, at 0x1CA0E50, 0x1CA1080, 0x1CA2704, 0x1CA6E74, 0x1CA7228, 0x1CA7EC0, 0x1CACCA4 and 0x1CAE9B8. These routines compare against `FUJIFILM` and `Exif` and handle orientation (0x112), Software (0x131) and DateTime (0x132). They read as Exif parsing and editing, for example playback rotation. The capture-time builder's buffer was not located.

## Why it is blocked

- An ImageDescription entry is 12 bytes plus its value. With 67 bytes of headroom, the value could hold at most 55 bytes, including its terminator and padding.
- Tags must be in ascending order, so 0x010E goes first in IFD0. That shifts the value area, so every absolute TIFF offset after it has to move:
  - IFD0 values;
  - the Exif, GPS and Interop pointers;
  - the IFD1 pointer and the thumbnail offset.
  The host tool does exactly this (`recipe_exif.py`).
- In the camera, the JPEG grows by the inserted bytes. That needs either:
  - the metadata buffer to have spare capacity, if header and image data are written separately; or
  - the compressed stream to move inside the output buffer, if they are written as one.
  **Neither the buffer's capacity nor the write layout is verified.**
- The milestone forbids speculative buffer expansion and unsafe relocation, so nothing was attempted.
- Reusing an existing field would overwrite unrelated EXIF data (for example the Copyright value), which is also forbidden.
- No FujiMod in-camera format was invented. Our host format is the one documented in `recipe_exif.py` (ImageDescription, IFD0) and in earlier milestones.

## Not tested in camera

None of the requested in-camera cases could run: C1–C7, names, films, card films, effects, missing recipes, long names, unsupported characters, repeats, restart, JPEG-only and RAW+JPEG. They remain host-tested through `recipe_exif.py` in the earlier milestones' tests.

## What would unblock it

1. Find the capture-time Exif builder and its output buffer: its address, its capacity, and whether header and stream are separate write requests.
2. Show that the buffer has at least the required spare bytes for every IMAGE SIZE and for RAW+JPEG.
3. Insert the tag into the header before the card write, rebasing offsets as the host tool does, with the 65,535-byte limit as a hard refusal.
