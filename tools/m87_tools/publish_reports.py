# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 (copied from M85's publish_reports.py): writes the drafted reports (m59-experimental/m87/draft/X100T_M87_<NAME>.md, LF) into the workspace as X100T_M87_<NAME>.md
with CRLF endings, after checking each carries the credit line under its title, ends with the NO-GO line and passes the
evidence-classification check (classifications.py); nothing is written when any draft fails.
    python reports/m87_tools/publish_reports.py [NAME ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import m87_tools  # noqa: E402,F401  (installs the write guard)
from m87_tools import classifications  # noqa: E402
DEV = Path(__file__).resolve().parents[2]
DRAFT = DEV.parents[2] / 'm59-experimental/m87/draft'
CREDIT = ('*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), '
          'Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*')
NOGO = 'NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.'


def main():
    names = sys.argv[1:] or sorted(p.stem.removeprefix('X100T_M87_') for p in DRAFT.glob('X100T_M87_*.md'))
    problems = classifications.check_files([DRAFT / f'X100T_M87_{n}.md' for n in names])
    if problems:
        raise SystemExit('refused, classification problems:\n' + '\n'.join(problems))
    for name in names:
        text = (DRAFT / f'X100T_M87_{name}.md').read_text(encoding='utf-8').replace('\r\n', '\n').rstrip('\n') + '\n'
        lines = text.split('\n')
        assert lines[0].startswith('# X100T M87'), name
        assert lines[2] == CREDIT, name
        assert lines[-2] == NOGO, name
        (DEV / f'X100T_M87_{name}.md').write_bytes(text.replace('\n', '\r\n').encode('utf-8'))
        print('wrote', f'X100T_M87_{name}.md', len(text))


if __name__ == '__main__':
    main()
