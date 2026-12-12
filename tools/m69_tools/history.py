# SPDX-License-Identifier: GPL-2.0-or-later
"""M69 Track A: historical seal integrity (X100T_M69_HISTORICAL_INTEGRITY.md). Read only; writes only OUT_DIR.

    python reports/m69_tools/history.py OUT_DIR

1. records/: what each seal directory contains (manifests or archived content), file kinds, link counts, symlinks.
2. The record files themselves against the M68 final freeze (reports/m68-prov/final/freeze-after.json), which hashed
   every file under records/ that existed then: proves whether any sealed manifest changed after M68's regression.
3. Each seal's sources.sha256 resolved from the development root (the root its own verify.log used) against the live
   tree: entries OK, changed, missing. A changed live file is drift of the mutable workspace, not of the seal.
4. For records/m67-end's changed entries: expected and live hashes, link counts, and every candidate original found
   (pre-change copies, reconstructions of append-only edits, regeneration from sealed inputs), each with its hash and
   whether it equals the manifest's. Reconstructions are written to OUT_DIR/reconstructed/ and never over live files."""
import hashlib
import json
import os
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RECORDS = DEV / 'records'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def manifest(p):
    out = {}
    for line in p.read_bytes().decode('utf-8').splitlines():
        line = line.rstrip('\r')
        if not line.strip():
            continue
        digest, path = line.split(' ', 1)
        out[path.lstrip('*').removeprefix('./')] = digest
    return out


def records_inventory():
    seals = {}
    for d in sorted(RECORDS.iterdir()):
        if not d.is_dir():
            continue
        files = sorted(p for p in d.rglob('*') if p.is_file())
        seals[d.name] = dict(files=[p.name for p in files], bytes=sum(p.stat().st_size for p in files),
                             links=max((os.stat(p).st_nlink for p in files), default=0),
                             symlinks=[p.name for p in d.rglob('*') if p.is_symlink()],
                             archived_content=any(p.name not in ('sources.sha256', 'firmware.sha256', 'emulator.sha256',
                                                                 'experimental.sha256', 'state.txt', 'status.txt',
                                                                 'submodules.txt', 'tools.txt', 'verify.log', 'README.md',
                                                                 'source-changes.txt') for p in files))
    return seals


def records_against_freeze():
    freeze = json.loads((DEV / 'reports/m68-prov/final/freeze-after.json').read_text())
    sealed = {k: v for k, v in freeze.items() if k.startswith('records/')}
    changed, missing = [], []
    for k, v in sealed.items():
        p = DEV / k
        if not p.exists():
            missing.append(k)
        elif sha(p) != v:
            changed.append(k)
    added = sorted(p.relative_to(DEV).as_posix() for p in RECORDS.rglob('*')
                   if p.is_file() and p.relative_to(DEV).as_posix() not in sealed)
    return dict(sealed=len(sealed), changed=changed, missing=missing, added=added)


def live(seal):
    m = manifest(RECORDS / seal / 'sources.sha256')
    ok, changed, missing = 0, [], []
    for path, digest in m.items():
        p = DEV / path
        if not p.exists():
            missing.append(path)
        elif sha(p) == digest:
            ok += 1
        else:
            changed.append(path)
    return dict(entries=len(m), ok=ok, changed=changed, missing=missing)


def cut_at(data, marker):
    i = data.find(marker)
    return None if i < 0 else data[:i]


