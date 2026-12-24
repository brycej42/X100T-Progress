# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 §6 (X100T_M86_DEVELOPMENT_IDENTITY.md): does the capture stage pointer name one photo from its development to its
MakerNote and its primary encode on the X100T, as upstream a private upstream change found on the X70? Passive runs of b27_runs'
workflows (approved runner, scan_run.py SEQ=1) with the stage points added, plus two film changes between presses.

    python reports/m86_tools/b27_stage.py run JOB [JOB ...] [--workers N]   (-> reports/custom-run/m86-stg-JOB)
    python reports/m86_tools/b27_stage.py summary                          (-> reports/m86-prov/b27/stage.json)"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools import b27_runs as B  # noqa: E402
from m86_tools.probe import launch  # noqa: E402

PUBLISH, IMPORT, MAKER = '116e848', '116df68', '11c4f90'
POINTS = [PUBLISH, IMPORT, MAKER, B.BEGIN, B.START]
NEXT_FILM = 'OPEN FILMROW EXE_M DOWN EXE_M EXIT WAIT1'
JOBS = dict(B.JOBS, filmchange=(B.drive_row(0), 3, 20, [NEXT_FILM]),
            rawchange=(f'{B.RAW} {B.drive_row(0)}', 3, 30, [NEXT_FILM]))
# M86 section 8: which stage fields hold the per-photo settings. One setting changes before each shot (SHOOTING MENU 2:
# COLOR, SHARPNESS, HIGHLIGHT in half steps, SHADOW, NOISE REDUCTION), and the ISO and WB brackets vary theirs themselves.
MENU2 = lambda row, moves: f'OPEN LEFT ROW1 RIGHT ROW{7 + row} EXE_M {moves} EXE_M EXIT WAIT1'
STEPS = [MENU2(1, 'UP UP'), MENU2(2, 'UP'), MENU2(3, 'UP UP UP UP'), MENU2(4, 'DOWN DOWN'), MENU2(5, 'DOWN')]


def dump_job(name):
    """dump-settings, dump-wb, dump-iso, dump-fsim: stage-N.bin per development (scan_run.py STAGE_DUMP)."""
    calls = 'CALLS:' + PUBLISH
    kind = name.removeprefix('dump-')
    if kind == 'settings':
        setup, shots, between = B.drive_row(0), len(STEPS) + 1, [f'CALLS_STOP {s} {calls}' for s in STEPS]
    else:
        setup, shots, between = B.JOBS[kind][0], 1, []
    flags = B.FLAGS + ['--shots', str(shots), '--after', '20', '--drive', f'WAIT1 {setup} {calls}', '--between', '|'.join(between + ['CALLS_STOP'])]
    env = dict(X100T_THUMB=B.FOUR, X100T_PLAYBACK='1', SCAN='1', SEQ='1', STAGE_DUMP='1')
    return name, launch('m86-stg-' + name, flags, env)


def job(name):
    if name.startswith('dump-'):
        return dump_job(name)
    setup, shots, after, extra = JOBS[name]
    calls = 'CALLS:' + ','.join(POINTS)
    steps = [f'CALLS_STOP WAIT1 {extra[0]} {calls}'] * (shots - 1) if extra else ['WAIT1'] * (shots - 1)
    flags = B.FLAGS + ['--shots', str(shots), '--after', str(after), '--drive', f'WAIT1 {B.log_first(setup, calls)}',
                       '--between', '|'.join(steps + ['CALLS_STOP'])]
    env = dict(X100T_THUMB=B.FOUR, X100T_PLAYBACK='1', SCAN='1', SEQ='1')
    return name, launch('m86-stg-' + name, flags, env)


def associate(seq):
    """The photos in order of their primary begin: the stage of the last MakerNote before it, and that stage's latest
    development before that MakerNote."""
    photos, developments, maker = [], [], None
    for row in seq:
        at, extra = row[0], row[8] if len(row) > 8 else {}
        if at == '0x' + PUBLISH:
            developments.append(dict(stage=row[2], tick=row[6], film=(extra.get('words') or [None])[0]))
        elif at == '0x' + MAKER:
            maker = dict(stage=row[2], tick=row[6], film=(extra.get('words') or [None])[0])
        elif at == '0x' + B.BEGIN and extra.get('kind') == 1 and extra.get('sync') == 1 and extra.get('out_w') != 1920:
            own = [i for i, d in enumerate(developments) if maker and d['stage'] == maker['stage']]
            photos.append(dict(maker=maker, tick=row[6], development=own[-1] if own else None,
                               film=developments[own[-1]]['film'] if own else None,
                               developed_ahead=len(developments) - 1 - own[-1] if own else None))
    return dict(developments=developments, photos=photos)


def summary():
    out = {}
    for name in JOBS:
        path = DEV / 'reports/custom-run' / f'm86-stg-{name}' / 'call-sequence.json'
        out[name] = associate(json.loads(path.read_text())) if path.exists() else dict(missing=True)
    (PROV / 'b27/stage.json').write_text(json.dumps(out, indent=1) + '\n')
    for name, r in out.items():
        if r.get('missing'):
            print(name, 'missing'); continue
        print(name, 'developments', [(d['stage'], d['film']) for d in r['developments']])
        for p in r['photos']:
            print('   photo maker', p['maker'] and p['maker']['stage'], 'development', p['development'], 'film', p['film'],
                  'later developments already begun', p['developed_ahead'])


def main():
    if sys.argv[1] == 'summary':
        return summary()
    names, workers = sys.argv[2:], 2
    if '--workers' in names:
        i = names.index('--workers'); workers = int(names[i + 1]); names = names[:i] + names[i + 2:]
    with ThreadPoolExecutor(workers) as pool:
        for name, code in pool.map(job, names):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
