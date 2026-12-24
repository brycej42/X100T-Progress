# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 7 (X100T_M86_SMARTPHONE.md, X100T_M86_WIRELESS_TRANSFER.md): WIRELESS COMMUNICATION from playback to a
virtual phone, on experimental build 12 (build 11 plus upstream a private upstream change and a private upstream change). Loopback only.

    python reports/m86_tools/phone_runs.py write [NAME ...]      jobs m86-ph-NAME for m86/queue.sh
    python reports/m86_tools/phone_runs.py summary               -> reports/m86-prov/phone/summary.json"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools.conv_runs import PICTURE, Q, SCENES, X  # noqa: E402

sys.path.insert(0, str(DEV / 'experimental/m63_loader'))
import companion_phone  # noqa: E402

HERE = PROV / 'phone'
RUNS = DEV / 'reports/custom-run'
DOWN, OK, BACK, PLAY = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button', 'P:playback_button'
PLAN = 'm84-prov/plan-m84-thumb-pb1'
# WIRELESS COMMUNICATION is the playback menu's 13th row (M78: m78-p8-init); its first screen searches for the phone.
OPEN = ['R:100', PLAY, 'R:100', OK, 'R:60', *[DOWN, 'R:20'] * 12, OK, 'R:200']
RADIO = 'DEV:exr2-sdio'


def fixtures():
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / 'phone.json').write_text(json.dumps(companion_phone.JOINING, indent=1) + '\n')
    (HERE / 'access-point.json').write_text(json.dumps(companion_phone.NEIGHBOR, indent=1) + '\n')
    for size in (12_287_000, 12_289_000):               # either side of stock's 0xbb8000, as upstream's guide
        path = HERE / f'size-{size}.JPG'
        if not path.exists():
            path.write_bytes(companion_phone.photo(size))


# SET-UP 3 > WIRELESS SETTINGS > RESIZE IMAGE FOR SMARTPHONE OFF (m69-w-settings' route): the phone gets the file itself.
FULL = ['R:100', OK, 'P:selector.left::4', *[DOWN] * 7, 'P:selector.right::4', DOWN, OK, 'R:60', DOWN, 'R:20', OK, 'R:40', DOWN,
        'R:20', OK, 'R:60', BACK, 'R:60', BACK, 'R:60']
# The mod's SHOOTING MENU has a sixth page, so SET-UP 2 is one tab further; mod-* used FULL and so kept RESIZE ON.
MOD_FULL = [*FULL[:3], *[DOWN] * 8, *FULL[10:]]
# The accept prompt leaves by itself after some 30 virtual seconds; R:200 of an idle camera is 50 (first m86-ph-fine).
JOIN = lambda options='': [RADIO, 'PH:join' + (':' + options if options else ''), 'PH:wait:connected:3000', 'R:10', 'R:10', OK, 'R:20']
SENT = lambda what: [OK, 'R:10', f'PH:wait:{what}:6000', RADIO]
AFTER = ['PH:end', 'R:300', BACK, 'R:200', PLAY, 'R:100', 'SHOT', 'R:300', 'SAVE']


def job(photos, *, phone=True, ap=True, build='12', plan=None, full=True, steps=None):
    return dict(photos=photos, phone=phone, ap=ap, build=build, plan=plan,
                steps=steps or [*(FULL if full else []), *OPEN, *JOIN(), *SENT('finished'), *AFTER])


def mod_photos(fine):
    first = lambda folder: next(iter(sorted(folder.glob('DSCF*.JPG'))))
    return {'fine': fine, 'ultra': first(RUNS / 'm85-stk-ultra'), '6524': first(Q / 'm86-fm-b10-f-6524/save0'),
            '176': first(Q / 'm86-fm-b10-f-176/save0'), 'stacked': first(RUNS / 'm85-stk-every'), 'recipe': first(RUNS / 'm86-rcp-fav2')}


