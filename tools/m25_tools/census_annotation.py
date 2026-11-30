# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 4: annotate the M24 candidate-relevant census population (645,926 oracle sites) WITHOUT changing it.
Partitions it by (a) the upstream unit containing each site (and that unit's executable flag) and (b) the
architectural coprocessor field class (register-only / UNDEFINED encodings the production oracle over-counts).
Also checks the census conservation identity on record. Offline only. No camera."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'src'); sys.path.insert(0, 'reports')
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL
from m25_tools.coproc_fields import coproc_class
from x100t_dev import stock_image

units = json.loads(Path('reports/m25-prov/upstream/fujimod_HEAD_x100t_111_boot-patch.generated.json').read_text())['units']
def unit_of(a):
    for u in units:
        if u['address'] <= a < u['address'] + u['size']:
            return u['name'], u['executable']
    return 'none', None
img = stock_image.load('x100t-111')
by_unit, by_coproc = Counter(), Counter()
total = 0
for r in img.regions:
    if r.role not in ('resident', 'resident-module', 'kernel'):
        continue
    d = r.data
    for off in range(0, len(d) - 3, 4):
        w = int.from_bytes(d[off:off + 4], 'little'); a = r.address + off
        od = O.decode_a32(w, addr=a)
        if not (od.is_memory and od.effects):
            continue
        e = od.effects[0]
        if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
            continue
        total += 1
        n, x = unit_of(a)
        by_unit['%s(exec=%s)' % (n, x)] += 1
        if (w >> 25) & 7 == 0b110:
            c, mem = coproc_class(w)
            by_coproc['register_only' if c.startswith(('MCRR', 'MRRC', 'VMOV')) else ('undefined' if c == 'UNDEFINED' else 'memory')] += 1
s = json.loads(Path('reports/m23-prov/effect_records_summary.json').read_text())
c = s['effect_classification']
out = dict(schema='m25-census-annotation-1', population='M24 oracle candidate-relevant sites', total_sites=total,
           by_upstream_unit=dict(by_unit), in_upstream_data_units=sum(v for k, v in by_unit.items() if 'exec=False' in k),
           coprocessor_field_classes=dict(by_coproc),
           oracle_overcount_sites=by_coproc['register_only'] + by_coproc['undefined'],
           effect_conservation=dict(no=c['NO_OVERLAP'], may=c.get('MAY_OVERLAP', 0), unknown=c['UNKNOWN'],
                                    definite=s['effect_definite_overlap'], total=s['effect_total'],
                                    holds=c['NO_OVERLAP'] + c.get('MAY_OVERLAP', 0) + c['UNKNOWN'] + s['effect_definite_overlap'] == s['effect_total']),
           counts_changed=False,
           note='Annotation only: the 645,926 / 4,966,142 census is unchanged in M25. Over-counted register-only and '
                'UNDEFINED coprocessor sites and sites inside upstream-declared data units stay counted (conservative).')
Path('reports/m25-prov/census_annotation.json').write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
