# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 6: separate the recount's UNKNOWN -> NO_OVERLAP upgrades into encoding-exact and analyzer-derived sets.

Gate 6 forbids UNKNOWN -> NO_OVERLAP without a formal proof.
  * PC-based block transfers (v2 form *_pcbase): the base is the instruction address + 8, a constant fixed by the
    encoding, and the footprint follows from the register list. These are exact and stay NO_OVERLAP.
  * Every other upgrade comes from transfer_v2 / CFG v2: a proof only if that analyzer is sound and the stated AAPCS
    assumption holds. They are held as PENDING_WITNESS and counted as UNKNOWN in the safety ledger until an
    independent witness check (M27).
Cross-checks its split against reports/m26-prov/recount_attribution.json (read only) and refuses on any mismatch.
Writes reports/m26-prov/unk_to_no_pending_witness.json (refuses to overwrite unless --force). Offline. No camera."""
import argparse
import json
from pathlib import Path

PROV = Path('reports/m26-prov')
OUT = PROV / 'unk_to_no_pending_witness.json'


def split(pop):
    exact, pending = [], []
    for line in open(PROV / ('recount_%s_changes.jsonl' % pop)):
        r = json.loads(line)
        if r['v1'] == 'UNKNOWN' and r['v2'] == 'NO_OVERLAP':
            (exact if r['v2_form'].endswith('_pcbase') else pending).append(r['addr'])
    return sorted(exact, key=lambda a: int(a, 16)), sorted(pending, key=lambda a: int(a, 16))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    if OUT.exists() and not args.force:
        raise SystemExit('refusing to overwrite %s (use --force)' % OUT)
    attribution = json.loads((PROV / 'recount_attribution.json').read_text())
    out = dict(schema='m26-unknown-to-no-pending-witness-1', rule=__doc__.split('\n\n')[0].strip(), populations={})
    for pop in ('main', 'boot_overlays'):
        exact, pending = split(pop)
        recorded = attribution[pop]['transition_causes']['UNKNOWN->NO_OVERLAP']
        if (len(exact), len(pending)) != (recorded['oracle_v2_pc_block_exact'], recorded['transfer_v2_or_cfg_v2']):
            raise SystemExit('split disagrees with recount_attribution.json for %s' % pop)
        out['populations'][pop] = dict(pc_block_exact_kept=len(exact), pending_witness=len(pending), pending_addrs=pending)
        print(pop, 'exact kept', len(exact), 'pending witness', len(pending))
    OUT.write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
