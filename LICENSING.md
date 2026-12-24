# Licensing

## This project's own work: GPL-2.0-or-later

Copyright (C) 2026 Bryce Joles.

This project's independently developed code is free software. You can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software Foundation, either version 2 of the
License, or (at your option) any later version. It is distributed WITHOUT ANY WARRANTY, without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. The license text is in [LICENSE](LICENSE) (GPL
version 2, unmodified).

**Covered:**
- the source in `src/`, `mod/`, `tests/` and `tools/`. Each source file carries
  `SPDX-License-Identifier: GPL-2.0-or-later`. JSON data files cannot carry comments, and are covered by this
  statement;
- `emulator-patches/verify.py`;
- the reports, documents, generated inventory and fault records in `docs/`, `inventory/` and
  `emulator-patches/unicorn-code-buffer/`, and the top-level documents.

**Exception: `emulator-patches/000*.patch` are GPL-2.0-only.** They modify FujiMod's GPL-2.0 files, so they follow
FujiMod's terms (see [emulator-patches/README.md](emulator-patches/README.md)).

## Compatibility with what this code works with

| Component | License | Relationship | Compatible? |
|---|---|---|---|
| FujiMod emulator and Python bindings (Jake Teton-Landis) | GPL-2.0, as FujiMod's public repository states (read 2026-11-21) | our Python imports the bindings at run time; nothing of FujiMod's is included | Yes. GPL-2.0-or-later code may be combined with GPL-2.0 code, and the combination is distributed under GPL-2.0 |
| Unicorn (vendored by FujiMod at `a2dfdfa0`) | GPLv2 (`COPYING`) | linked inside FujiMod's native module; our correction is a separate handler that changes no Unicorn file | Yes |
| Python, numpy, Pillow, pytest | PSF-2.0, BSD-3-Clause, MIT-CMU (HPND), MIT | used as libraries; not included | Yes |
| capstone | BSD-3-Clause | used by analysis tools; not included | Yes |
| LLVM/clang, binutils | Apache-2.0 with LLVM exception, GPL-3.0 | build tools only; their output is not published | Not applicable |

**No third-party material was relicensed.** None is included, so no license is asserted over anyone else's work:
- Taylor Chapman's engines, our adaptation of his halation engine, and the icon motifs are not included. They are
  authorized for our local use only.
- Jake Teton-Landis's private firmware facts, libraries and tools are not included.
- The ten held-back files are not included ([docs/HELD_BACK.md](docs/HELD_BACK.md)).
- `tests/test_m86_raw_conversion.py` is GPL-2.0-only: its `complete_jpeg` is a short Python port of the marker walk
  in FujiMod's emulator (GPL-2.0), credited in the file.
- libfuji's PTP/IP packet layout (MIT, Daniel Cook) is described as data in a run tool, with attribution; no libfuji
  code is included.

The published code that calls them only names their interfaces (function names, header names, structure layouts and
paths). [DEPENDENCIES.md](DEPENDENCIES.md) lists them. We found no existing copyright notice in any published file;
any later one must be kept as it is.

## Not covered

- **Fujifilm's firmware.** It is not included, and no firmware bytes, disassembly listings or decompiled code are
  published. The addresses, structure layouts and behaviors in the reports are technical facts this project found by
  analysis. Where a report describes instructions, it explains what they do in our own words.
- **Screenshots** show the emulated stock X100T interface, which is Fujifilm's design, for technical documentation.
  The GPL covers our arrangement and annotations, not Fujifilm's interface.
- **Names.** Fujifilm, X100T, X100VI and the film simulation names are Fujifilm's trademarks.