def jobs():
    fine = Q / 'm86-cv-film-00/save0/DSCF0002.JPG'
    size = lambda n: HERE / f'size-{n}.JPG'
    nophone = [*OPEN, RADIO, 'R:600', RADIO, BACK, 'R:200', BACK, 'R:200', 'SAVE']
    fits = size(12_287_000)
    return {
        'nothing': job([fine], phone=False, ap=False, steps=nophone),
        'no-phone': job([fine], phone=False, steps=nophone),
        'no-ap': job([fine], ap=False, steps=nophone),
        'b7-ap': job([fine], phone=False, build='7', steps=nophone),     # the neighbor without the network name (11 takes none)
        'fine': job([fine], full=False),            # first attempt: the prompt timed out (kept as it ran)
        'resized': job([fine], full=False),
        'full': job([fine]),
        'fits': job([fits]),
        'larger': job([size(12_289_000)]),
        'cancel': job([fits], steps=[*FULL, *OPEN, *JOIN('part=1000000,hold_at=4000000'), *SENT('holding'), BACK, 'PH:goon',
                                     'PH:wait:finished:3000', *AFTER]),
        'leave': job([fits], steps=[*FULL, *OPEN, *JOIN('part=1000000,leave_after=4000000'), *SENT('finished'), *AFTER]),
        'again': job([fine], steps=[*FULL, *OPEN, *JOIN(), *SENT('finished'), 'PH:end', 'R:300', BACK, 'R:200',
                                    # the menu reopens on WIRELESS COMMUNICATION; the first run walked on from there
                                    OK, 'R:60', OK, 'R:200', *JOIN(), *SENT('finished'), *AFTER]),
        **{'mod-' + k: job([path], plan=PLAN) for k, path in mod_photos(fine).items()},
        **{'modf-' + k: job([path], plan=PLAN, steps=[*MOD_FULL, *OPEN, *JOIN(), *SENT('finished'), *AFTER])
           for k, path in mod_photos(fine).items()}}


def write(names):
    fixtures()
    written = []
    for short, j in jobs().items():
        name = 'm86-ph-' + short
        if (names and short not in names) or (Q / name).exists():
            continue
        args = [f'--card-file DCIM/100_FUJI/DSCF{n:04d}.JPG={Path(p).as_posix()}' for n, p in enumerate(j['photos'], 1)]
        args += [f'--phone {(HERE / "phone.json").as_posix()}'] * j['phone'] + [f'--access-point {(HERE / "access-point.json").as_posix()}'] * j['ap']
        files = dict(stage='G' if j['plan'] else 'A', apo='OFF', build=j['build'], limit='3600 900', steps=' '.join(j['steps']),
                     args=' '.join(args))
        if j['plan']:
            files['plan'] = j['plan']
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(PICTURE, SCENES / f'scene-{name}.bmp')
        written.append(name)
    (X / 'm86/ph.txt').write_bytes(('\n'.join(written) + '\n').encode())
    print(written)


def summary():
    out = {}
    sha = lambda b: hashlib.sha256(b).hexdigest()
    for report in sorted(Q.glob('m86-ph-*/report.json')):
        r, d = json.loads(report.read_text()), report.parent
        sent = {f['path']: f['sha256'] for f in r.get('card_files', [])}
        got = {p.name: dict(bytes=p.stat().st_size, sha256=sha(p.read_bytes())) for p in sorted(d.glob('phone-*.JPG'))}
        for g in got.values():
            g['equals'] = [path for path, s in sent.items() if s == g['sha256']]
        last = (r.get('phone_steps') or [{}])[-1]
        out[d.name] = dict(error=r.get('error'), build=r['build'], stage=r['stage'], received=got,
                           phone={k: last.get(k) for k in ('connected', 'state', 'offered', 'received', 'done', 'left', 'error')},
                           waits=[(s['what'], s.get('reached')) for s in r.get('phone_steps', []) if s['what'].startswith('wait')])
        print(d.name, json.dumps(out[d.name])[:700])
    (HERE / 'summary.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    write(sys.argv[2:]) if sys.argv[1] == 'write' else summary()
