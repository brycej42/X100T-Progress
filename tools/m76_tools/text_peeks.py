# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: decode x100t_fx_text peeks (mod/x100t_text_entry.h) of a run's report.json, one line per peek."""
import json
import struct
import sys
from pathlib import Path

# plan-text and plan-text-value: state words 8-17 (mod/x100t_text_entry.h as built for them); later builds: 9-21
OLD = ['length', 'done_length', 'last_key', 'inside', 'entries', 'inserts', 'deletes', 'commits', 'refused', 'published']
NEW = OLD + ['position', 'status', 'renames']


def decode(data, old=False):
    w = struct.unpack('<64I', data[:256])
    text = lambda at: bytes(data[at * 4:at * 4 + 64]).split(b'\0')[0].decode('latin1')
    state = dict(zip(OLD, w[8:18])) if old else dict(zip(NEW, [*w[9:19], w[19], struct.unpack('<i', data[80:84])[0], w[21]]))
    return dict(state, edit=text(32), done=text(48))


def peeks(run):
    report = json.loads((Path(run) / 'report.json').read_text())
    old = Path(report['plan']).name in ('plan-text', 'plan-text-value')
    for peek in report['peeks']:
        if peek['address'] == '0x5f1a00':
            yield decode(bytes.fromhex(peek['bytes']), old)


if __name__ == '__main__':
    for run in sys.argv[1:]:
        print(Path(run).name)
        for d in peeks(run):
            print('  ', json.dumps(d))
