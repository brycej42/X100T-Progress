# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 B-29 (X100T_M87_WIRELESS_GEOMETRY.md): the reduced and original copies a phone receives, every IMAGE SIZE ratio at
L, M and S, before (M86's default plan) and after (X100T_PHONE_COPY). Experimental build 12, a virtual phone, loopback only.
The sources are camera files of earlier runs, read only. A received copy is judged against its own source scaled on the
host: the whole frame (what it should be) and the centered 4:3 part (what B-29 sent).

    python reports/m87_tools/phone_runs.py write [NAME ...]      jobs m87-ph-NAME -> m59-experimental/m87/ph.txt
    python reports/m87_tools/phone_runs.py summary               -> reports/m87-prov/phone/summary.json"""
import hashlib
import io
import json
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path.insert(0, str(DEV / 'experimental/m63_loader'))
import companion_phone  # noqa: E402

X = DEV.parents[2] / 'm59-experimental'
Q, SCENES, HERE, RUNS = X / 'm60/qual80', X / 'm87/scenes', PROV / 'phone', DEV / 'reports/custom-run'
PLANS = {'before': 'm87-prov/plan-m87-m86', 'after': 'm87-prov/plan-m87-phone', 'final': 'm87-prov/plan-m87-photo-oz'}
SIZES = {'l32': (4896, 3264), 'l169': (4896, 2760), 'l11': (3264, 3264), 'l6524': (4896, 1808), 'l43': (4352, 3264),
         'l54': (4080, 3264), 'l176': (4896, 1728), 'l235': (4896, 2080), 'l76': (3808, 3264),
         'm32': (3456, 2304), 'm169': (3456, 1944), 'm11': (2304, 2304), 'm6524': (3456, 1280), 'm43': (3072, 2304),
         'm54': (2880, 2304), 'm176': (3456, 1216), 'm235': (3456, 1472), 'm76': (2688, 2304),
         's32': (2496, 1664), 's169': (2496, 1408), 's11': (1664, 1664), 's6524': (2496, 920), 's43': (2224, 1664),
         's54': (2080, 1664), 's176': (2496, 880), 's235': (2496, 1064), 's76': (1936, 1664)}
EARLY = {'m32': 'm43-size-M-3x2', 'm169': 'm43-size-M-16x9', 'm11': 'm43-size-M-1x1', 's32': 'm43-size-S-3x2-rerun3',
         's169': 'm43-size-S-16x9', 's11': 'm43-size-S-1x1'}
ADDED = [k for k in SIZES if k[1:] not in ('32', '169', '11')]
DOWN, OK, BACK, PLAY, LEFT, RIGHT = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button', 'P:playback_button', 'P:selector.left::4', 'P:selector.right::4'
OPEN = ['R:100', PLAY, 'R:100', OK, 'R:60', *[DOWN, 'R:20'] * 12, OK, 'R:200']
RADIO = 'DEV:exr2-sdio'
# SET-UP 3 > WIRELESS SETTINGS > RESIZE IMAGE FOR SMARTPHONE OFF, past the mod's sixth SHOOTING page (M86's MOD_FULL)
FULL = ['R:100', OK, LEFT, *[DOWN] * 8, RIGHT, DOWN, OK, 'R:60', DOWN, 'R:20', OK, 'R:40', DOWN, 'R:20', OK, 'R:60', BACK, 'R:60', BACK, 'R:60']
JOIN = lambda options='': [RADIO, 'PH:join' + (':' + options if options else ''), 'PH:wait:connected:3000', 'R:10', 'R:10', OK, 'R:20']
SENT = lambda what='finished': [OK, 'R:10', f'PH:wait:{what}:6000', RADIO]
AFTER = ['PH:end', 'R:300', BACK, 'R:200', PLAY, 'R:100', 'SHOT', 'R:300', 'SAVE']
# back in playback after a transfer: the menu reopens on WIRELESS COMMUNICATION (M86's "again")
AGAIN = ['PH:end', 'R:300', BACK, 'R:200']


def source(key):
    if key[0] == 'l':
        return Q / f'm86-fm-b10-f-{key[1:]}/save0/DSCF0001.JPG'
    return RUNS / (EARLY.get(key) or f'm80-pb-info-{key}') / 'DSCF0001.JPG'


def jobs():
    one = lambda key, plan, full=False, steps=None: dict(photos=[source(key)], plan=PLANS[plan],
                                                         steps=steps or [*(FULL if full else []), *OPEN, *JOIN(), *SENT(), *AFTER])
    out = {f'after-{k}': one(k, 'after') for k in SIZES}
    out.update({f'before-{k}': one(k, 'before') for k in ADDED if k[0] == 'l'})
    out.update({f'full-{k}': one(k, 'after', full=True) for k in ('l235', 'l76', 'm6524', 's54')})
    first = lambda folder: next(iter(sorted(folder.glob('DSCF*.JPG'))))
    out['after-ultra'] = dict(one('l32', 'after'), photos=[first(RUNS / 'm85-stk-ultra')])
    out['cancel-6524'] = one('l6524', 'after', steps=[*OPEN, *JOIN('part=60000,hold_at=120000'), *SENT('holding'), BACK, 'PH:goon',
                                                      'PH:wait:finished:3000', *AFTER])
    # one connection, five pictures of five ratios, chosen with RIGHT on SEND INDIVIDUAL IMAGE
    mixed = [source(k) for k in ('l6524', 'l54', 'l32', 'm235', 's76')]
    session = [*OPEN, *JOIN(f'photos={len(mixed)}')]
    for n in range(1, len(mixed) + 1):
        session += [OK, 'R:10', f'PH:wait:got-{n}:6000', 'R:200', RIGHT, 'R:100']
    out['mixed'] = dict(photos=mixed, plan=PLANS['after'], steps=[*session, *AFTER])
    # stock ends SEND INDIVIDUAL IMAGE's connection after each picture (run m87-ph-mixed), so five pictures are five
    # connections in one power-on session: OPEN, then per picture the transfer, back to playback, RIGHT, WIRELESS again
    # (the playback menu reopens on that row). The third is cancelled during the transfer and sent again.
    def pictures(cancel):
        steps = [*OPEN, *JOIN('photos=1')]
        for n in range(len(mixed)):
            again = [OK, 'R:60', OK, 'R:200', *JOIN('photos=1')]
            if n:
                steps += [RIGHT, 'R:100', *again]
            if n == cancel:
                steps = steps[:-len(JOIN('photos=1'))] + JOIN('part=60000,hold_at=120000')
                steps += [*SENT('holding'), BACK, 'PH:goon', 'PH:wait:finished:3000', *AGAIN, *again]
            steps += [*SENT(), *AGAIN]
        return steps
    out['mixed2'] = dict(photos=mixed, plan=PLANS['after'], steps=[*pictures(None), 'P:playback_button', 'R:100', 'SHOT', 'R:300', 'SAVE'])
    out['mixed3'] = dict(photos=mixed, plan=PLANS['after'], steps=[*pictures(2), 'P:playback_button', 'R:100', 'SHOT', 'R:300', 'SAVE'])
    # controls for the fourth connection, which both sessions above lose: five stock sizes, without the mod (stage A) and with it
    mixed = [source(k) for k in ('l32', 'l169', 'l11', 'm32', 's169')]
    for label, stage in (('five-stock', 'A'), ('five-mod', 'G')):
        out[label] = dict(photos=mixed, plan=PLANS['after'], stage=stage, steps=[*pictures(None), 'P:playback_button', 'R:100', 'SHOT', 'R:300', 'SAVE'])
    # three connections, the number stock itself serves in one power-on: the first is cancelled and sent again
    mixed = [source('l235'), source('l54')]
    out['resend'] = dict(photos=mixed, plan=PLANS['after'], steps=[*pictures(0), 'P:playback_button', 'R:100', 'SHOT', 'R:300', 'SAVE'])
    mixed = [source('l176'), source('l76'), source('l43')]
    out['three'] = dict(photos=mixed, plan=PLANS['after'], steps=[*pictures(None), 'P:playback_button', 'R:100', 'SHOT', 'R:300', 'SAVE'])
    # the proposed default image (-Oz builds this file differently), and a card with the RAF beside its JPEG
    out.update({f'final-{k}': one(k, 'final') for k in ('l6524', 'l235', 'm76', 'l32')})
    # with a RAF the menu's RAW CONVERSION row can be selected, so WIRELESS COMMUNICATION is one row further (run m87-ph-final-raw-pass1)
    past = [*OPEN[:5], *[DOWN, 'R:20'] * 13, *OPEN[-2:]]
    out['final-raw'] = dict(one('l43', 'final', steps=[*past, *JOIN(), *SENT(), *AFTER]), beside=[source('l43').with_suffix('.RAF')])
    return out


def write(names):
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / 'phone.json').write_text(json.dumps(companion_phone.JOINING, indent=1) + '\n')
    (HERE / 'access-point.json').write_text(json.dumps(companion_phone.NEIGHBOR, indent=1) + '\n')
    written = []
    for short, j in jobs().items():
        name = 'm87-ph-' + short
        if (names and short not in names) or (Q / name).exists():
            continue
        args = [f'--card-file DCIM/100_FUJI/{p.name if len(j["photos"]) == 1 else f"DSCF{n:04d}.JPG"}={p.as_posix()}' for n, p in enumerate(j['photos'], 1)]
        args += [f'--card-file DCIM/100_FUJI/{p.name}={p.as_posix()}' for p in j.get('beside', [])]
        args += [f'--phone {(HERE / "phone.json").as_posix()}', f'--access-point {(HERE / "access-point.json").as_posix()}']
        files = dict(stage=j.get('stage', 'G'), plan=j['plan'], apo='OFF', build='12', limit='3600 900', steps=' '.join(j['steps']), args=' '.join(args))
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(SCENES / 'framing-chart.bmp', SCENES / f'scene-{name}.bmp')
        written.append(name)
    (X / 'm87/ph.txt').write_bytes(('\n'.join(written) + '\n').encode())
    print(len(written), 'jobs')


def judge(got, sent):
    """The copy against its source: whole frame and centered 4:3 part, each scaled to the copy's size (PSNR, dB)."""
    import numpy as np
    from PIL import Image
    a, b = Image.open(io.BytesIO(got)), Image.open(io.BytesIO(sent))
    w, h = b.size
    boxes = {'whole': (0, 0, w, h)}
    if 3 * w > 4 * h:
        c = h * 4 / 3
        boxes['cut43'] = ((w - c) / 2, 0, (w + c) / 2, h)
    elif 3 * w < 4 * h:
        c = w * 3 / 4
        boxes['cut43'] = (0, (h - c) / 2, w, (h + c) / 2)
    small = (a.size[0] // 4, a.size[1] // 4)
    left = np.asarray(a.convert('L').resize(small, Image.BOX), float)
    psnr = {}
    for name, box in boxes.items():
        right = np.asarray(b.convert('L').resize(small, Image.BOX, box=box), float)
        psnr[name] = round(float(10 * np.log10(255 ** 2 / max(((left - right) ** 2).mean(), 1e-9))), 2)
    ex, src = a.getexif(), b.getexif()
    sub = ex.get_ifd(0x8769)
    out = dict(size=a.size, source=b.size, ratio=round(a.size[0] / a.size[1], 4), source_ratio=round(w / h, 4), psnr=psnr,
               exif=(sub.get(0xa002), sub.get(0xa003)), orientation=(ex.get(0x112), src.get(0x112)))
    out['error'] = round((a.size[0] / a.size[1]) / (w / h) - 1, 5)
    thumb = got.find(b'\xff\xd8', 2)
    if 0 < thumb < 65536:
        try:
            out['thumbnail'] = Image.open(io.BytesIO(got[thumb:])).size
        except OSError:
            out['thumbnail'] = None
    return out


def summary():
    out = {}
    sha = lambda b: hashlib.sha256(b).hexdigest()
    for report in sorted(Q.glob('m87-ph-*/report.json')):
        r, d = json.loads(report.read_text()), report.parent
        if 'seconds' not in r:
            continue
        short = d.name[len('m87-ph-'):]
        sent = {p.name if len(jobs().get(short, {'photos': []})['photos']) == 1 else f'DSCF{n:04d}.JPG': p for n, p in enumerate(jobs().get(short, {'photos': []})['photos'], 1)}
        got = {}
        for p in sorted(d.glob('phone-*.JPG')):
            data = p.read_bytes()
            row = dict(bytes=len(data), sha256=sha(data))
            key = next(iter(sent), None)
            if len(sent) > 1:                     # one session: the source whose ratio is nearest, then checked by content
                from PIL import Image
                shape = (lambda s: s[0] / s[1])(Image.open(p).size)
                key = min(sent, key=lambda k: abs((lambda s: s[0] / s[1])(Image.open(sent[k]).size) - shape))
                row['file'] = key
            if key:
                original = sent[key].read_bytes()
                row['identical'] = data == original
                try:
                    row.update(judge(data, original))
                except OSError as e:
                    row['unreadable'] = str(e)
            got[p.name] = row
        last = (r.get('phone_steps') or [{}])[-1]
        out[d.name] = dict(error=r.get('error'), plan=r['plan'], received=got, waits=[(s['what'], s.get('reached')) for s in r.get('phone_steps', []) if s['what'].startswith('wait')],
                           phone={k: last.get(k) for k in ('connected', 'state', 'offered', 'received', 'done', 'left', 'error')})
        for n, g in got.items():
            print(short, n, g.get('source'), '->', g.get('size'), g.get('error'), g.get('psnr'), 'exif', g.get('exif'), 'thumb', g.get('thumbnail'), 'same' if g.get('identical') else '')
        if not got:
            print(short, 'NOTHING', out[d.name])
    (HERE / 'summary.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    write(sys.argv[2:]) if sys.argv[1] == 'write' else summary()
