# X100T milestone 40: emulator identity, enforced (Gate 1)

*X100T research and development by Bryce Joles. FujiMod's native emulators (Jake Teton-Landis, GPL-2.0) are protected and read only; both trees are unchanged.*

2026-11-28. **The project now fails closed unless the approved fork emulator is loaded, verified by its complete SHA-256 before it loads. A fresh shell needs no manual setup.**

## The two builds

| Build | Native extension | Complete SHA-256 | Status |
|---|---|---|---|
| **Approved fork** | `.tools/x100t-dev/fork/fujimod/bindings/python/python/fujimod/_native.pyd` (130,189,824 bytes) | `bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8` | required; models the bus1 USB charge controller at `0x0A` |
| Workspace build | `fujimod/bindings/python/python/fujimod/_native.pyd` | `e9d6c57f1e92b5eece7c1f5ae39ea0e2d89f0625ef73d4f97d6ebf7261d4b099` | refused by name and hash; refuses every X100T auto power-off |

Both hashes were recomputed from the files in M40 (`reports/m40-prov/baseline/records_check.json`). The fork's hash equals the one M39's bus1 probe recorded at run time.

## What "the emulator" is here

The emulator is not an executable. It is the Python extension `fujimod/_native.pyd`, loaded from whichever `fujimod` package comes first on `sys.path`.
- `env.sh` puts the workspace build first.
- `fork_env.sh` prepends the fork.
- Each Bash tool call is a new shell, so a `fork_env.sh` sourced earlier does nothing for a later call. That is how M38 went wrong.

The protection therefore sits inside every Python process, not in shell setup.

## The guard (`src/x100t_dev/emulator_identity.py`)

`select()` runs on `import x100t_dev`, which every user-owned emulator entry point does: tests, `still_effects`, the run helpers and every `reports/m*_tools` probe.

1. If `fujimod` is not yet imported, the fork's bindings directory is put first on `sys.path`, whatever `PYTHONPATH` says.
2. The extension the import would load is resolved to its canonical path. Its **complete SHA-256** is compared with `APPROVED_SHA256` **before it is loaded**. The process is refused for:
   - the workspace build (named);
   - a missing or invalid path;
   - any other bytes, including a same-named, same-sized file with one byte changed;
   - the approved bytes at any other path.
3. The extension is imported, and its `__file__` must be the verified file.
4. If `fujimod` was already imported from anywhere else, the process is refused.

**No other build is ever chosen instead.** Refusal raises `EmulatorIdentityError`.

**Direct imports** (`shims/sitecustomize.py`, on every process's path through `env.sh`): an import hook runs the same guard on the first `import fujimod`, even in a process that never imports `x100t_dev`. It is lazy, so processes that never import `fujimod` pay nothing.

**pytest** (`tests/conftest.py`):
- selects and verifies before any test module is imported, so a failure stops the session;
- prints the identity in the report header;
- checks at the end of the session that the loaded file is still the verified one.

## The launcher

- **`x100t-run.sh [--log DIR] -- <python arguments>`** works from any fresh shell. It:
  - `cd`s to the workspace and sources `env.sh` **and** `fork_env.sh` in the same shell;
  - `exec`s `python -m x100t_dev.launch`.
- **`python -m x100t_dev.launch`**:
  - verifies the emulator;
  - runs the target in a child whose `PYTHONPATH` starts with the fork (the child verifies again on import);
  - writes one launch record to `reports/launch-log/`: emulator path, size and hash, arguments, working directory, start and end, and exit status;
  - exits with **the child's exact status**. Windows statuses above `0x7FFFFFFF`, such as `0xC0000005`, are passed as their signed 32-bit value so they survive `sys.exit`. Git Bash itself reports statuses modulo 256, so the full status is the Python launcher's and the record's.
- **Integration:**
  - `custom_run.run`, `film_surfaces` and `nested_menu_run` now start `still_effects` through the launcher;
  - every `run.json` written by `still_effects` carries `emulator: {path, size, sha256}`;
  - the M40 crash runs go through the launcher.

  Earlier milestones' tools (`reports/m3*_tools`) are sealed and were not edited. They import `x100t_dev`, so they are guarded too.

## Tests (`tests/test_m40_emulator_identity.py`, 18)

| Case | How |
|---|---|
| Hashes complete, not prefixes | 64 hex digits, approved and rejected |
| This test process runs the fork | `fujimod._native.__file__` and hash |
| Workspace emulator refused | hashed, never loaded |
| Invalid path, missing file, `None` | refused |
| Unexpected hash | a temporary file |
| Valid-looking file, wrong bytes | a copy of the fork with one byte flipped, same name and size |
| Approved bytes at another path | test doubles with an approved stand-in |
| No `fork_env.sh` | a child with the workspace bindings and a fake `fujimod` first on `PYTHONPATH` gets the fork |
| Conflicting package earlier on the path | a fake `fujimod` is not chosen |
| Direct `import fujimod` (no `x100t_dev`) | the shim hook loads the verified fork |
| Another `fujimod` imported first (no shims) | refused; the fake's code never runs |
| Launcher records identity and exit status | status 7 kept; record checked |
| Launcher keeps a native-crash status | `0xC0000005` kept |
| Fresh shell | Git Bash with a stripped environment (no `PYTHONPATH`, nothing sourced) runs `x100t-run.sh`; the fork is verified |
| Harness guard | no user-owned command starts `x100t_dev.still_effects` around `x100t_dev.launch`; the guard is installed in the package and the shims, and `run.json` records the identity |

No negative test loads a wrong emulator. Doubles are temporary files and fake pure-Python packages, and the workspace build is only hashed.

## Positive runs (stripped environment, through `x100t-run.sh` only; `reports/m40_tools/identity_runs.sh`)

| Run | Route | Result | Identity in `run.json` |
|---|---|---|---|
| `m40-identity-stock-poweroff` | stock (`--control`), fresh state, no keys, no shot, auto power-off | **supply-off, second 117** | fork, `bd5b709e…ada8`, 130,189,824 bytes |
| `m40-identity-mod-poweroff` | mod, saved state, recall C1, one shot, auto power-off | **supply-off, second 106** | fork, `bd5b709e…ada8` |

**Limits:**
- The guard protects Python processes that import `x100t_dev` or start with the project's shims on their path.
- A process launched with neither, for example a bare Python with a hand-made `PYTHONPATH` that excludes the shims and imports `fujimod` directly, is outside the project's workflows and is not intercepted.
- The regression suite and every project tool are inside them.
