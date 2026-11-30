# SPDX-License-Identifier: GPL-2.0-or-later
"""M36 host tier: the M35 provenance exception, the Wi-Fi dependency facts (read-only upstream records), the edited-slot
row fix in the mod source, the warp writer map, the section-table reference scan and the dial facts. No camera."""
import json
import re
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
PROV = DEV / 'reports/m36-prov'
UP = PROV / 'upstream'


def test_m35_exception_is_exactly_the_disclosed_file():
    d = json.loads((PROV / 'm35_provenance.json').read_text())
    assert d['entries'] == 494 and d['verified'] == 493 and d['disclosure_names_both_hashes']
    assert [m['path'] for m in d['mismatches']] == ['X100T_NEXT_MILESTONE.md']
    m = d['mismatches'][0]
    assert m['sealed'].startswith('c2714c4f') and m['current'].startswith('e69584af')


def test_capability_support_lives_in_4ccdaf0582_outside_the_prs():
    anc = [json.loads(l) for l in (UP / 'ancestry_4ccdaf.jsonl').read_text().splitlines()]
    by = {a['base']: a for a in anc}
    assert by['8ecd0309'] == {'base': '8ecd0309', 'status': 'ahead', 'ahead_by': 247, 'behind_by': 0}   # not in our pin
    assert by['2bf962cc']['status'] == 'behind' and by['e8a9178b']['status'] == 'behind'               # in the PR base
    c = json.loads((UP / '4ccdaf.json').read_text())
    assert c['sha'].startswith('4ccdaf0582') and c['author'] == 'Jake Teton-Landis'
    files = (UP / '4ccdaf.files.txt').read_text()
    assert 'virtual_network.rs' in files and 'Cargo.lock' in files


def test_pr_heads_unchanged():
    for n, head, ref in ((378, '2ed87ded', 'fujimod-x100t-v2'), (379, 'e8a9178b', 'x100t-features-v2')):
        p = json.loads((UP / ('pr%d.json' % n)).read_text())
        assert p['state'] == 'open' and not p['merged'] and p['head_sha'].startswith(head) and p['head_ref'] == ref


def test_upstream_reply_branch_requires_a_20_byte_query_and_option():
    ex = (UP / 'mt5931_main.excerpt.txt').read_text()
    assert 'Option<[u8; 20]>' in ex and 'body.len() == 20' in ex and 'GPL-2.0' in ex
    assert not (UP / 'mt5931_main.rs').exists()                      # no upstream source copy kept


def test_edited_slot_rows_fix_in_source():
    rec = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    body = re.search(r'void fx_film_rows_follow_slot\(int edited\)\n\{(.*?)\n\}', rec, re.S).group(1)
    assert 'READ_PROFILE_VALUE' in body and 'edited < FX_CURRENT_SET' in body and 'publish_cards()' in body
    assert re.search(r'void fx_film_rows_follow\(void\)\n\{\n    also_keep = -1;', rec)
    assert "(int)key != film && (int)key != also_keep" in rec and 'also_keep == CARD_FIRST_VALUE + i' in rec
    pro = (DEV / 'mod/x100t_fx_profiles.c').read_text()
    assert 'fx_film_rows_follow_slot(slot_index(EDIT_SLOT_CODE));    /* M36' in pro
    ctx = re.search(r'void x100t_fx_context\(int stage, int menu, int source, int setting\)\n\{(.*?)\n\}', pro, re.S).group(1)
    assert ctx.index('context_close') < ctx.index('if (editing)') < ctx.index('fx_film_rows_follow();')


def test_m35_close_logic_body_unchanged():
    old = (PROV / 'x100t_fx_profiles.c.m35').read_text()
    new = (DEV / 'mod/x100t_fx_profiles.c').read_text()
    take = lambda s: s[s.index('static void context_close(int stage, int source, int setting)\n{'):]
    assert take(old) == take(new)


def test_warp_writer_map():
    t = (PROV / 'warp_writers.txt').read_text()
    assert '0x9394d0 warp+0x30  check r1, #0xf | check r2, #0xf | bits 0+4 <- ldr [r0, #0x2c] | bits 0x10+4 <- ldr [r0, #0x30]' in t
    assert '0x9395a4 warp+0x48  bits 0+0xf <- ldrh [r0, #8] | bits 0x10+0xf <- ldrh [r0, #0xa]' in t
    assert "routine 0x93934c direct callers ['0x97ee4c']" in t and "routine 0x939548 direct callers ['0x97ee54']" in t


def test_upstream_relaxed_warp_rule_commit():
    t = (UP / 'warp_rule_blame.txt').read_text()
    assert '108 114 ba7e34a812' in t and 'frogboy33b' in t


def test_movie_table_is_flat_unity():
    r = json.loads((DEV / 'reports/m35-prov/movie-warp/warp.json').read_text())['registers']
    table = [r['%#x' % o] for o in range(0x60, 0xDC, 4)]
    assert len(table) == 31 and set(table) == {'0x10000'}
    assert (r['0x40'], r['0x44'], r['0x4c']) == ('0x1000', '0x1000', '0x10001')


def test_section_table_constant_refs():
    t = (PROV / 'section_table_refs.txt').read_text()
    assert 'movw/movt pairs: 6' in t and t.count(' 0x8a0000 |') == 6
    assert 'word-aligned literal words inside the entries [0x8A0040,0x8A016C): 13' in t
    assert t.count('pc-relative loads: 0') == 13


def test_dial_facts_unchanged():
    t = (DEV / 'X100T_M29_FEATURES_AND_CONTROLS.md').read_text()
    assert 'one event per half quadrature cycle' in t and 'full** cycle per modeled detent' in t


def test_m36_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m35-prov/fujimod_tracker_m35.json').read_text())
    b = json.loads((DEV / 'reports/m36-prov/fujimod_tracker_m36.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m36']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4} and b['m36_status_changes'] == 0
