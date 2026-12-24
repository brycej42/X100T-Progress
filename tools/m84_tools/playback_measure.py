# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 section 3 (X100T_M84_PLAYBACK_DEFAULT.md): measure the m84-pb-crop-* jobs (reports/m84_tools/playback_jobs.py).

For each job: the run's error; the CROP screen and zoom (screens at the route's landmarks differ from their
predecessors); H/V movement (each of the first four moves changes the screen); the bounds (the last presses toward each
edge leave the screen unchanged); the output (frame, aspect, whole decode, Exif pixel size and model, the IFD1
thumbnail); where the output lies in the source (a search of source windows of the output's aspect, at 1/8 scale);
source preservation (DSCF0001's SHA-256 equals the card file's); the card's DCIM listing after the crop, after the
cold boot and at the end; and the cold-boot playback screens (the newest frame first, then the source).

The crop2 jobs (the wide L sources, whose side bounds the crop route's 10 right and 16 left presses did not reach) take
30 right and 48 left presses; their bounds are read over those runs. The stock controls (plans A and C, playback hooks
off) are measured the same way: they are expected to open no CROP screen and write nothing.

The mixed cards (m84-pb-mixed{4,5}-{B,D,A}): every SAVE's screen per plan, the PLAYBACK MENU rows' states (M83's
menu_rows, copied), whether B, D and A show identical screens, the card's files at every SAVE and the cold-boot frames.

    python reports/m84_tools/playback_measure.py      # -> reports/m84-prov/playback/crop.json and mixed.json"""
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)

Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
RUNS = DEV / 'reports/custom-run'
ROUTE = json.loads((PROV / 'playback' / 'crop-route.json').read_text())
LM = ROUTE['landmarks']           # frame, CROP screen, zoom, first move and first bound press: the same in crop2
PRESSES = dict(crop=(10, 10, 16, 16), crop2=(30, 10, 48, 16))   # right, down, left, up (playback_jobs.py)
MENU_ROWS = {'RAW CONVERSION': 97, 'ERASE': 145, 'CROP': 192, 'RESIZE': 240, 'PROTECT': 289, 'IMAGE ROTATE': 336,
             'RED EYE REMOVAL': 384}                       # text centers on the first PLAYBACK MENU page (720x480 screen)
ROW_STATE = {255: 'selected', 148: 'available', 90: 'unavailable'}   # the brightest text pixel of each stock row style


def sha(data):
    return hashlib.sha256(data).hexdigest()


def screen(job, n):
    p = job / f's{n:02d}.png'
    return np.asarray(Image.open(p).convert('RGB'), np.int16) if p.exists() else None


def changed(a, b):
    return None if a is None or b is None else int(np.abs(a - b).max())


def ifd1_thumbnail(data):
    """The IFD1 JPEG thumbnail (tags 0x0201 offset, 0x0202 length), by walking the APP1 TIFF's IFD0 to IFD1."""
    tiff = data.index(b'Exif\0\0') + 6
    order = '<' if data[tiff:tiff + 2] == b'II' else '>'
    u16 = lambda at: int.from_bytes(data[tiff + at:tiff + at + 2], 'little' if order == '<' else 'big')
    u32 = lambda at: int.from_bytes(data[tiff + at:tiff + at + 4], 'little' if order == '<' else 'big')
    ifd0 = u32(4)
    ifd1 = u32(ifd0 + 2 + 12 * u16(ifd0))
    if not ifd1:
        return None
    tags = {u16(ifd1 + 2 + 12 * i): u32(ifd1 + 2 + 12 * i + 8) for i in range(u16(ifd1))}
    offset, length = tags.get(0x0201), tags.get(0x0202)
    return data[tiff + offset:tiff + offset + length] if offset and length else None


def jpeg(data):
    out = dict(bytes=len(data))
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            out['frame'] = list(im.size)
            exif = im.getexif()
            sub = exif.get_ifd(0x8769)
            out['exif_size'] = [sub.get(0xa002), sub.get(0xa003)]
            out['model'] = exif.get(0x0110)
            out['thumbnail'] = None
            blob = ifd1_thumbnail(data)
            if blob:
                with Image.open(io.BytesIO(blob)) as t:
                    t.load()
                    out['thumbnail'] = dict(frame=list(t.size), bytes=len(blob))
    except Exception as e:  # noqa: BLE001  (recorded, not raised)
        out['error'] = f'{type(e).__name__}: {e}'
    return out


def locate(source_data, output_data):
    """The output's window in the source. The route ends at the top-left bound, so source windows of the output's aspect
    are searched with their corner within 64 px of the source's top-left corner (8 px steps) and every width (16 px
    steps), compared at 1/8 scale by mean absolute luma difference; the centered window of the best width is scored
    for comparison."""
    src = Image.open(io.BytesIO(source_data)).convert('L')
    out = Image.open(io.BytesIO(output_data)).convert('L')
    sw, sh = src.size
    ow, oh = out.size
    s = np.asarray(src.resize((sw // 8, sh // 8), Image.BOX), np.float32)
    best = None
    for w8 in range(8, sw // 8 + 1, 2):
        h8 = round(w8 * oh / ow)
        if h8 > s.shape[0] or h8 < 4:
            continue
        target = np.asarray(out.resize((w8, h8), Image.BOX), np.float32)
        for y in range(0, min(9, s.shape[0] - h8 + 1)):
            for x in range(0, min(9, s.shape[1] - w8 + 1)):
                d = float(np.abs(s[y:y + h8, x:x + w8] - target).mean())
                if best is None or d < best[0]:
                    best = (d, x * 8, y * 8, w8 * 8, h8 * 8, target)
    if best is None:
        return None
    d, x, y, w, h, target = best
    cx, cy = (s.shape[1] - w // 8) // 2, (s.shape[0] - h // 8) // 2
    centered = float(np.abs(s[cy:cy + h // 8, cx:cx + w // 8] - target).mean())
    return dict(mean_abs=round(d, 2), x=x, y=y, width=w, height=h, source=[sw, sh], centered_mean_abs=round(centered, 2))


def dcim(save):
    return sorted(f['path'] for f in save['files'] if f['path'].upper().startswith('/DCIM'))


def measure(name):
    job = Q / name
    row = dict(job=name)
    if not (job / 'report.json').exists():
        row['missing'] = True
        return row
    report = json.loads((job / 'report.json').read_text())
    row['error'] = report.get('error')
    args = (Q / f'{name}-args.txt').read_text().split()
    source_path = Path(args[args.index('--card-file') + 1].split('=', 1)[1])
    source = source_path.read_bytes()
    row['source'] = dict(path=str(source_path), sha256=sha(source), jpeg=jpeg(source))
    steps_file = (Q / f'{name}-steps.txt').read_text().split()
    screens = {n: screen(job, n) for n in range(len(steps_file))}
    nr, nd, nl, nu = PRESSES['crop2' if '-crop2-' in name else 'crop']
    far, near = LM['far_start'], LM['far_start'] + nr + nd
    run = lambda start, n: [changed(screens[start + i], screens[start + i - 1]) for i in range(1, n)]
    row['presses'] = dict(right=nr, down=nd, left=nl, up=nu)
    row['screens'] = dict(
        crop_vs_frame=changed(screens[LM['crop_screen']], screens[LM['frame']]),
        zoom=[changed(screens[z], screens[z - 2]) for z in LM['zoom']],
        moves=[changed(screens[LM['move_start'] + i], screens[LM['move_start'] + i - 1]) for i in range(4)],
        far_right_last=run(far, nr), far_down_last=run(far + nr, nd),
        near_left_last=run(near, nl), near_up_last=run(near + nl, nu))
    saves = report.get('saves', [])
    row['saves'] = [dict(step=s['step'], dcim=dcim(s), card_sha=s['card_sha']) for s in saves]
    if saves:
        files = {Path(f['path']).name: f for f in saves[0]['files']}
        first = files.get('DSCF0001.JPG')
        row['source_preserved'] = bool(first and first['sha256'] == sha(source))
        out_path = job / 'save0' / 'DSCF0002.JPG'
        if out_path.exists():
            data = out_path.read_bytes()
            row['output'] = jpeg(data)
            row['output']['sha256'] = sha(data)
            w, h = row['output'].get('frame', [0, 0])
            row['output']['aspect'] = round(w / h, 4) if h else None
            row['output']['window'] = locate(source, data)
        later = [s for s in saves[1:]]
        row['card_unchanged_after_cold_boot'] = all(
            {Path(f['path']).name: f['sha256'] for f in s['files'] if f['path'].upper().startswith('/DCIM')} ==
            {Path(f['path']).name: f['sha256'] for f in saves[0]['files'] if f['path'].upper().startswith('/DCIM')}
            for s in later) if later else None
    steps = report.get('steps', [])
    po = [i for i, s in enumerate(steps) if s.get('step') == 'PO']
    if po:
        after = [i for i, s in enumerate(steps) if i > po[0] and s.get('step') == 'SAVE']
        row['cold_boot_screens'] = [steps[i].get('png') for i in after]
        if len(after) >= 2:
            a, b = screen(job, after[0]), screen(job, after[1])
            row['cold_boot_newest_vs_source_screen'] = changed(a, b)
    return row


def menu_rows(png):
    """M83's menu_rows (reports/m83_tools/playback_gaps.py), copied: each first-page PLAYBACK MENU row's state."""
    im = Image.open(png).convert('L')
    out = {}
    for row, y in MENU_ROWS.items():
        top = max(im.getpixel((x, yy)) for x in range(165, 500) for yy in range(y - 14, y + 14))
        out[row] = ROW_STATE.get(top, f'other {top}')
    return out


def mixed(key, labels):
    reports = {p: json.loads((Q / f'm84-pb-{key}-{p}' / 'report.json').read_text()) for p in 'BDA'
               if (Q / f'm84-pb-{key}-{p}' / 'report.json').exists()}
    saves = {p: [s for s in r['steps'] if s['step'] == 'SAVE'] for p, r in reports.items()}
    rows = []
    for i, label in enumerate(labels['saves']):
        row = dict(label)
        for p in reports:
            s_ = saves[p][i] if i < len(saves[p]) else {}
            row['screen_' + p], row['sha_' + p] = s_.get('png'), s_.get('png_sha')
            if label.get('view') == 'menu' and s_.get('png'):
                row['menu_' + p] = menu_rows(Q / f'm84-pb-{key}-{p}' / s_['png'])
        row['B_eq_D'] = row.get('sha_B') is not None and row.get('sha_B') == row.get('sha_D')
        row['B_eq_A'] = row.get('sha_B') is not None and row.get('sha_B') == row.get('sha_A')
        rows.append(row)
    before = {(r['frame'], p): r.get('sha_' + p) for r in rows if r['phase'] == 'before' and r['view'] == 'frame'
              for p in reports}
    for r in rows:
        if r['phase'] == 'after':
            for p in reports:
                r['same_as_before_' + p] = r.get('sha_' + p) == before.get((r['frame'], p))
    cards = {p: [dict(step=c['step'], card_sha=c['card_sha'], files=[(f['path'], f['sha256']) for f in c['files']])
                 for c in r.get('saves', [])] for p, r in reports.items()}
    return dict(card=labels['frames'], errors={p: r.get('error') for p, r in reports.items()},
                steps={p: len(r['steps']) for p, r in reports.items()},
                failures={p: [s['failure'] for s in r['steps'] if s.get('failure')] for p, r in reports.items()},
                files_constant={p: all(c['files'] == cs[0]['files'] for c in cs) for p, cs in cards.items()},
                medium_changes={p: [c['step'] for a, c in zip(cs, cs[1:]) if c['card_sha'] != a['card_sha']]
                                for p, cs in cards.items()},
                plan_blob={p: r.get('plan_blob') for p, r in reports.items()}, saves=rows)


def main():
    names = [n for f in ('m84-pb-crop.txt', 'm84-pb-crop2.txt') for n in (Q / f).read_text().split()
             if (Q / n / 'report.json').exists()]
    rows = [measure(n) for n in names]
    out = PROV / 'playback' / 'crop.json'
    out.write_bytes(json.dumps(rows, indent=1, default=str).encode() + b'\n')
    labels = json.loads((PROV / 'playback' / 'mixed-labels.json').read_text())
    record = {key: mixed(key, labels[key]) for key in labels if (Q / f'm84-pb-{key}-B' / 'report.json').exists()}
    (PROV / 'playback' / 'mixed.json').write_bytes(json.dumps(record, indent=1, default=str).encode() + b'\n')
    for key, m in record.items():
        print(key, m['errors'], m['steps'], m['failures'], m['files_constant'], m['medium_changes'],
              sum(r['B_eq_D'] for r in m['saves']), 'B=D of', len(m['saves']),
              sum(r['B_eq_A'] for r in m['saves']), 'B=A')
    for r in rows:
        o = r.get('output') or {}
        win = o.get('window') or {}
        sc = r.get('screens', {})
        print(r['job'], r.get('error'), o.get('frame'), o.get('exif_size'), (o.get('thumbnail') or {}).get('frame'),
              'src-ok' if r.get('source_preserved') else 'SRC?', 'card-ok' if r.get('card_unchanged_after_cold_boot') else 'CARD?',
              'win', (win.get('x'), win.get('y'), win.get('width'), win.get('height'), win.get('mean_abs')),
              'zoom', sc.get('zoom'), 'moves', sc.get('moves'),
              'clampR', sc.get('far_right_last', [])[-3:], 'clampD', sc.get('far_down_last', [])[-3:],
              'clampL', sc.get('near_left_last', [])[-3:], 'clampU', sc.get('near_up_last', [])[-3:])


if __name__ == '__main__':
    main()
