# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track B (X100T_M83_NATIVE_PLAYBACK.md, section 8): the playback evidence the M83 prompt asks for that the first
M83 pass left out. Hooks on (X100T_PLAYBACK=1, plan reports/m83-prov/plan-m83-pb); RAF geometry off; native keys only.

  rerun81   approved runner: the seven of M81's ten verified RESIZE combinations that M83 had not rerun on the proposed
            default configuration (m83-rs3-*: L -> M at 65:24, 2.35:1 and 7:6; 65:24 L -> S, L -> 640, M -> S, M -> 640),
            each at the list position stock opens on (playback_runs.POSITION)
  protect2  approved runner, one FINE+RAW frame each unless stated:
              m83-pb-protect-l32       a stock L 3:2 frame: PROTECT, then ERASE, which a protected frame refuses
              m83-pb-unprotect-l32     PROTECT, OK again on the same frame (protection removed), then ERASE
              m83-pb-unprotect-l6524   the same on an added L 65:24 frame
              m83-pb-pair2-l6524       two L 65:24 FINE+RAW frames (M60's --card-budget 327680): the newer protected,
                                       then ERASE on it, refused twice (pair_jobs)
              m83-pb-pair3-l6524       the same frames: the newer protected, the older erased, ERASE on the newer
                                       refused; the card then holds the newer pair
  pair3     that run alone
  write3    experimental-runner job files (m60/qual80, listed in m83-pb3.txt; run with m59-experimental/m83/run_q.sh;
            a job whose output directory exists is not written again) and
            the label of every SAVE step (reports/m83-prov/playback/labels3.json):
              m83-pb-mixed4-{G,A}      10 frames: stock L 3:2, M 16:9 and an S 1:1 FINE+RAW pair; added L 65:24, L 7:6
                                       and S 65:24; a RESIZE output; an M82 CROP output; an M58 ULTRAFINE capture; an M82
                                       capture with every effect
              m83-pb-mixed5-{G,A}      6 frames: stock L 16:9 and M 1:1; an added L 4:3 FINE+RAW pair; added M 65:24,
                                       L 17:6 and L 2.35:1
                                       On both cards each frame is shown and its PLAYBACK MENU opened (the native actions
                                       offered for it); then a stock power-off (the power switch, as M74's POWER_CYCLE),
                                       a cold boot (PO) and every frame again, starting from the frame last viewed. The first card, m83-pb-mixed3-{G,A}, held
                                       five RAFs and was refused before boot ("Merged card files exceed bounds": the
                                       emulator merges at most 64 MiB of host files into a card); it is kept in
                                       m59-experimental/m83/attempts/mixed3-card-bounds
              m83-pb-malformed2-{G,A}  an invalid image identity (SOI damaged; RAF bytes under a .JPG name; Exif model
                                       X100S) and a missing RAW pair (an added-ratio FINE+RAW JPEG without its RAF; that
                                       RAF without its JPEG); the PLAYBACK MENU on the frames that decode
  labels    labels3.json alone (the SAVE labels), without writing any job file
  record    reports/m83-prov/resize/m81-set.json, playback/protect2.json, playback/mixed4.json, playback/mixed5.json,
            playback/malformed2.json

    python reports/m83_tools/playback_gaps.py STAGE [--workers N]"""
import argparse
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m83_tools import playback_jobs as pj  # noqa: E402
from m83_tools import playback_runs as pr  # noqa: E402
from m83_tools.probe import launch  # noqa: E402

RUNS = DEV / 'reports/custom-run'
Q = pj.Q
REMAINING81 = sorted(pr.DONE_BY_M81 - pr.DONE_BY_RESIZE)
M81 = {('l', '6524', 'm'): 'm81-rsf-m-l6524', ('l', '235', 'm'): 'm81-rsf-m-l235', ('l', '76', 'm'): 'm81-rsf-m-l76',
       ('l', '6524', 's'): 'm81-rsf-0-l6524', ('l', '6524', '640'): 'm81-rsf-d-l6524',
       ('m', '6524', 's'): 'm81-rsm-0-m6524', ('m', '6524', '640'): 'm81-rsm-d-m6524'}

# The approved-runner PROTECT route of playback_runs (stage protect, FINE+RAW: the PLAYBACK MENU opens on RAW CONVERSION,
# PROTECT is four rows down; FRAME; OK toggles protection of the frame shown), split so OK can be pressed again.
PROTECT_ON = 'EXE_M WAIT1 DOWN DOWN DOWN DOWN SHOW EXE_M WAIT1 SHOW EXE_M WAIT2 SHOW EXE_M WAIT2 SHOW '
TOGGLE = 'EXE_M WAIT2 SHOW '
LEAVE = 'DISP_B WAIT1 DISP_B WAIT1 DISP_B WAIT1 SHOW '
ERASE = 'DELETE WAIT1 SHOW EXE_M WAIT1 SHOW EXE_M WAIT3 SHOW'

# Experimental runner (m63_loader/run.py steps). M74's POWER_CYCLE (reports/m74_tools/runs.py): the power switch off
# for 24 steps of 60 M instructions (stock's power-off sequence), then PO (cold boot from the saved state, the card kept).
POWER_CYCLE = ['S:power_switch:OFF'] * 24 + ['PO', 'R:300']
MENU = [pj.OK, 'R:80', 'SAVE', pj.BACK, 'R:60']
NEXT = [pj.R, 'R:80']
CROP = Q / 'm82-pb-crop-G-l43' / 'save0' / 'DSCF0002.JPG'
MIXED = {  # card: [(label, JPEG, RAF or None), in DSCF order]; each card's files stay under the 64 MiB merge bound
    'mixed4': [
        ('stock L 3:2, JPEG (M80)', RUNS / 'm80-pb-info-l32/DSCF0001.JPG', None),
        ('stock S 1:1, FINE+RAW', RUNS / 'm83-sr-s11/DSCF0001.JPG', RUNS / 'm83-sr-s11/DSCF0001.RAF'),
        ('stock M 16:9, JPEG (M82)', RUNS / 'm82-sr-m169/DSCF0001.JPG', None),
        ('RESIZE output, S 4:3 from L 4:3 (m83-rs2-l43-s)', RUNS / 'm83-rs2-l43-s/DSCF0002.JPG', None),
        ('CROP output, 2496x1664 from L 4:3 (M82 m82-pb-crop-G-l43)', CROP, None),
        ('ULTRAFINE L 3:2 (M58 m58-q-ultra-chart)', RUNS / 'm58-q-ultra-chart/DSCF0001.JPG', None),
        ('every effect, L 3:2 (M82 m82-st-every-l32)', RUNS / 'm82-st-every-l32/DSCF0001.JPG', None),
        ('added L 65:24, JPEG (M80)', RUNS / 'm80-pb-info-l6524/DSCF0001.JPG', None),
        ('added L 7:6, JPEG (M80)', RUNS / 'm80-pb-info-l76/DSCF0001.JPG', None),
        ('added S 65:24, JPEG (M80)', RUNS / 'm80-pb-info-s6524/DSCF0001.JPG', None)],
    'mixed5': [
        ('stock L 16:9, JPEG (M80)', RUNS / 'm80-pb-info-l169/DSCF0001.JPG', None),
        ('added L 4:3, FINE+RAW', RUNS / 'm83-rs2-l43-s/DSCF0001.JPG', RUNS / 'm83-rs2-l43-s/DSCF0001.RAF'),
        ('stock M 1:1, JPEG (M82)', RUNS / 'm82-sr-m11/DSCF0001.JPG', None),
        ('added M 65:24, JPEG (M80)', RUNS / 'm80-pb-info-m6524/DSCF0001.JPG', None),
        ('added L 17:6, JPEG (M80)', RUNS / 'm80-pb-info-l176/DSCF0001.JPG', None),
        ('added L 2.35:1, JPEG (M80)', RUNS / 'm80-pb-info-l235/DSCF0001.JPG', None)],
}
PAIR = RUNS / 'm83-rs2-l43-s'        # the added L 4:3 FINE+RAW pair the missing-pair files come from


def rerun81_jobs():
    return [pr.job(f'm83-rs3-{s}{r}-{t}', pr.ROWS[f'{s}{r}'], pr.resize_keys(pr.POSITION[s][t])) for s, r, t in REMAINING81]


def protect2_jobs():
    out = [pr.job('m83-pb-protect-l32', pr.ROWS['l32'], 'K_PLAY WAIT3 ' + PROTECT_ON + LEAVE + ERASE),
           pr.job('m83-pb-unprotect-l32', pr.ROWS['l32'], 'K_PLAY WAIT3 ' + PROTECT_ON + TOGGLE + LEAVE + ERASE),
           pr.job('m83-pb-unprotect-l6524', pr.ROWS['l6524'], 'K_PLAY WAIT3 ' + PROTECT_ON + TOGGLE + LEAVE + ERASE)]
    return out + pair_jobs()


def pair_jobs():
    """Two L 65:24 FINE+RAW shots; the keys run after the second (--between is split per shot at '|'). Playback opens
    on the newer frame, DSCF0002, and PROTECT is set on it. After OK, stock's PROTECT screen moves on to the other frame
    (DSCF0001), so the BACK presses leave playback on DSCF0001.
    pair2: LEFT returns to the protected DSCF0002 and both ERASE attempts are refused (four files remain).
    pair3: ERASE on DSCF0001 (unprotected), then ERASE on DSCF0002, which is refused (the DSCF0002 pair remains).
    Two RAW+JPEG shots need M60's card budget (one retains about 67,250 of the default 81,920 host sectors); the first
    attempt without it, m83-pb-pair-l6524, is kept in m59-experimental/m83/attempts/pair-card-budget."""
    keys = {'m83-pb-pair2-l6524': 'K_PLAY WAIT3 SHOW ' + PROTECT_ON + LEAVE + 'LEFT WAIT1 SHOW ' + ERASE + ' SHOW ' + ERASE,
            'm83-pb-pair3-l6524': 'K_PLAY WAIT3 SHOW ' + PROTECT_ON + LEAVE + ERASE + ' SHOW ' + ERASE}
    return [(name, (*pr.media(), '--native', '--chart', '--drive',
                    pr.text(pr.quality(pr.FINE_RAW) + pr.size(pr.ROWS['l6524'])),
                    '--card-budget', 327680, '--shots', 2, '--between', '|' + pair))
            for name, pair in keys.items()]


def run_approved(js, workers):
    with ThreadPoolExecutor(workers) as pool:
        for name, code in pool.map(lambda j: (j[0], launch(j[0], j[1], {'X100T_PLAYBACK': '1'})), js):
            print(name, code, flush=True)


def card(files):
    """--card-file arguments: (card name, local path) pairs."""
    return [a for name, path in files for a in ('--card-file', f'DCIM/100_FUJI/{name}={Path(path).as_posix()}')]


def malformed2_files():
    pj.FILES.mkdir(parents=True, exist_ok=True)
    good = (RUNS / 'm80-pb-info-l6524' / 'DSCF0001.JPG').read_bytes()
    bad_soi = b'\x00\x00' + good[2:]                                   # the JPEG start marker FFD8 replaced
    raf_head = (PAIR / 'DSCF0001.RAF').read_bytes()[:1 << 20]           # RAF bytes (its first MiB) under a .JPG name
    at = good.index(b'X100T\0')                                         # the Exif Model string (first occurrence)
    model = good[:at] + b'X100S\0' + good[at + 6:]
    made = {}
    for kind, data in (('bad-soi', bad_soi), ('raf-as-jpg', raf_head), ('model-x100s', model)):
        p = pj.FILES / f'{kind}.jpg'
        if not p.exists() or p.read_bytes() != data:
            p.write_bytes(data)
        made[kind] = p
    return [('DSCF0001.JPG', made['bad-soi'], 'invalid identity: SOI damaged'),
            ('DSCF0002.JPG', made['raf-as-jpg'], 'invalid identity: RAF bytes under a .JPG name'),
            ('DSCF0003.JPG', made['model-x100s'], 'invalid identity: Exif model X100S (L 65:24 JPEG)'),
            ('DSCF0004.JPG', PAIR / 'DSCF0001.JPG', 'missing RAW pair: FINE+RAW JPEG (L 4:3) without its RAF'),
            ('DSCF0005.RAF', PAIR / 'DSCF0001.RAF', 'missing RAW pair: the RAF (L 4:3) without its JPEG')]


def mixed_job(entries):
    """Card arguments, steps and SAVE labels for one mixed card: every frame shown with its PLAYBACK MENU, a stock
    power-off and cold boot, then every frame again."""
    files = []
    for i, (label, jpg, raf) in enumerate(entries, 1):
        files.append((f'DSCF{i:04d}.JPG', jpg))
        if raf:
            files.append((f'DSCF{i:04d}.RAF', raf))
    total = sum(Path(p).stat().st_size for _, p in files)
    if total > 64 * 1024 * 1024:
        raise SystemExit(f'card files {total} B exceed the 64 MiB merge bound')
    n = len(entries)
    order = [n] + list(range(1, n))                    # playback opens on the newest frame, then wraps to DSCF0001
    steps = pj.PLAY + ['SAVE'] + MENU
    lab = [('before', order[0], 'frame'), ('before', order[0], 'menu')]
    for f in order[1:]:
        steps += NEXT + ['SAVE'] + MENU
        lab += [('before', f, 'frame'), ('before', f, 'menu')]
    # After the cold boot playback reopens on the last frame viewed before the power-off (m83-pb-mixed4-G: the first
    # screen after PO is the frame shown last, DSCF0009 of 10), then wraps as before.
    after = [n - 1, n] + list(range(1, n - 1))
    steps += POWER_CYCLE + pj.PLAY + ['SAVE']
    lab.append(('after', after[0], 'frame'))
    for f in after[1:]:
        steps += NEXT + ['SAVE']
        lab.append(('after', f, 'frame'))
    labels = dict(bytes=total, frames={f'DSCF{i:04d}': dict(label=label, jpg=str(jpg), raf=str(raf) if raf else None)
                                       for i, (label, jpg, raf) in enumerate(entries, 1)},
                  saves=[dict(phase=p, frame=f'DSCF{f:04d}', view=v) for p, f, v in lab])
    return card(files), steps, labels


def write3(job_files=True):
    """The job files (skipping jobs already run) and labels3.json; with job_files False only labels3.json."""
    names, labels = [], {}
    jobs = []
    for key, entries in MIXED.items():
        args, steps, labels[key] = mixed_job(entries)
        jobs += [(f'm83-pb-{key}-{stage}', stage, args, steps) for stage in 'GA']
    bad = malformed2_files()
    # Newest first: DSCF0005 (the RAF alone), then 0001-0004. The PLAYBACK MENU only where the frame decodes (a BACK press
    # in plain playback changes the display mode and leaves no active scanout on this runner: m83-pb-mixed-{G,A}).
    msteps = pj.PLAY + ['SAVE'] + MENU + NEXT + ['SAVE'] + NEXT + ['SAVE'] + NEXT + ['SAVE'] + MENU + NEXT + ['SAVE'] + MENU
    mlab = [('5', 'frame'), ('5', 'menu'), ('1', 'frame'), ('2', 'frame'), ('3', 'frame'), ('3', 'menu'), ('4', 'frame'),
            ('4', 'menu')]
    labels['malformed2'] = dict(files={name: dict(local=str(path), what=what) for name, path, what in bad},
                                saves=[dict(frame=f'DSCF000{f}', view=v) for f, v in mlab])
    jobs += [(f'm83-pb-malformed2-{stage}', stage, card([(n_, p) for n_, p, _ in bad]), msteps) for stage in 'GA']
    for name, stage, args, steps in jobs if job_files else []:
        if (Q / name).exists():
            print('kept', name, '(already run)')
            continue
        pj.write(name, stage, args, steps, names)
    if job_files:
        (Q / 'm83-pb3.txt').write_text('\n'.join(names) + '\n')
    out = PROV / 'playback' / 'labels3.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(labels, indent=1) + '\n')
    print(len(names), 'jobs in', Q / 'm83-pb3.txt', {k: len(v['saves']) for k, v in labels.items()})


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def record_resize():
    sys.path.insert(0, str(DEV / 'reports'))
    from m81_tools import resize_measure
    m81 = {}
    for f in ('measure-all.json', 'measure-m-source.json'):
        for row in json.loads((DEV / 'reports/m81-prov/resize' / f).read_text()):
            m81[row['run']] = row
    rows = []
    for s, r, t in REMAINING81:
        row = resize_measure.measure(f'm83-rs3-{s}{r}-{t}')
        old = m81[M81[(s, r, t)]]
        row.update(source_class=s, ratio=r, target=t, m81_run=M81[(s, r, t)], m81_output=old['output'],
                   m81_psnr=old.get('psnr'), same_as_m81=list(row['output'] or []) == list(old['output'] or []))
        # Byte comparison with M81's output: differing offsets, and where the first Exif DateTime string lies
        new = (RUNS / row['run'] / 'DSCF0002.JPG').read_bytes()
        was = (RUNS / M81[(s, r, t)] / 'DSCF0002.JPG').read_bytes()
        at = new.find(b'2000:01:01 ')
        row.update(m81_bytes=len(was), diff_offsets=[i for i in range(min(len(new), len(was))) if new[i] != was[i]],
                   datetime_span=[at, at + 19])
        rows.append(row)
    p = PROV / 'resize' / 'm81-set.json'
    p.write_text(json.dumps(dict(runs=rows), indent=1, default=list) + '\n')
    for row in rows:
        print(row['run'], row['source'], row['output'], 'M81', row['m81_output'], row['same_as_m81'], row.get('psnr'),
              'differing bytes', row['diff_offsets'], 'DateTime', row['datetime_span'])


def card_files(tree, under='/DCIM/'):
    """Paths of the files under a directory in a run's final card tree (run.json card_tree)."""
    out = []
    for e in tree.get('entries', tree.get('children', [])):
        if e['kind'] == 'file' and e['path'].startswith(under):
            out.append(e['path'])
        out += card_files(e, under)
    return sorted(out)


def record_protect():
    rows = []
    for name in ('m83-pb-protect-l32', 'm83-pb-unprotect-l32', 'm83-pb-unprotect-l6524', 'm83-pb-pair2-l6524',
                 'm83-pb-pair3-l6524',
                 'm83-pb-protect-l6524', 'm83-pb-erase-l6524'):
        d = RUNS / name
        run = json.loads((d / 'run.json').read_text())
        rows.append(dict(run=name, failure=run.get('failure'), exit=(RUNS / f'{name}.exit').read_text().strip(),
                         photos=[p['path'] for p in run.get('photos', [])], rafs=[p['path'] for p in run.get('rafs', [])],
                         files=sorted(p.name for p in d.glob('DSCF*')),
                         shots=len(run.get('shots', [])), code_bytes=run.get('code_bytes'),
                         card_dcim=card_files(run['card_tree']) if run.get('card_tree') else None,
                         card_data_faults=(run.get('card_tree') or {}).get('data_faults'),
                         screens=sorted(p.name for p in d.glob('*-main.png'))))
    p = PROV / 'playback' / 'protect2.json'
    p.write_text(json.dumps(dict(runs=rows), indent=1) + '\n')
    for row in rows:
        print(row['run'], row['exit'], row['failure'], row['files'])


MENU_ROWS = {'RAW CONVERSION': 97, 'ERASE': 145, 'CROP': 192, 'RESIZE': 240, 'PROTECT': 289, 'IMAGE ROTATE': 336,
             'RED EYE REMOVAL': 384}                       # text centers on the first PLAYBACK MENU page (720x480 screen)
ROW_STATE = {255: 'selected', 148: 'available', 90: 'unavailable'}   # the brightest text pixel of each stock row style


def menu_rows(png):
    """State of each row on the first PLAYBACK MENU page, from the screenshot: the stock menu draws a selectable item's
    text at 148, an unavailable item's at 90 and the cursor row on white (255)."""
    from PIL import Image
    im = Image.open(png).convert('L')
    out = {}
    for row, y in MENU_ROWS.items():
        top = max(im.getpixel((x, yy)) for x in range(165, 500) for yy in range(y - 14, y + 14))
        out[row] = ROW_STATE.get(top, f'other {top}')
    return out


def job_record(name, saves_labels):
    reports = {st: json.loads((Q / f'{name}-{st}' / 'report.json').read_text()) for st in 'GA'}
    saves = {st: [s for s in r['steps'] if s['step'] == 'SAVE'] for st, r in reports.items()}
    rows = []
    for i, label in enumerate(saves_labels):
        g = saves['G'][i] if i < len(saves['G']) else {}
        a = saves['A'][i] if i < len(saves['A']) else {}
        row = dict(label, screen_G=g.get('png'), sha_G=g.get('png_sha'), screen_A=a.get('png'), sha_A=a.get('png_sha'),
                   identical=bool(g.get('png_sha')) and g.get('png_sha') == a.get('png_sha'),
                   errors=[s.get('screenshot_error') for s in (g, a) if s.get('screenshot_error')])
        if label.get('view') == 'menu':
            for st, s_ in (('G', g), ('A', a)):
                if s_.get('png'):
                    row['menu_' + st] = menu_rows(Q / f'{name}-{st}' / s_['png'])
        rows.append(row)
    # After the power cycle: the same frame's screen before it, per stage
    before = {(r['frame'], st): r['sha_' + st] for r in rows if r.get('phase') == 'before' and r.get('view') == 'frame'
              for st in 'GA'}
    for r in rows:
        if r.get('phase') == 'after':
            for st in 'GA':
                r['same_as_before_' + st] = r['sha_' + st] == before.get((r['frame'], st))
    cards = {st: [dict(step=c['step'], card_sha=c['card_sha'], files=[(f['path'], f['sha256']) for f in c['files']])
                  for c in r.get('saves', [])] for st, r in reports.items()}
    # The card's files (paths and SHA-256) at every SAVE, and the steps where the whole medium's hash changed
    files_constant = {st: all(c['files'] == cs[0]['files'] for c in cs) for st, cs in cards.items()}
    medium_changes = {st: [c['step'] for prev, c in zip(cs, cs[1:]) if c['card_sha'] != prev['card_sha']]
                      for st, cs in cards.items()}
    return dict(steps={st: len(r['steps']) for st, r in reports.items()},
                save_steps={st: len(s) for st, s in saves.items()},
                failures={st: [s['failure'] for s in r['steps'] if s.get('failure')] for st, r in reports.items()},
                errors={st: r.get('error') for st, r in reports.items()},
                power_offs={st: r.get('power_offs', []) for st, r in reports.items()},
                card_files={st: [(c['path'], c['sha256']) for c in r['card_files']] for st, r in reports.items()},
                card_saves=cards, files_constant=files_constant, medium_changes=medium_changes,
                code_sha256=reports['G'].get('code_sha256'), plan_blob=reports['G'].get('plan_blob'),
                seconds={st: r.get('seconds') for st, r in reports.items()}, saves=rows)


def record_jobs():
    labels = json.loads((PROV / 'playback' / 'labels3.json').read_text())
    for name, key in (('m83-pb-mixed4', 'mixed4'), ('m83-pb-mixed5', 'mixed5'), ('m83-pb-malformed2', 'malformed2')):
        out = job_record(name, labels[key]['saves'])
        out['card'] = labels[key].get('frames') or labels[key].get('files')
        (PROV / 'playback' / f'{key}.json').write_text(json.dumps(out, indent=1) + '\n')
        print(key, out['steps'], out['save_steps'], out['failures'], out['errors'],
              sum(r['identical'] for r in out['saves']), 'identical of', len(out['saves']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.stage == 'rerun81':
        return run_approved(rerun81_jobs(), args.workers)
    if args.stage == 'protect2':
        return run_approved(protect2_jobs(), args.workers)
    if args.stage == 'pair3':
        return run_approved(pair_jobs()[-1:], 1)
    if args.stage == 'write3':
        return write3()
    if args.stage == 'labels':
        return write3(job_files=False)
    if args.stage == 'record':
        record_resize()
        record_protect()
        return record_jobs()
    raise SystemExit('unknown stage ' + args.stage)


if __name__ == '__main__':
    main()
