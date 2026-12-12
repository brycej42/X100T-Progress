# SPDX-License-Identifier: GPL-2.0-or-later
"""M33 host tier: the hide-films fix in the mod source, the test cards built by the host tools, and the card exchange
format. No camera; nothing here is a firmware change."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange as X  # noqa: E402
from x100t_dev.hide_films_page import HideFilmsPage, PageError  # noqa: E402

CARDS = DEV / 'reports/m33-prov/cards'
MOD = DEV / 'mod/x100t_fx_recipes.c'
PROFILES = DEV / 'mod/x100t_fx_profiles.c'


def settings(card):
    return json.loads(json.loads((CARDS / card).read_text())['FUJIMOD/SETTINGS.JSN'])


# ---------------- the fix, in source ----------------
def test_rows_follow_is_defined_and_rebuilds_from_the_pristine_copy():
    src = MOD.read_text()
    body = re.search(r'void fx_film_rows_follow\(void\)\n\{(.*?)\n\}', src, re.S).group(1)
    assert 'films_ready' in body and 'cards_published = 0' in body and 'publish_cards()' in body
    assert 'void fx_film_rows_follow(void);' in (DEV / 'mod/x100t_fx_settings.h').read_text()


def test_recall_calls_rows_follow_after_the_fallback():
    body = re.search(r'static void recall\(int from\)\n\{(.*?)\n\}', PROFILES.read_text(), re.S).group(1)
    assert body.index('fx_film_fallback()') < body.index('fx_film_rows_follow()')


def test_base_rows_still_keep_the_current_film_and_never_hide_all():
    src = MOD.read_text()
    # M66 correction (2026-12-06): a table whose keys are not film values (RAW CONVERSION's picker,
    # CARD_TABLE_KEYS_NOT_FILMS) keeps every base row; film tables hide as before.
    assert '|| (int)key == film' in src and (
        'if (kept && !(table->flags & CARD_TABLE_KEYS_NOT_FILMS) && key < BUILTIN_IDS && hidden_builtin >> key & 1 &&' in src)
    assert 'film == CARD_FIRST_VALUE + i' in src


def test_capture_is_once_per_boot():
    body = re.search(r'static void capture_base_rows\(void\)\n\{(.*?)\n\}', MOD.read_text(), re.S).group(1)
    assert 'if (pristine_ready)' in body                   # a rebuild never captures an already filtered table


# ---------------- the cards ----------------
def test_cards_hidden_lists():
    assert settings('hide3.json')['films']['hidden'] == [0, 5, 202]
    assert settings('unhidden.json')['films']['hidden'] == []
    assert settings('allhidden.json')['films']['hidden'] == list(range(24)) + [200, 201, 202]


def test_cards_differ_only_in_films_hidden():
    a, b = (json.loads((CARDS / n).read_text()) for n in ('hide3.json', 'unhidden.json'))
    assert sorted(a) == sorted(b) and all(a[k] == b[k] for k in a if k != 'FUJIMOD/SETTINGS.JSN')
    sa, sb = settings('hide3.json'), settings('unhidden.json')
    sa.pop('films'), sb.pop('films')
    assert sa == sb


def test_cards_slots():
    s = settings('hide3.json')['recipes']
    assert s == {'c1': 'SEPIA.JSN', 'c2': 'PROVIA.JSN', 'c4': 'VELVIA.JSN', 'c3': 'CARD202.JSN'}
    spec = json.loads((CARDS / 'hide3.json').read_text())
    assert json.loads(spec['FUJIMOD/RECIPES/SEPIA.JSN'])['film_simulation'] == 'Sepia'
    assert json.loads(spec['FUJIMOD/RECIPES/CARD202.JSN'])['film_simulation'] == '202.JSN'


def test_page_refuses_hiding_every_film(tmp_path):
    spec = json.loads((CARDS / 'unhidden.json').read_text())
    for path, text in spec.items():
        f = tmp_path / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    page = HideFilmsPage(tmp_path)
    ids = page.ids()
    for i in ids[:-1]:
        page.set_hidden(i, True)
    with pytest.raises(PageError, match='last shown'):
        page.set_hidden(ids[-1], True)


# ---------------- exchange format ----------------
@pytest.mark.parametrize('card', ['hide3.json', 'unhidden.json', 'allhidden.json'])
def test_exchange_round_trip(card):
    spec = json.loads((CARDS / card).read_text())
    doc = X.export(spec)
    back = X.to_card_spec(json.loads(json.dumps(doc)))
    assert sorted(back) == sorted(spec)
    for path in spec:
        assert json.loads(back[path]) == json.loads(spec[path])


def test_exchange_carries_hidden_and_slots():
    doc = X.export(json.loads((CARDS / 'hide3.json').read_text()))
    assert doc['schema'] == 'x100t-card-exchange-1' and doc['films']['hidden'] == [0, 5, 202]
    assert doc['slots']['c3'] == 'CARD202.JSN' and set(doc['card_films']) == {'200.JSN', '201.JSN', '202.JSN'}


@pytest.mark.parametrize('mutate,match', [
    (lambda d: d['films'].update(hidden=[True]), 'film IDs'),
    (lambda d: d['films'].update(hidden=[13.0]), 'film IDs'),
    (lambda d: d['films'].update(hidden=[216]), 'film IDs'),
    (lambda d: d['films'].update(hidden=[5, 5]), 'film IDs'),
    (lambda d: d['slots'].update(c8='SEPIA.JSN'), 'bad slot'),
    (lambda d: d['slots'].update(c1='MISSING.JSN'), 'does not carry'),
    (lambda d: d['card_films'].update({'216.JSN': {}}), '200-215'),
    (lambda d: d.update(schema='other'), 'not an'),
])
def test_exchange_refuses_invalid_documents(mutate, match):
    doc = X.export(json.loads((CARDS / 'hide3.json').read_text()))
    mutate(doc)
    with pytest.raises(X.ExchangeError, match=match):
        X.validate(doc)


def test_m33_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m32-prov/fujimod_tracker_m32.json').read_text())
    b = json.loads((DEV / 'reports/m33-prov/fujimod_tracker_m33.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    cur = {r['original_text']: r for r in b['records'] if r['category'] == 'fujimod_feature' and r['source_snapshot'] != 'legacy-x70-71'}
    assert cur['hide-films']['status'] == 'EMULATOR_ONLY' and 'FIXED' in cur['hide-films']['note']
    assert b['m33_status_changes'] == 0
