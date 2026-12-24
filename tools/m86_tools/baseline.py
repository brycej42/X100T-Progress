# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 baseline (X100T_M86_BASELINE.md), copied from M85's baseline.py and run under the M86 write guard:

  seals      m69-end … m85-end verified (seal_snapshot.verify), each manifest's SHA-256; m85 live drift
  identity   firmware, approved emulator, experimental builds 4-11 against their loader registrations
  snapshot   every protected file (write_guard.protected_files(86)): size and modification time; SHA-256 for everything
             outside the run directories (reports/custom-run/mN-*: metadata only)
  since85    compares an M85 snapshot with M85's end-of-work snapshot (reports/m85-prov/archive/after.json): files
             protected in M85 must be unchanged in content and modification time; every other file must be M85's own
             evidence, which became protected when M86 began

    python reports/m86_tools/baseline.py seals [NAME]|identity   (seals NAME writes baseline/seals-NAME.json)
    python reports/m86_tools/baseline.py snapshot NAME          (writes reports/m86-prov/archive/NAME.json)
    python reports/m86_tools/baseline.py compare BEFORE AFTER   (prints)
    python reports/m86_tools/baseline.py since85 NAME           (writes reports/m86-prov/archive/since85-NAME.json)"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, MILESTONE, PROV, write_guard  # noqa: E402  (installs the guard)

PREVIOUS = MILESTONE - 1


def seals(name=None):
    from x100t_dev import seal_snapshot
    out = {}
    for n in range(69, MILESTONE):
        s = DEV / f'records/m{n}-end'
        r = seal_snapshot.verify(s)
        out[f'm{n}-end'] = dict(entries=r['entries'], ok=r['ok'], bad=len(r['bad']), missing=len(r['missing']),
                                manifest=hashlib.sha256((s / 'sources.sha256').read_bytes()).hexdigest())
        print(f'm{n}-end', out[f'm{n}-end'], flush=True)
    drift = dict(changed=[], missing=[])
    for line in (DEV / f'records/m{PREVIOUS}-end/sources.sha256').read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        p = DEV / path.lstrip('*').lstrip('./')
        if not p.exists():
            drift['missing'].append(path)
        elif write_guard.sha256(p) != digest:
            drift['changed'].append(path)
    out[f'm{PREVIOUS}_live_drift'] = dict(changed=len(drift['changed']), missing=len(drift['missing']),
                                          changed_paths=drift['changed'][:200], missing_paths=drift['missing'][:200])
    print(f'm{PREVIOUS} drift', len(drift['changed']), 'changed', len(drift['missing']), 'missing', flush=True)
    # the start-of-M86 record stays as written; the end-of-M86 pass names its own file
    write(PROV / ('baseline/seals.json' if name is None else f'baseline/seals-{name}.json'), out)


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


def since85(name):
    """M85's after.json lists what M85 protected at its end; this M86 snapshot must hold every one of those files with
    the same content and modification time. Files only in this snapshot must be M85's own evidence."""
    old = json.loads((DEV / f'reports/m{PREVIOUS}-prov/archive/after.json').read_text())['entries']
    new = json.loads((PROV / f'archive/{name}.json').read_text())['entries']
    common = {k: new[k] for k in old if k in new}
    r = write_guard.compare(old, common)
    added = sorted(set(new) - set(old))
    own = [k for k in added if write_guard.protected_reason(DEV / k if not Path(k).is_absolute() else k, PREVIOUS) is None]
    out = dict(m85_protected=len(old), present_now=len(common), content=len(r['content']), metadata=len(r['metadata']),
               missing=len(r['missing']), first_differences=dict(content=r['content'][:20], metadata=r['metadata'][:20],
                                                                missing=r['missing'][:20]),
               newly_protected=len(added), newly_protected_not_m85_evidence=[k for k in added if k not in own][:50])
    write(PROV / f'archive/since85-{name}.json', out)
    print(json.dumps(out, indent=1))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, indent=1) + '\n').encode())


if __name__ == '__main__':
    stage = sys.argv[1]
    if stage == 'seals':
        seals(*sys.argv[2:3])
    elif stage == 'identity':
        identity()
    if stage == 'snapshot':
        snapshot(sys.argv[2])
    elif stage == 'compare':
        compare(sys.argv[2], sys.argv[3])
    elif stage == 'since85':
        since85(sys.argv[2])
