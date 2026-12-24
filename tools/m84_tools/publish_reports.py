# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (copied from M83's publish_reports.py): writes the drafted reports (m59-experimental/m84/draft/*.md, LF) into the workspace as X100T_M84_<NAME>.md
with CRLF endings, after checking each carries the credit line under its title and ends with the NO-GO line.
    python reports/m84_tools/publish_reports.py [NAME ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import m84_tools  # noqa: E402,F401  (installs the write guard)
DEV = Path(__file__).resolve().parents[2]
DRAFT = DEV.parents[2] / 'm59-experimental/m84/draft'
CREDIT = ('*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), '
          'Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*')
NOGO = 'NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.'


def main():
    names = sys.argv[1:] or sorted(p.stem for p in DRAFT.glob('*.md'))
    for name in names:
        text = (DRAFT / f'{name}.md').read_text(encoding='utf-8').replace('\r\n', '\n').rstrip('\n') + '\n'
        lines = text.split('\n')
        assert lines[0].startswith('# X100T M84'), name
        assert lines[2] == CREDIT, name
        assert lines[-2] == NOGO, name
        (DEV / f'X100T_M84_{name}.md').write_bytes(text.replace('\n', '\r\n').encode('utf-8'))
        print('wrote', f'X100T_M84_{name}.md', len(text))


if __name__ == '__main__':
    main()
