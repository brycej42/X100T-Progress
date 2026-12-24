# SPDX-License-Identifier: GPL-2.0-or-later
"""M83: copy each M83 run's own summary into M83's provenance so the seal holds it (X100T_M83_SEAL.md): run.json of
every reports/custom-run/m83-* run, and report.json of every m59-experimental/m60/qual80/m83-* run (stock RAW, playback).
Images and card/NAND files stay in the run directories, which are not sealed. Refuses to overwrite a summary with
different bytes.

    python reports/m83_tools/run_summaries.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV  # noqa: E402  (installs the write guard)

QUAL = DEV.parents[2] / 'm59-experimental/m60/qual80'
OUT = DEV / 'reports/m83-prov/runs'


def copy(src, dst):
    data = src.read_bytes()
    if dst.exists() and dst.read_bytes() != data:
        raise SystemExit('refusing to overwrite %s' % dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)


def main():
    n = 0
    for d in sorted((DEV / 'reports/custom-run').glob('m83-*')):
        if d.is_dir() and (d / 'run.json').exists():
            copy(d / 'run.json', OUT / 'custom' / (d.name + '.json'))
            n += 1
    m = 0
    for d in sorted(QUAL.glob('m83-*')):
        if d.is_dir() and (d / 'report.json').exists():
            copy(d / 'report.json', OUT / 'qual80' / (d.name + '.json'))
            m += 1
    print(n, 'custom-run summaries,', m, 'qual80 summaries')


if __name__ == '__main__':
    main()
