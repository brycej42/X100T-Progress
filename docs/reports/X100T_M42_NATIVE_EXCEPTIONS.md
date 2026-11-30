# X100T M42: native access violations and the shutdown crash (2026-11-28)

**Result:**
- **The recurring access violations:** explained and intentionally handled; a diagnostic artifact in the logs.
- **The M38–M40 shutdown crash:** the same mechanism at the end of the buffer. It is a host defect in the vendored Unicorn, not in the firmware, the mod or the emulated hardware.
- **Fixed locally,** without touching any protected tree. All runs on the approved fork, `_native.pyd` SHA-256 `bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8`.

## 1. History (`reports/m42_tools/av_history.py` → `reports/m42-prov/av_history.json`)

| | Finding |
|---|---|
| Earliest saved log | `reports/m32-prov/baseline/pytest.log` (M32; older milestones kept no pytest log) |
| Count per full regression | 78 or 79 in all 22 saved full regressions (M32–M42 baseline) |
| Python sites (innermost frame) | `tools/emulator/prepare/exr2.py:779` (native `Board(...)` construction) 20, `exr2.py:853` (`run_window`) 40–41, `harness_board.py:108` (`Board(...)`) 18. The 78/79 difference is one `run_window` report |
| Tests | 10 tests, all of which build a board in process: `test_capture`, `test_clang_abi_harness`, `test_card_and_sweep`, `test_real_rec`, `test_leads_and_emulator`. Stock and harness boards; no mod is needed |
| Process outcome | the process continues; pytest has no retry or rerun plugin (`pytest.ini`, installed packages) |

## 2. Mechanism (`reports/m42_tools/av_probe.py`, fresh process, `-X faulthandler`)

An observe-only vectored handler, first in line, recorded each fault and queried the memory region at fault time.

| Stage | Faults (one board) |
|---|---|
| import, native load | 0 |
| board construction | 2, one per emulated core |
| 2 M instructions | 0; at 60 M: 2 more |
| teardown, second construction | the same pattern again |

Every fault (8 of 8; `reports/m42-prov/av/probe-long.json`) was:
- a **write**, by code in `_native.pyd` (offsets `0x2f70c62`, `0x2f78f55`, `0x2f5672d`);
- into **reserved, uncommitted, private memory with allocation protection `PAGE_EXECUTE_READWRITE`** (`0x40`).

The first fault per allocation is at its base: `mov byte ptr [rax], 0x55`, the `push rbp` that opens TCG's prologue. After the handler ran, 4 MiB from the fault was committed. The next faults came exactly 4 MiB later.

This matches the vendored Unicorn exactly (`fork/fujimod/crates/emulator-cpu-unicorn/vendor/unicorn/qemu/accel/tcg/translate-all.c`, read only):
- `alloc_code_gen_buffer` reserves the translation cache and registers `code_gen_buffer_handler` with `AddVectoredExceptionHandler`;
- the handler commits `COMMIT_COUNT` (1024) pages per fault and returns `EXCEPTION_CONTINUE_EXECUTION`;
- the cache is 128 MiB per core (`TRANSLATION_CACHE_BYTES`, `crates/emulator/src/board/factory.rs`).

Python's faulthandler registers its own vectored handler and prints for every access violation before Unicorn handles it. Pytest enables faulthandler, so every commit is printed.

**Classification:** explained and intentionally handled, and a diagnostic artifact in the logs. The faulting writes are resumed after their page is committed, so they complete. Native C stacks are not available on this system (faulthandler says so), and no native debugger is installed. The register context and stack return candidates are recorded instead.

## 3. The shutdown crash (`reports/m42_tools/av_wrap.py`, `crash_av_run.py`)

**Method:** the M40 reproducer, M38 drive `full` (unchanged), run under a recording handler that writes every commit fault (offset in its allocation, the allocation's size) and every other fault to a file at fault time.

| Run | Commits | Highest commit offset | Request past the 128 MiB end | Other faults | Exit |
|---|---|---|---|---|---|
| `m42-crash-av2-full` | 36 | `0x7c07000` | **the last one** | 0 | `0xC0000005` |
| `m42-crash-av2-no-recall` (control) | 34 | `0x7404000` | none | 0 | 0, power-off completes |

The fatal fault is a code-buffer commit at offset `0x7c07000` of core 0's `0x8000000`-byte cache. Unicorn's handler intends to "commit all instead" near the end, but computes `size = base_end - base`, which is still 4 MiB. The request therefore runs past the reservation, `VirtualAlloc` fails, the handler returns `EXCEPTION_CONTINUE_SEARCH`, and nothing else handles the fault.

**Why the condition set mattered:**
- The saved change, recall and shot add enough newly translated guest code for core 0's cache to reach its last 4 MiB during power-off. Removing any one of them keeps it below.
- M38–M40's crash location (`mov r5, r0` at `0x92f980`) was where the guest was when the host needed more cache, not a guest defect.
- M40's finding that the mod state has no corruption is consistent with this.

**The same as the recurring violations?** Yes, by evidence:
- the same module and allocation kind (reserved RWX code buffer);
- the same handler;
- the same exception type (write).

Only the position differs: the last 4 MiB.

**First attempt:** in `reports/m42-prov/av/first-attempt/`, the `full` run crashed with no non-commit fault. Its `no-recall` was void because I moved its output while it ran.

## 4. The fix (`src/x100t_dev/code_buffer_commit.py`)

**What it does:**
- A vectored handler, installed first in line by `import x100t_dev` after the emulator identity check.
- It acts only on an access-violation write:
  - from code in the approved native module,
  - into a reserved, private, `PAGE_EXECUTE_READWRITE` allocation,
  - where Unicorn's 4 MiB request would end past the allocation.
- It commits from the faulting page to the allocation end (the range Unicorn meant) and resumes.
- Every other exception goes on unchanged, and it prints one line per action.

**Not modified:** the fork, the FujiMod trees and the emulator source.

**Verification:**
- **The reproducer completes:** `m42-crash-fixed-full` exit 0; supply off at second 106 with the power hold `FFF88084` released, the same ending as the controls. The fix acted once (offset `0x7c07000`, `0x3f9000` bytes), and no other fault occurred.
- **The decision rule:** 11 parametrized cases in `tests/test_m42_native_and_film.py`.

**Remaining:**
- The other crashing variant (`visible`) was not rerun.
- The defect remains in the vendored Unicorn for anyone not importing `x100t_dev`.
- The handler is Python (ctypes). It would have to wait for the GIL if a native thread without it faulted. All observed faults were on the Python thread.

The regression still prints the 78–79 handled commits; they are reported separately in `TEST_RESULTS.md`.
