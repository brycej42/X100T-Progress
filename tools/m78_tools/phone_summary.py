# SPDX-License-Identifier: GPL-2.0-or-later
"""M78: the MT5931 phone, hosted networks and command history from a run's DEV:exr2-sdio fingerprints.

    python reports/m78_tools/phone_summary.py RUN_DIR [RUN_DIR ...]"""
import json
import sys
from pathlib import Path


def endpoints(states):
    found = []

    def walk(o):
        if isinstance(o, dict):
            if 'endpoint' in o and isinstance(o['endpoint'], dict) and 'history' in o['endpoint']:
                found.append(o['endpoint'])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(states)
    return found


def summary(run):
    r = json.loads((Path(run) / 'report.json').read_text())
    out = dict(run=Path(run).name, build=r.get('build'), error=r.get('error'), samples=[])
    for d in r.get('devices', []):
        for e in endpoints(d['states']):
            hosted = [dict(index=i, active=n['active'], op_mode=n['op_mode'], ssid=bytes(n['ssid']).decode('latin1'),
                           bssid=n['bssid'], beacon=n['beacon'] is not None) for i, n in enumerate(e.get('networks', []))
                      if n['active'] or n['bssid']]
            phone = e.get('phone')
            tcp = phone.get('tcp') if phone else None
            out['samples'].append(dict(step=d['step'], commands=len(e['history']),
                                       last=[(h['cid'], h['set'], h['power_off']) for h in e['history'][-4:]],
                                       hosted=hosted, phone_phase=phone and phone['phase'], dhcp=phone and phone['dhcp'],
                                       dhcp_attempts=phone and phone['dhcp_attempts'],
                                       tcp=[{k: (v if k not in ('received', 'first') else None) for k, v in t.items()} if isinstance(t, dict) else t
                                            for t in tcp] if isinstance(tcp, list) else tcp,
                                       wlan_ready=e.get('wlan_ready')))
    return out


if __name__ == '__main__':
    for run in sys.argv[1:]:
        print(json.dumps(summary(run), indent=1)[:6000])
