# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 baseline (X100T_M83_BASELINE_VERIFICATION.md, X100T_M83_ARCHIVE_PROTECTION.md), under the write guard:

  seals      m69-end … m82-end verified (seal_snapshot.verify), each manifest's SHA-256; m82 live drift
  identity   firmware, approved emulator, experimental builds 4-10 against their loader registrations
  snapshot   every protected file: size and modification time; SHA-256 for everything outside the run directories
             (reports/custom-run/mN-*: metadata only) and outside records/*/objects (covered by seal verification)

    python reports/m83_tools/baseline.py seals|identity|snapshot NAME     (snapshot writes archive/NAME.json)
    python reports/m83_tools/baseline.py compare BEFORE AFTER"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, MILESTONE, PROV, write_guard  # noqa: E402  (installs the guard)


def seals():
    from x100t_dev import seal_snapshot
    out = {}
    for n in range(69, MILESTONE):
        s = DEV / f'records/m{n}-end'
        r = seal_snapshot.verify(s)
        out[f'm{n}-end'] = dict(entries=r['entries'], ok=r['ok'], bad=len(r['bad']), missing=len(r['missing']),
                                manifest=hashlib.sha256((s / 'sources.sha256').read_bytes()).hexdigest())
        print(f'm{n}-end', out[f'm{n}-end'], flush=True)
    drift = dict(changed=[], missing=[])
    for line in (DEV / 'records/m82-end/sources.sha256').read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        p = DEV / path.lstrip('*').lstrip('./')
        if not p.exists():
            drift['missing'].append(path)
        elif write_guard.sha256(p) != digest:
            drift['changed'].append(path)
    out['m82_live_drift'] = dict(changed=len(drift['changed']), missing=len(drift['missing']),
                                 changed_paths=drift['changed'][:200])
    print('m82 drift', len(drift['changed']), 'changed', len(drift['missing']), 'missing', flush=True)
    write(PROV / 'baseline/seals.json', out)


def identity():
    from x100t_dev import emulator_identity
    sys.path.insert(0, str(DEV / 'experimental/m63_loader'))
    import loader
    fw = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
    emu = emulator_identity.select()
    out = dict(firmware=dict(path=str(fw), bytes=fw.stat().st_size, sha256=write_guard.sha256(fw)),
               emulator=dict(path=str(emu['path']), bytes=emu['size'], sha256=emu['sha256']), builds={})
    for build, (rel, expected) in sorted(loader.BUILDS.items(), key=lambda kv: int(kv[0])):
        native = write_guard.EXPERIMENTAL / rel / 'fujimod/_native.pyd'
        if not native.exists():
            native = next((write_guard.EXPERIMENTAL / rel).rglob('_native.pyd'))
        digest = write_guard.sha256(native)
        out['builds'][build] = dict(package=rel, bytes=native.stat().st_size, sha256=digest, registered=expected,
                                    match=digest == expected)
    print(json.dumps(out, indent=1))
    write(PROV / 'baseline/identity.json', out)


def snapshot(name):
    t = time.time()
    files = write_guard.protected_files(MILESTONE)
    hashed = [f for f in files if not (f.relative_to(DEV).parts[:2] == ('reports', 'custom-run'))]
    meta = [f for f in files if f not in set(hashed)]
    snap = write_guard.snapshot(hashed)
    snap.update(write_guard.snapshot(meta, hashes=False))
    write(PROV / f'archive/{name}.json', dict(files=len(snap), hashed=len(hashed), seconds=round(time.time() - t, 1),
                                              entries=snap))
    print(name, len(snap), 'files', len(hashed), 'hashed', round(time.time() - t, 1), 's')


def compare(before, after):
    a = json.loads(Path(before).read_text())['entries']
    b = json.loads(Path(after).read_text())['entries']
    r = write_guard.compare(a, b)
    print(json.dumps({k: (len(v), v[:20]) for k, v in r.items()}, indent=1))
    return r


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + '\n')


if __name__ == '__main__':
    stage = sys.argv[1]
    {'seals': seals, 'identity': identity}.get(stage, lambda: None)()
    if stage == 'snapshot':
        snapshot(sys.argv[2])
    elif stage == 'compare':
        compare(sys.argv[2], sys.argv[3])