def candidates(path, out):
    """Candidate originals for one M67 path, as (provenance, bytes)."""
    p = DEV / path
    data = p.read_bytes()
    found = []
    pre = DEV / 'reports/m68-prov/pre-change' / Path(path).name
    if pre.exists():
        found.append(('reports/m68-prov/pre-change copy (M68, before its edits)', pre.read_bytes()))
    markers = {'TEST_RESULTS.md': b'## Milestone 68 (2026-12-07)', 'X100T_PROGRESS.md': b'## Milestone 68 (2026-12-07)',
               'CLAUDE_HANDOFF.md': b'## Update 2026-12-07, milestone 68', 'X100T_ADAPTATION_LEDGER.md': b'| M68: '}
    if path in markers:
        head = cut_at(data, markers[path])
        if head is not None:
            base = head.rstrip(b'\r\n')
            for tail, label in ((b'', 'no final newline'), (b'\r\n', 'CRLF'), (b'\n', 'LF')):
                found.append((f'live file with the M68 append removed ({label})', base + tail))
                if b'\r\n' in base:
                    lf = base.replace(b'\r\n', b'\n') + tail.replace(b'\r\n', b'\n')
                    found.append((f'live file with the M68 append removed, LF line endings ({label})', lf))
    if path == 'X100T_NEXT_MILESTONE.md':
        a = data.find(b'**Next milestone (69)')
        b = data.find(b'Superseded note (68): ranked from M67 evidence (see `X100T_M67_HANDOFF.md`):')
        if a >= 0 and b > a:
            body = data[:a] + b'**Next milestone (68), ranked from M67 evidence (see `X100T_M67_HANDOFF.md`):**' + \
                data[b + len(b'Superseded note (68): ranked from M67 evidence (see `X100T_M67_HANDOFF.md`):'):]
            found.append(('live file with the M68 insertion removed (CRLF)', body))
            found.append(('live file with the M68 insertion removed (LF)', body.replace(b'\r\n', b'\n')))
    if path == 'X100T_UPSTREAM_INTEGRATION_LEDGER.md':
        sys.path.insert(0, str(DEV / 'reports'))
        from m64_tools import integration_ledger as m64
        rows = json.loads((DEV / 'reports/m67-prov/integration_ledger.json').read_text(encoding='utf-8'))['records']
        text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M67)')
        text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m67_tools/integration_ledger.py`')
        text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m67-prov/integration_ledger.json`')
        b = text.encode('utf-8')
        found.append(('regenerated by the M67 tool code from the sealed M67 ledger JSON (LF)', b))
        found.append(('regenerated by the M67 tool code from the sealed M67 ledger JSON (CRLF)', b.replace(b'\n', b'\r\n')))
    return found


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    result = dict(records=records_inventory(), records_against_m68_freeze=records_against_freeze(), live={})
    for seal in sorted(result['records']):
        if (RECORDS / seal / 'sources.sha256').exists():
            result['live'][seal] = live(seal)
    m67 = manifest(RECORDS / 'm67-end/sources.sha256')
    m68 = manifest(RECORDS / 'm68-end/sources.sha256')
    detail = []
    for path in result['live']['m67-end']['changed']:
        p = DEV / path
        st = os.stat(p)
        entry = dict(path=path, expected=m67[path], observed=sha(p), m68_sealed=m68.get(path), storage=str(p.resolve()),
                     links=st.st_nlink, symlink=p.is_symlink(), candidates=[])
        for label, data in candidates(path, out):
            digest = sha_bytes(data)
            match = digest == m67[path]
            entry['candidates'].append(dict(provenance=label, sha256=digest, bytes=len(data), matches_m67=match))
            if match:
                target = out / 'reconstructed' / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        entry['recovered'] = any(c['matches_m67'] for c in entry['candidates'])
        detail.append(entry)
    result['m67_changed'] = detail
    (out / 'history.json').write_text(json.dumps(result, indent=1))
    for seal, v in result['live'].items():
        print(seal, v['entries'], 'ok', v['ok'], 'changed', len(v['changed']), 'missing', len(v['missing']))
    print('records vs M68 freeze', {k: (v if isinstance(v, int) else len(v)) for k, v in result['records_against_m68_freeze'].items()})
    print('archived content in any seal:', [k for k, v in result['records'].items() if v['archived_content']])
    for e in detail:
        print(e['path'], 'links', e['links'], 'recovered', e['recovered'], [c['provenance'] for c in e['candidates'] if c['matches_m67']])



def prefix_recover(path, expected):
    """For an append-only file: the line-boundary prefix of the live file (raw, LF- or CRLF-normalized) whose SHA-256 is
    the sealed one, or None. Returns (variant, bytes)."""
    data = (DEV / path).read_bytes()
    variants = [('raw', data), ('LF', data.replace(b'\r\n', b'\n'))]
    variants.append(('CRLF', variants[1][1].replace(b'\n', b'\r\n')))
    for name, body in variants:
        h = hashlib.sha256()
        if h.hexdigest() == expected:
            return name, b''
        start = 0
        while start < len(body):
            end = body.find(b'\n', start)
            end = len(body) if end < 0 else end + 1
            h.update(body[start:end])
            if h.hexdigest() == expected:
                return name, body[:end]
            nl = b'\r\n' if body[start:end].endswith(b'\r\n') else b'\n'
            if body[start:end].endswith(nl):
                g = h.copy()
                # the sealed copy may have ended without the final newline
                g2 = hashlib.sha256(body[:end - len(nl)])
                if g2.hexdigest() == expected:
                    return name + ' without final newline', body[:end - len(nl)]
            start = end
    return None


def sweep(out):
    """Every drifted entry of every seal: recovered by prefix, or not."""
    out = Path(out)
    hist = json.loads((out / 'history.json').read_text())
    res = {}
    for seal, v in hist['live'].items():
        m = manifest(RECORDS / seal / 'sources.sha256')
        rows = []
        for path in v['changed']:
            r = prefix_recover(path, m[path])
            rows.append(dict(path=path, expected=m[path], recovered=r[0] if r else None))
        res[seal] = rows
    (out / 'prefix-sweep.json').write_text(json.dumps(res, indent=1))
    total = sum(len(r) for r in res.values())
    rec = sum(1 for r in res.values() for x in r if x['recovered'])
    print('drifted entries', total, 'recovered by prefix', rec)
    import collections
    print(collections.Counter(x['path'] for r in res.values() for x in r if not x['recovered']).most_common(40))


if __name__ == '__main__':
    sweep(sys.argv[2]) if sys.argv[1] == 'sweep' else main()
