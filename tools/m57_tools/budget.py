# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 memory budget (X100T_M57_MEMORY_OPTIMIZATION.md): the mod image's sections, objects and largest symbols at M51, M56
and M57, and what moved where. M51 from reports/m51-prov/budget.json; M56 and M57 from build layouts (memory_layout.image_layout)
recorded by still_effects.build. Static evidence: a passing layout is not hardware evidence. NO SAFE REGION VERIFIED.
Usage: python reports/m57_tools/budget.py M56_LAYOUT M57_LAYOUT [--json OUT]"""
import argparse
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
IMAGE = 327_680
STATE = 0x10000


def sections(layout):
    return {s['name']: s['size'] for s in layout['sections']}


def stable(name):
    """Object names without the build's process-id prefix (generated sources)."""
    head, _, rest = name.partition('-')
    return rest if head.isdigit() else name


def objects(layout):
    return {stable(name): dict(sizes, total=sum(sizes.values())) for name, sizes in layout['objects'].items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('m56', type=Path)
    parser.add_argument('m57', type=Path)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    m51 = json.loads((DEV / 'reports/m51-prov/budget.json').read_text())
    m56, m57 = json.loads(args.m56.read_text()), json.loads(args.m57.read_text())
    m51_objects = {stable(row['object']): dict(row['m51'], total=sum(row['m51'].values())) for row in m51['objects']}
    o56, o57 = objects(m56), objects(m57)
    rows = []
    for name in sorted(set(m51_objects) | set(o56) | set(o57)):
        a, b, c = m51_objects.get(name), o56.get(name), o57.get(name)
        rows.append(dict(object=name, m51=a, m56=b, m57=c, m56_to_m57=(c or {}).get('total', 0) - (b or {}).get('total', 0)))
    rows.sort(key=lambda r: -((r['m57'] or {}).get('total', 0)))
    moved = sum(p['size'] for p in m57.get('state_bss', []))
    state_blocks_end = 0x2ca0
    out = dict(
        schema='x100t-m57-budget-1',
        image_limit=IMAGE,
        m51=dict(bytes=m51['m51']['bytes'], headroom=IMAGE - m51['m51']['bytes'], sections={s['name']: s['size'] for s in m51['m51']['sections']}),
        m56=dict(bytes=m56['bytes'], headroom=m56['headroom'], sections=sections(m56)),
        m57=dict(bytes=m57['bytes'], headroom=m57['headroom'], sections=sections(m57), state_bss=m57.get('state_bss', [])),
        change=dict(
            image=m57['bytes'] - m56['bytes'],
            relocated_to_mod_state=moved,
            image_change_without_relocation=m57['bytes'] + moved - m56['bytes'],
            mod_state_used=dict(m56=0x2c00, m57_blocks=state_blocks_end, m57_with_state_bss=max(state_blocks_end, max((int(p['end'], 16) - 0x5f0000 for p in m57.get('state_bss', [])), default=0))),
            mod_state_limit=STATE,
            candidate_total=dict(m56=m56['bytes'] + 0x2c00, m57=m57['bytes'] + max(state_blocks_end, max((int(p['end'], 16) - 0x5f0000 for p in m57.get('state_bss', [])), default=0))),
        ),
        largest=dict(m56=m56['largest'][:12], m57=m57['largest'][:12]),
        objects=rows,
        note='A passing layout check is not hardware evidence. Every region remains a candidate. NO SAFE REGION VERIFIED.')
    text = json.dumps(out, indent=1) + '\n'
    if args.json:
        args.json.write_text(text)
    c = out['change']
    print('M51', out['m51']['bytes'], 'M56', out['m56']['bytes'], 'M57', out['m57']['bytes'], 'headroom', out['m57']['headroom'])
    print('relocated', c['relocated_to_mod_state'], 'image change without relocation', c['image_change_without_relocation'])
    print('mod state used', c['mod_state_used'], 'candidate total', c['candidate_total'])
    for r in rows[:14]:
        print(r['object'], (r['m56'] or {}).get('total'), (r['m57'] or {}).get('total'), r['m56_to_m57'])


if __name__ == '__main__':
    main()
