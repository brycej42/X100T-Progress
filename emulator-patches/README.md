# X100T emulator patches for FujiMod

Our runs used a local fork of Jake Teton-Landis's FujiMod emulator. This directory holds every source change that
fork makes, as patches, so that anyone with FujiMod can rebuild the same emulator. It holds no FujiMod files, no
build output and no firmware.

| | |
|---|---|
| Base | FujiMod `8ecd0309ec162d01b399c48637f2fa80e9eee4e1` (2026-11-02, "Preserve packed luma and chroma through RAW preview scaling") |
| Unicorn | the base's submodule pin, `a2dfdfa01546f57f45e6afec2384ef34b4de9044` (Jake Teton-Landis's public Unicorn fork). **Unchanged**: the fork's Unicorn tree is identical to that commit, file for file |
| License | **GPL-2.0-only** (see below) |
| Changed files | 4 Rust files in 4 crates; nothing else |

## Patches

| Patch | Files | What it does | Why |
|---|---|---|---|
| `0001-graphics-tile-upload.patch` | `emulator-graphics/src/render.rs`, `emulator-exr2-gpu/src/lib.rs` | Accepts graphics copy control 2 as a top-down Morton 8×8 tile upload, the layout of stock's own CPU fallback at `0xb96290`. It needs identical dimensions, is never in place, and records its own pixel semantics. Every other control is still refused. Two unit tests. | Stock X100T uses it for image uploads (the Simplified Chinese run, `docs/reports/X100T_CHINESE_GRAPHICS_STOP.md`) |
| `0002-x100t-usb-charge-controller.patch` | `emulator-exr2-i2c/src/secondary.rs` | Admits the X100T's USB charge controller at I2C address 10 on the secondary bus when the board contract declares banked read registers (`0x80 + r`). Other addresses are unchanged. | Power-off polls it; without it the run stops at bus 1 address `0x0A` (`docs/reports/X100T_M38_POWER_OFF.md`, `X100T_M39_POWER_OFF.md`) |
| `0003-face-result-latency-override.patch` | `emulator-exr2-isp-face/src/face_results.rs` | Reads `X100T_FACE_RESULT_TICKS`, falling back to the declared 400,000 ticks. Unset, it behaves like the base. | A research knob for shot-timing sweeps (`docs/reports/X100T_BRACKET_REPORT.md`); not a hardware fact |

The fork also lacks the base's `apps/` (the browser app), which our runs do not use. The fork's `.glb` scene
assets are Git LFS pointers to the base's files, not changes.

## Apply and verify

```sh
git clone https://github.com/justjake/fujimod
cd fujimod
git checkout 8ecd0309ec162d01b399c48637f2fa80e9eee4e1
git submodule update --init crates/emulator-cpu-unicorn/vendor/unicorn
python ../X100T-Progress/emulator-patches/verify.py . --apply
```

`verify.py` refuses any other HEAD and runs `git apply --check` for each patch. With `--apply`, it applies the patches
and compares the four patched files with the SHA-256 values of the fork our sealed runs used. We ran it on a fresh
clone of the base, and all four matched.

Then build the Python bindings with FujiMod's own procedure. **A rebuilt `_native` module will not have our hash.**
`src/x100t_dev/emulator_identity.py` accepts only our build (`bd5b709e…`). If you build your own, change
`APPROVED_SHA256` to your build's hash, after checking that your sources match the patched-file hashes above.
Build reproducibility across machines has not been tested.

## The Unicorn code-buffer correction

This correction is **not** a source patch. It is our Python handler `src/x100t_dev/code_buffer_commit.py`
(GPL-2.0-or-later), which `import x100t_dev` installs after the emulator identity check. Unicorn is left unchanged.

**The defect.** On Windows, Unicorn reserves each core's 128 MiB translation cache and commits it 4 MiB at a time,
from a vectored exception handler (`qemu/accel/tcg/translate-all.c`, `code_gen_buffer_handler`, at the pinned commit).
Near the end of the reservation it means to commit only what is left. Instead it computes the size from the end of a
full 4 MiB request, so the size stays 4 MiB. When the faulting write lies in the last 4 MiB, the request runs past the
reservation. `VirtualAlloc` then fails, the handler passes the fault on, and the process exits with `0xC0000005`.

**The correction.** It acts only on an access-violation write to a reserved, uncommitted page of a private
`PAGE_EXECUTE_READWRITE` allocation of exactly the cache size, where a 4 MiB request would run past the allocation.
It commits from the faulting page to the allocation's end and resumes. Everything else goes to the next handler
unchanged.

**Evidence** (`unicorn-code-buffer/evidence/`, also `docs/reports/X100T_M42_NATIVE_EXCEPTIONS.md` and
`tools/m42_tools/av_*.py`):

| File | Shows |
|---|---|
| `av_history.json` | 78–79 handled commit faults in each of 22 saved full regressions (M32–M42): Unicorn's normal on-demand commits, printed by Python's faulthandler |
| `probe-long.json`, `probe-faulthandler.json` | One board: 2 faults at construction (one per core), 2 more by 60 M instructions, each a write at the allocation base or 4 MiB past the last commit |
| `m42-crash-av2-full.av.jsonl`, `.exit` | The shutdown reproducer: 36 commits. The last, at offset `0x7c07000` of `0x8000000`, would end past the reservation. Exit `0xc0000005` |
| `m42-crash-av2-no-recall.av.jsonl`, `.exit` | Control without the recall: 34 commits, highest `0x7404000`. Exit 0 |
| `m42-crash-fixed-full.av.jsonl`, `.exit` | The reproducer with the correction: power-off completes, exit 0 |

The decision rule is tested by 11 parametrized cases in `tests/test_m42_native_and_film.py`. At M43 the rule was
widened to judge the faulting address rather than the faulting module, after a crossing write by the C runtime's
memory copy (`docs/reports/X100T_M43_NATIVE_GRAIN.md`).

Still open: the defect remains in Unicorn for anyone not importing `x100t_dev`, and a fault on a native thread that
does not hold the GIL would wait for it. Every observed fault was on the Python thread.

## License

FujiMod's public repository states that its tooling, emulator and bindings are under GPL-2.0, and its emulator links
Unicorn (GPLv2). We read that statement on 2026-11-21 (`docs/reports/X100T_M39_FUJIMOD_PARITY.md`). The base commit
itself carries no license file. These patches modify FujiMod's files, so they are offered under **GPL-2.0-only**,
which satisfies GPL-2.0 whether FujiMod's GPL-2.0 is "only" or "or later". `verify.py` is our own code, under
GPL-2.0-or-later. The full text is in `../LICENSE`.

*Emulator by Jake Teton-Landis (FujiMod). Unicorn by the Unicorn Engine authors. Patches, correction and diagnosis by
Bryce Joles.*
