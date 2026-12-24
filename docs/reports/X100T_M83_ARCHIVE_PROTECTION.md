# X100T M83 — Archive protection

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17/18. Classification: **VERIFIED** (host and emulator tooling, this workspace).

## 1. The M81 incident stays visible

M82 imported M81's `pipeline_runs.peek()`, which rewrote `reports/m81-prov/pipeline/peek.json`. The bytes stayed the
same; the modification time changed to 2026-12-16 19:38:30. M83 leaves that file as it is: its time was not reset, and
`m81-end` still verifies (its manifest covers content, not times). The function is not called in M83.

## 2. Write boundary (`src/x100t_dev/write_guard.py`)

Evidence that belongs to a sealed milestone is a read-only input to every M83 tool. Protected, for every milestone
below 83:

- `records/**`, except `records/m83-end*`;
- `reports/mN-prov/**`, `reports/mN_tools/**` and older `reports/mN-*` directories;
- `X100T_MN_*.md`;
- `reports/custom-run/mN-*` (run directories, logs and exit files);
- `m59-experimental/mN/**`, except components that name an M83 output (`m83-*`, `qual83*`), which is how the shared
  runners in `m59-experimental/m60` place new runs.

Paths are resolved first, so `..`, symbolic links and junctions into these places are refused too.

**Enforcement.** `install(83)` adds a process-wide audit hook, which cannot be removed. It refuses the following with
PermissionError:

- writing opens;
- renames and replaces (either side);
- removals, and directory creation and removal;
- `utime`, `chmod`, `truncate`;
- links whose new name is protected;
- `shutil.rmtree`;
- child processes whose `--output`, `--media-out` or `--save` argument is protected.

Importing `reports/m83_tools` installs it. A child started with `X100T_WRITE_GUARD=83` installs it through
`shims/sitecustomize.py`, which loads the module by path (not the package, whose `__init__` loads the emulator). The
final regression and the Thumb suite ran under it.

**Tests** (`tests/test_m83_write_guard.py`):

- the policy for every protected class, and for the current milestone's exceptions;
- every write path refused through the hook;
- junctions and symbolic links resolved;
- a reused historical helper cannot write its old destination;
- `output_dir` containment;
- content and metadata changes told apart;
- the shim installs the guard in a child.

## 3. Snapshots (`reports/m83_tools/baseline.py`)

`snapshot` records size and modification time for every protected file. It also records SHA-256 for every file outside
the historical run directories (metadata only there) and outside `records/*/objects`, which seal verification
covers.

**Before.** `snapshot before` (2026-12-16 21:38, the start of M83): 71,895 protected files, 63,252 of them hashed
(`reports/m83-prov/archive/before.json`).

**After the final regression** (2026-12-18):

- `snapshot after`: the same 71,895 files, 63,252 hashed, in 482.3 s (`archive/after.json`).
- `compare before after` (`archive/compare-before-after.txt`): **0 content changes, 0 metadata changes, 0 added, 0
  missing.** From the start of M83 to its end, no protected file changed, not even in its modification time.
- **Seals:** m69–m82 verify with `seal_snapshot.verify`, every entry (0 bad, 0 missing). Their entry counts and
  manifest hashes are the same as at the start of M83 (`archive/seals-after.json`). An inline call wrote that file,
  because `baseline.py seals` would overwrite the start-of-work record `baseline/seals.json`.
- **The M81 file:** `reports/m81-prov/pipeline/peek.json` still reads 2026-12-16 19:38:30. It has 69 bytes, with the
  SHA-256 sealed in `m81-end` (efa973a2…).

## 4. Preserved attempts

Unsuccessful and superseded M83 attempts are kept, each with a README, in `m59-experimental/m83/attempts/`:

| Directory | What it holds |
|---|---|
| `b26-intermediate-320636` | B-26 runs on an intermediate image |
| `final-killed-1` | first final regression, ended with its shell about 5% into pytest |
| `final-stopped-2` | second final regression, stopped during its first freeze so standing records could be corrected |
| `final-stopped-3` | third final regression, stopped during its first freeze so missing Track B evidence could be produced |
| `killed-launch` | portrait launches ended with their shell |
| `mixed3-card-bounds` | the first twelve-frame mixed card, refused before boot: its files exceeded the 64 MiB card merge |
| `pair-card-budget` | the first two-frame PROTECT run, refused at its second RAW write by the default card budget |
| `pbjobs-fork-env` | qual80 jobs refused under the fork's PYTHONPATH |
| `pt-order-1` | portrait drive with the film row out of reach |
| `rs-fine-host` | first RESIZE batch, not RESIZE evidence |
| `stk-row42` | stack probe with the wrong CREATIVE row |
| `stk-wide-window` | stack probe window too wide |
| `thumbexec-drive-watch` | first Thumb-execution pair: a drive watch, started after boot, recorded no access |
| `tq83-pre-freeze` | first Thumb pairs, before the source freeze (console log `tq83-pre-freeze.out` beside it) |

`matrix-pre-b26.json` is the build matrix before B-26. Mislabeled RESIZE run names are explained in
X100T_M83_NATIVE_PLAYBACK.md, not renamed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
