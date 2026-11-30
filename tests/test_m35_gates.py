# SPDX-License-Identifier: GPL-2.0-or-later
"""M35 host tier: the direct-pick row fix in the mod source, and the Wi-Fi audit facts (upstream PR records saved by
read-only gh api, and our pinned emulator's MT5931 model). No camera; nothing here builds or fetches anything."""
import json
import re
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
UP = DEV / 'reports/m35-prov/upstream'
PROFILES = DEV / 'mod/x100t_fx_profiles.c'


def test_context_hook_follows_rows_after_every_close():
    src = PROFILES.read_text()
    body = re.search(r'void x100t_fx_context\(int stage, int menu, int source, int setting\)\n\{(.*?)\n\}', src, re.S).group(1)
    assert body.index('context_close(stage, source, setting)') < body.index('fx_film_rows_follow()')
    assert 'stage == STAGE_MENU_CLOSE || stage == STAGE_POPUP_CLOSE' in body


def test_preview_restore_logic_is_unchanged():
    old = (DEV / 'reports/m35-prov/x100t_fx_profiles.c.m34').read_text()
    new = PROFILES.read_text()
    take = lambda s, start: s[s.index(start):s.index('\n}\n', s.index(start))]
    old_body = take(old, '    /* With nothing for stock to save')
    new_body = take(new, '    /* With nothing for stock to save')
    assert old_body == new_body                            # the moved body is byte-identical


def test_pr_records():
    a = json.loads((UP / 'pr378.json').read_text())
    b = json.loads((UP / 'pr379.json').read_text())
    assert (a['state'], a['merged'], a['draft'], a['author']) == ('open', False, False, 'itsties')
    assert (b['state'], b['merged'], b['draft'], b['author']) == ('open', False, False, 'itsties')
    assert a['head_ref'] == 'fujimod-x100t-v2' and b['head_ref'] == 'x100t-features-v2'          # different branches
    assert a['head_sha'] == '2ed87ded979a3372a4e56f8c99ebb72a3518ba85'
    assert b['head_sha'] == 'e8a9178b8d90690b61624524995da5ec1ae6efec'
    assert json.loads((UP / 'compare_378_379.json').read_text()) == {'status': 'ahead', 'ahead_by': 24, 'behind_by': 0}


def test_wifi_button_binding_is_key_function_row_61():
    c = json.loads((UP / 'c259aa8bc2.json').read_text())
    assert 'KEY_FUNCTION on GPIO 2.11 (row 61)' in ' '.join(c['message'].split())
    assert {f['filename'] for f in c['files']} == {'catalog/bodies/x100t/controls.json',
                                                   'catalog/firmware/x100t/1.11/control-ids.generated.json',
                                                   'catalog/generation.generated.json'}


def test_capability_reply_commit_only_plumbs_the_option():
    c = json.loads((UP / 'e0fa9c3e01.json').read_text())
    rust = [f['filename'] for f in c['files'] if f['filename'].endswith('.rs')]
    assert rust == ['crates/catalog-run-inputs/src/options.rs']
    assert 'pub capability_reply: Option<[u8; 20]>' in (UP / 'e0fa9c3e01.patch').read_text()


def test_pinned_model_refuses_0x80_without_any_capability_option():
    mt = (DEV / 'fork/fujimod/crates/emulator-parts-io/src/wifi_module/mt5931.rs').read_text()
    assert 'NIC capability reply unqualified' in mt and 'capability_reply' not in mt
    opts = (DEV / 'fork/fujimod/crates/catalog-run-inputs/src/options.rs').read_text()
    assert 'capability_reply' not in opts and 'wifi_sdio_transfer_ticks' in opts       # the field #379 sits beside


def test_workspace_has_no_rust_toolchain():
    assert not (DEV.parents[0] / 'rust-native').exists()


def test_m35_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m34-prov/fujimod_tracker_m34.json').read_text())
    b = json.loads((DEV / 'reports/m35-prov/fujimod_tracker_m35.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m35']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4} and b['m35_status_changes'] == 0
