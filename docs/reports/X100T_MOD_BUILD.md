# film-sims emulator build attempt

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. **Result: not built.** No mod code was compiled, linked or loaded. No region, ELF, patched unit, image or SD file exists. The build stops before compilation because `lib/films` is written for X70 table and menu layouts.

## Verified

| Item | X70 1.10 | X100T 1.11 | Evidence |
|---|---|---|---|
| Compatibility keys | `0xa6bfa0`, 13 columns, 2 rows, 3 keys | `0xa750d4`, 12 columns, 1 row, 2 keys | Table bytes; caller `0x8a1dd4` passes 1, 12, 2 |
| Compatibility rules | `0xa6c18c` | `0xa752a8` | Same caller |
| Film conversion slot | table +`0x668` | `0xb58bcc`, table +`0x64c` | Holds `0xa81c8c` |
| Bracket conversion | 6 slots, 1 shared table | 3 slots `0xb58bd4..dc`, 3 tables | Tables match X70 for 64 bytes |
| Bracket setter | One indexed routine `0x8fe464` | Three routines from `0x90326c` | Trace strings `eFsimBracket[0..2]` |
| Menu node | 36 bytes | 44 bytes | `menu_tree.descriptor` in facts |

Tests: `tests/test_film_port.py`.

## Why it stops

`mod.py --check`, run through `src/x100t_dev/mod_emulator_build.py`, reports:

```
Located menu descriptor differs from the compiled native Q/Fn ABI
```

This check is correct, so it was not bypassed. `native_node`, `native_setting` and the compiled native menu code read 36-byte nodes. On X100T the parent, children and records fields sit 8 bytes later.

## What the port needs

1. **Menu ABI.** 44-byte nodes in the shared native UI library and its generated tables.
2. **13 of 30 generator data symbols are not located.** Four availability tables and their four slots, the shared bracket table (replaced by three), `ui_film_picker_3_*`, and `ui_film_picker_5_alternate_node`. Inferred: X100T may simply lack some of these. Unknown: which.
3. **Generator instruction sites.** `0x8a2304`, `0x8a2324`, `0x8a232c` and `0x108a1b0` are X70 addresses with X70 opcodes. The compatibility caller is not same-code on X100T, so these need X100T sites.
4. **X70 resource metrics.** The generator copies text metrics from X70 at `0x130000+role*10`.
5. **Hook sites.** 13 of 28 distinct hook site and callee names are located in Jake's facts. All 12 processing `HOOK_BL` sites are located and were later verified and run; see `X100T_FILM_PROCESSING_REPORT.md`. The rest are UI, movie and import paths.
6. **Bracket order.** Which of the three X100T slots serves which bracket is unmeasured.

## Compiler limit

The pinned compiler is GCC 4.6.4, which has no Windows build here. The driver substitutes clang and ld.lld for ARMv7 soft float. Neither has been exercised on this code, and code bytes would differ from a reference build.

## Local changes

All in `.tools/` and ignored:

- `mod_emulator_build.py`, `run_patched.py`, `film_generator_edits.py`.
- `shims/sitecustomize.py` redirects Python reads of the target, facts and `lib.json` when `X100T_REDIRECT` is set. `overlay/` holds the copies.
- `arm-bin/` holds renamed copies of llvm-mingw tools.
- `.tools/arm-runtime/13.2.rel1/libgcc.a`, from Jake's `toolchains/arm_runtime.py`: a 129.6 MB hash-pinned download, of which only this target library was kept.

Also pulled `firmware/mapped/x70-110.elf` (18 MB LFS file). Git shows no change.

## NO SAFE REGION VERIFIED

Nothing here changes that status. Regions were never exercised.
