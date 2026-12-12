# X100T M67 — SHAPE AND ASPECT

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C. **Status: investigation only. No aspect ratio was added; 65:24 is not implemented.** The capture
contract the brief requires before an implementation is not established.

## 1. The target (FujiMod manual, read only, paraphrased)

FujiMod's SHAPE AND ASPECT page offers:

* the ratios 17:6, 65:24, 2.35:1, 16:9, 3:2, 4:3, 5:4, 7:6 and 1:1;
* custom ratios;
* FRAMING GUIDELINE options.

The page says nothing about RAW, output dimensions or conversion. It is the X70 manual and is not X100T evidence.

## 2. What is known on the X100T

| Fact | Evidence |
|---|---|
| Stock crops the still encode, not the sensor readout | M67 geometry runs (X100T_M67_RAW_CONVERSION_GEOMETRY.md): every IMAGE SIZE's shot packet is 4896 × 3264; the main request's +0xa0/+0xa4 give the encoded size (e.g. 16:9 0x1320 × 0xac8, 1:1 0xcc0 × 0xcc0) |
| The mod's pass reads that window | `saved_window(request + 0xa0, request + 0xa4, …)` in `mod/x100t_still_effects.c` |
| RAW CONVERSION ignores the shot's size | every conversion encodes 4896 × 3264 |

A 65:24 output (4896 × 1808) would therefore look like a narrower request window. The window alone is not the
contract, though.

## 3. Upstream references, verified statically

Stock X100T 1.11 image (`stock_image.load('x100t-111')`), disassembly with the scratchpad tools `x100t_disasm.py` and
`x100t_callers.py`. Nothing was executed.

| Address | Finding |
|---|---|
| 0x019e769c | function entry in overlay 48 (0x1980000–0x1c92400, the overlay arena); 0x40-byte frame; one caller, 0x19e79b4 |
| 0x019e794c | function entry; switch on r0 with cases 1, 0x1e, 0x42, 0x4c, 0x4d, 0x4e; callers 0x19ea5e0, 0x19eb2ec, 0x19eb304, 0x19ec4f4 |
| 0x01817350 | outside the loaded units: a RAM structure; handles read at +0x10 and +0x18 |
| 0x0117c80c | resident function; when [0x1817350 + 0x10] is set it calls 0x9c5b38(handle, 0x10); no direct callers (reached through a table) |

The addresses exist and have the shapes described, but their semantics (what each case or handle does to a capture)
are **not verified**. They are overlay code, so whether they are resident during a shot also needs a trace.

## 4. Why nothing was built

A new aspect needs every one of these established first. None is established on the X100T:

1. **The capture allocations.** Which buffers size from the request window, and whether a narrower window is
   accepted without a stock path assuming the IMAGE SIZE table.
2. **EXIF.** PixelXDimension/PixelYDimension and the IMAGE SIZE tag have to match the encoded frame.
3. **Preview and thumbnail.** The RAF's embedded preview, the JPEG thumbnail and the playback view.
4. **Playback and RAW CONVERSION.** Playback of an off-table size, and conversion, which always encodes L 3:2
   (geometry report).
5. **Framing.** A framing guide in the EVF/LCD live view; the X100T's OVF has no electronic framing.

An implementation that only narrowed +0xa4 would produce files whose metadata, previews and playback were never
verified. The brief forbids that, so 65:24 remains deferred.

## 5. Next evidence needed

* A begin-log trace of a 16:9 shot listing every request word and buffer that differs from 3:2. The geometry runs
  already show +0xa0/+0xa4; the full request diff is the next step.
* EXIF and preview dimensions of the stock 16:9 and 1:1 shots in `qual67` (files on hand, not yet decoded).
* A trace of when overlay 48 is resident during a shot.

NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.
