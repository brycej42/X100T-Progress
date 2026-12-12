# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 memory accounting (X100T_M58_MEMORY_ACCOUNTING.md): the mod image, the mod state region (blocks and .state_bss),
the still pass's scratch, temporary allocations and the spill region, M57 against M58, from the builds' layouts
(memory_layout.image_layout, recorded by still_effects.build). Static evidence: a passing layout is not hardware evidence.
NO SAFE REGION VERIFIED.
M57 from its sealed budget (reports/m57-prov/budget.json); M58 from the final build's layout.
Usage: python reports/m58_tools/budget.py M58_LAYOUT [--json OUT]"""
import argparse
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m57_tools.budget import IMAGE, STATE, objects, sections  # noqa: E402
from x100t_dev import memory_layout as ml  # noqa: E402

M57_BLOCKS_END = 0x2ca0


def state_end(layout, blocks_end):
    return max(blocks_end, max((int(p['end'], 16) - ml.STATE for p in layout.get('state_bss', [])), default=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('m58', type=Path)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    sealed = json.loads((DEV / 'reports/m57-prov/budget.json').read_text())
    m57 = dict(sealed['m57'], largest=sealed['largest']['m57'],
               sections=[dict(name=k, size=v) for k, v in sealed['m57']['sections'].items()],
               objects={row['object']: {k: v for k, v in row['m57'].items() if k != 'total'} for row in sealed['objects'] if row['m57']})
    m58 = json.loads(args.m58.read_text())
    blocks_end = ml.check_state_blocks()
    o57, o58 = objects(m57), objects(m58)
    rows = []
    for name in sorted(set(o57) | set(o58)):
        a, b = o57.get(name), o58.get(name)
        change = (b or {}).get('total', 0) - (a or {}).get('total', 0)
        if change or name not in o57:
            rows.append(dict(object=name, m57=(a or {}).get('total'), m58=(b or {}).get('total'), change=change))
    rows.sort(key=lambda r: -abs(r['change']))
    new_blocks = [dict(offset=hex(off), bytes=size, name=name, writer=writer, lifetime=life)
                  for off, size, name, writer, life in ml.STATE_BLOCKS if off >= M57_BLOCKS_END]
    s57, s58 = state_end(m57, M57_BLOCKS_END), state_end(m58, blocks_end)
    out = dict(
        schema='x100t-m58-budget-1',
        image_limit=IMAGE,
        m57=dict(bytes=m57['bytes'], headroom=m57['headroom'], sections=sections(m57), state_bss=m57.get('state_bss', [])),
        m58=dict(bytes=m58['bytes'], headroom=m58['headroom'], sections=sections(m58), state_bss=m58.get('state_bss', [])),
        state=dict(limit=STATE, m57_blocks_end=M57_BLOCKS_END, m58_blocks_end=blocks_end, new_blocks=new_blocks,
                   m57_used=s57, m58_used=s58),
        change=dict(image=m58['bytes'] - m57['bytes'], text=sections(m58)['.text'] - sections(m57)['.text'],
                    bss=sections(m58)['.bss'] - sections(m57)['.bss'], state=s58 - s57,
                    candidate_total=dict(m57=m57['bytes'] + s57, m58=m58['bytes'] + s58)),
        objects=rows,
        largest=m58['largest'][:12],
        spill='off by default (X100T_FX_SPILL unset); not used by any M58 run',
        note='A passing layout check is not hardware evidence. Every region remains a candidate. NO SAFE REGION VERIFIED.')
    if args.json:
        args.json.write_text(json.dumps(out, indent=1) + '\n')
    c = out['change']
    print('M57', m57['bytes'], 'M58', m58['bytes'], 'headroom', m58['headroom'], 'change', c)
    print('state', out['state'])
    for r in rows:
        print(r)


if __name__ == '__main__':
    main()
