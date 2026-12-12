# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: native SHAPE & ASPECT (65:24, 4:3, 5:4 for IMAGE SIZE L, M and S), the per-image metadata rule that fixed the
RAF preview defect, and the IMAGE SIZE footer (X100T_M75_HANDOFF.md, X100T_M75_PREVIEW_METADATA_CORRECTION.md,
X100T_M75_GEOMETRY_VALIDATION.md, X100T_M75_RAW_JPEG_GEOMETRY.md).

The structure tests build JPEG and RAF files in memory and decode them with reports/m75_tools/image_geometry.py. The
photograph tests read reports/m75-prov/evidence.json, collected from the experimental qualification directory by
reports/m75_tools/evidence.py."""
import io
import json
import re
import struct
import sys
from pathlib import Path

from PIL import Image

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m75-prov'
sys.path.insert(0, str(DEV / 'reports'))
from m75_tools.image_geometry import describe, inconsistent  # noqa: E402

SHAPE = (DEV / 'mod/x100t_shape.c').read_text().replace('\r\n', '\n')
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text().replace('\r\n', '\n')
EFFECTS = (DEV / 'src/x100t_dev/still_effects.py').read_text().replace('\r\n', '\n')

ADDED = {  # choice: encoded size, from the native-menu runs (plan-size2 m75-n2-*, plan-size5 m75-p-*)
    'L 65:24': (4896, 1808), 'L 4:3': (4352, 3264), 'L 5:4': (4080, 3264),
    'M 65:24': (3456, 1280), 'M 4:3': (3072, 2304), 'M 5:4': (2880, 2304),
    'S 65:24': (2496, 920), 'S 4:3': (2224, 1664), 'S 5:4': (2080, 1664),
}


def evidence():
    return json.loads((PROV / 'evidence.json').read_text())


def jpeg(width, height, exif_size=None):
    exif = Image.Exif()
    if exif_size:
        sub = exif.get_ifd(0x8769)
        sub[0xa002], sub[0xa003] = exif_size
    out = io.BytesIO()
    Image.new('RGB', (width, height), (90, 90, 90)).save(out, 'JPEG', exif=exif.tobytes() if exif_size else b'')
    return out.getvalue()


def raf(preview, sensor=(4992, 3296)):
    header = bytearray(b'FUJIFILMCCD-RAW 0201FF383501X100T'.ljust(84, b'\0'))
    meta = struct.pack('>I', 1) + struct.pack('>HH', 0x100, 4) + struct.pack('>HH', sensor[1], sensor[0])
    cfa = bytes(64)
    jo = 108
    ho = jo + len(preview)
    co = ho + len(meta)
    header += struct.pack('>6I', jo, len(preview), ho, len(meta), co, len(cfa))
    return bytes(header) + preview + meta + cfa


# -- structure: each image is described by its own encoded size and its own Exif claim -----------------------------

def test_decoder_flags_a_preview_whose_exif_claims_a_crop_it_does_not_have(tmp_path):
    path = tmp_path / 'defect.RAF'
    path.write_bytes(raf(jpeg(1920, 1280, (1920, 712))))             # the m75-c-raw-1 defect, rebuilt
    rows = describe(path)['images']
    assert rows[0]['role'] == 'RAF embedded JPEG' and rows[0]['sof'] == [1920, 1280]
    assert rows[0]['exif'] == [1920, 712] and rows[0]['consistent'] is False
    assert rows[-1]['role'] == 'RAF CFA payload' and rows[-1]['sensor'] == [4992, 3296]


def test_decoder_accepts_consistent_images(tmp_path):
    good = tmp_path / 'good.RAF'
    good.write_bytes(raf(jpeg(1920, 1280, (1920, 1280))))
    assert inconsistent(describe(good)) == []
    main = tmp_path / 'main.JPG'
    main.write_bytes(jpeg(4896 // 16, 1808 // 16, (4896 // 16, 1808 // 16)))
    assert inconsistent(describe(main)) == []


# -- the recorded defect and its correction ---------------------------------------------------------------------------

def test_reproducer_of_the_preview_defect_is_kept():
    runs = evidence()['runs']
    rows = [i for f in runs['m75-c-raw-1']['files'] if f['file'].endswith('.RAF') for i in f['images']]
    assert rows[0]['pixels'] == [1920, 1280] and rows[0]['exif'] == [1920, 712] and rows[0]['consistent'] is False
    stock = [i for f in runs['m75-c-raw-0']['files'] if f['file'].endswith('.RAF') for i in f['images']]
    assert stock[0]['consistent'] is True


def test_plan_size3_per_image_decisions_lagged_one_shot():
    # plan-size3 matched Exif blocks to recorded decisions; stock builds the Exif first, so the first shot kept 3264
    late = [json.loads(line) for line in (PROV / 'meta-size3.jsonl').read_text().splitlines()]
    bad = {d['run']: sum(1 for f in d['files'] for i in f['images'] if i['consistent'] is False) for d in late}
    assert bad['m75-m-L6524-play'] == 3 and bad['m75-m-raw-L32'] == 0 and sum(bad.values()) == 17


def test_every_image_of_the_corrected_build_is_consistent():
    runs = {k: v for k, v in evidence()['runs'].items() if k.startswith('m75-p-')}
    assert len(runs) >= 14
    images = [(r, f['file'], i) for r, d in runs.items() for f in d['files'] for i in f['images']]
    assert len(images) >= 100
    assert [x for x in images if x[2]['consistent'] is False] == []
    for run, d in runs.items():
        if d['last_report'] and 'mismatch' in d['last_report'][0]:
            assert d['last_report'][0]['mismatch'] == 0, run


def test_raw_previews_keep_stock_geometry_and_cfa():
    ev = evidence()
    for run in ('m75-p-raw-L6524', 'm75-p-raw-L43', 'm75-p-raw-L54', 'm75-p-raw-M54', 'm75-p-raw-S6524',
                'm75-p-raw-S43'):
        files = {f['file']: f for f in ev['runs'][run]['files']}
        preview = files['save0/DSCF0001.RAF']['images'][0]
        assert preview['pixels'] == preview['exif'] == [1920, 1280], run
        report = ev['runs'][run]['last_report'][0]
        assert report['refused_in'] == '0x5000780' and report['reason'] == '0x4', run   # 1920 x 1280: not a primary
        assert ev['raf'][run]['equal'], run                                                # sensor samples untouched
    assert ev['raf']['m75-p-raw-L32']['equal']                                            # stock ratio: stock CFA


def test_ratio_switching_and_persistence():
    runs = evidence()['runs']
    sizes = [i['pixels'] for f in runs['m75-p-switch']['files'] if f['file'].startswith('save2') for i in f['images']
             if i['role'] == 'main JPEG']
    assert sizes == [[4896, 1808], [4896, 2760], [3264, 3264]]                 # L 65:24, then stock 16:9 and 1:1
    assert runs['m75-p-switch']['last_report'][1] == {'ratio': 0}
    cycled = [i['pixels'] for f in runs['m75-p-persist']['files'] if f['file'].startswith('save1')
              for i in f['images'] if i['role'] == 'main JPEG']
    assert cycled == [[4896, 1808], [4896, 1808]]                              # across stock's power cycle


def test_film_bracketing_and_burst_crop_every_frame():
    runs = evidence()['runs']
    for run, count in (('m75-p-fbkt', 3), ('m75-p-L6524-play', 3), ('m75-p-cl', 4)):
        mains = [i for f in runs[run]['files'] if f['file'].startswith(f'save{2 if run.endswith("play") else 0}')
                 for i in f['images'] if i['role'] == 'main JPEG']
        assert len(mains) == count and all(i['pixels'] == i['exif'] == [4896, 1808] for i in mains), run


# -- geometry ---------------------------------------------------------------------------------------------------------

def test_added_choices_are_centered_crops_of_stock_3_2():
    crops = evidence()['crops']
    by_size = {c['width'] * 10000 + c['height']: c for c in crops.values()}
    for choice, (w, h) in ADDED.items():
        c = by_size[w * 10000 + h]
        assert (c['top'], c['left']) == (c['centered_top'], c['centered_left']), choice
        assert c['mean'] < 1 and w % 16 == 0 and h % 8 == 0, choice
    assert crops['m75-n2-L65x24']['identical'] and crops['m75-n2-M65x24']['identical']


def test_shape_crops_only_stock_primary_frames():
    assert re.search(r'\(width == 4896u && height == 3264u\) \|\| \(width == 3456u && height == 2304u\) \|\|\s*'
                     r'\(width == 2496u && height == 1664u\)', SHAPE)
    assert 'decision_' not in SHAPE                       # no per-image queue between Exif and encoder: one predicate
    assert 'return refuse(input, 4u);' in SHAPE


# -- IMAGE SIZE footer ------------------------------------------------------------------------------------------------

def test_footer_hook_replaces_one_stock_word():
    assert "SHAPE_FOOTER, SHAPE_FOOTER_WORD = 0x19e7928, 0xe1a00005" in EFFECTS
    assert "'STOCK_FOOTER_BACK': 0x19e792c" in EFFECTS
    assert 'x100t_footer_entry:' in ENTRY and 'b STOCK_FOOTER_BACK' in ENTRY


# -- photographic compatibility (reports/m75-prov/effects.json, quality.json) -----------------------------------------

def test_every_effect_is_visible_at_both_aspects_and_pixel_effects_equal_the_band():
    effects = json.loads((PROV / 'effects.json').read_text())
    assert set(effects) >= {'grain', 'clarity', 'halation', 'halation-ultra', 'chrome', 'leaks', 'borders', 'stamp',
                            'negative', 'tone', 'mono'}
    for name, e in effects.items():
        assert e['3x2']['size'] == [4896, 3264] and e['6524']['size'] == [4896, 1808], name
        assert e['3x2']['effect'] > 0.1 and e['6524']['effect'] > 0.1, name
        assert e['3x2']['consistent'] and e['6524']['consistent'], name
        assert e['twin_band_vs_crop'] == 0, name                     # the no-effect crop is the band exactly
    for name in ('grain', 'clarity', 'halation', 'halation-ultra', 'chrome', 'negative', 'tone', 'mono'):
        assert effects[name]['band_vs_crop'] == 0, name             # pixel-local: computed on the frame, then cropped
    assert effects['halation-ultra']['6524']['effect'] > effects['halation']['6524']['effect']
    for name in ('borders', 'leaks', 'stamp'):
        assert effects[name]['band_vs_crop'] > 0, name              # frame-relative: laid out to the crop
    x0, y0, x1, y1 = effects['stamp']['6524']['changed_box']
    assert x0 > 4896 * 3 // 4 and y0 > 1808 * 3 // 4 and y1 < 1808      # inside the crop's own lower-right corner
    assert effects['borders']['6524']['changed_box'] == [0, 0, 4895, 1807]


def test_quality_modes_keep_stock_tables_and_crop_the_band():
    quality = json.loads((PROV / 'quality.json').read_text())
    for mode in ('normal', 'ultra', 'ultraraw'):
        q = quality[mode]
        assert q['same_tables'] and q['band_mean'] == 0 and q['band_max'] == 0, mode
        assert q['3x2']['consistent'] and q['6524']['consistent'], mode
    assert quality['ultraraw']['same_cfa'] and quality['ultraraw']['6524']['raf_consistent']


def test_raw_only_keeps_the_ratio_and_stock_raw():
    ev = evidence()
    assert ev['raf']['m75-q-raw-6524']['equal'] is False                  # kept harness defect: ISO 400 (see runs.py)
    assert ev['raf']['m75-q2-raw-6524']['equal'] is True
    run = ev['runs']['m75-q2-raw-6524']
    assert run['last_report'][1] == {'ratio': 1} and run['last_report'][0]['refused_in'] == '0x5000780'
    preview = run['files'][0]['images'][0]
    assert preview['pixels'] == preview['exif'] == [1920, 1280]


def test_quick_menu_cycles_stock_choices_and_clears_or_keeps_the_ratio():
    runs = evidence()['runs']
    assert runs['m75-qn-keep']['last_report'][1] == {'ratio': 1}
    assert [i['pixels'] for f in runs['m75-qn-keep']['files'] for i in f['images'] if i['role'] == 'main JPEG'] == [[4896, 1808]]
    assert runs['m75-qn-turn']['last_report'][1] == {'ratio': 0}
    assert [i['pixels'] for f in runs['m75-qn-turn']['files'] for i in f['images'] if i['role'] == 'main JPEG'] == [[4896, 2760]]


def test_all_eighteen_choices_encode_at_their_footer_size():
    runs = evidence()['runs']
    stock = {'m75-r-a-L3x2': [4896, 3264], 'm75-r-a-L16x9': [4896, 2760], 'm75-r-a-L1x1': [3264, 3264],
             'm75-r-a-M3x2': [3456, 2304], 'm75-s-M16x9': [3456, 1944], 'm75-s-M1x1': [2304, 2304],
             'm75-r-a-S3x2': [2496, 1664], 'm75-s-S16x9': [2496, 1408], 'm75-s-S1x1': [1664, 1664]}
    for run, size in stock.items():
        mains = [i for f in runs[run]['files'] for i in f['images'] if i['role'] == 'main JPEG']
        assert mains[-1]['pixels'] == size and mains[-1]['consistent'], run
    found = {(v['width'], v['height']) for v in evidence()['crops'].values()}
    assert found == {tuple(v) for v in ADDED.values()}
