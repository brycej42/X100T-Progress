# SPDX-License-Identifier: GPL-2.0-or-later
"""M74: fractional tone across stock's power cycle, C1-C7 half steps, native FILM SIMULATION BKT for every plan-f picker
film, burst behavior, and the runner corrections behind them (X100T_M74_TONE_PERSISTENCE.md,
X100T_M74_FILM_BRACKETING.md, X100T_M74_BURST_EFFECTS.md, X100T_M74_EMULATOR_CAPABILITIES.md).

The photographs live in the experimental qualification directory; these tests read the recorded summaries made from them
by reports/m74_tools/frames.py and evidence.py."""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m74-prov'
RUNNER = (DEV / 'experimental/m63_loader/run.py').read_text().replace('\r\n', '\n')
EFFECTS = (DEV / 'mod/x100t_still_effects.c').read_text().replace('\r\n', '\n')
TONE = (DEV / 'mod/x100t_tone.c').read_text().replace('\r\n', '\n')


def load(name):
    return json.loads((PROV / name).read_text())


def runs(*names):
    out = {}
    for name in names:
        for run in load(name):
            out[run['run']] = run
    return out


def evidence():
    return load('persist-evidence.json')


def test_power_cycle_photographs_equal_their_uncycled_twins():
    pairs = {p['run']: p for p in evidence()['pairs']}
    for run in ('m74-p2-a-hl+1', 'm74-p2-g-hl+1.5', 'm74-p2-g-sh-0.5'):
        assert pairs[run]['max'] == 0, run
    assert pairs['m74-p2-g-hl+1.5-up']['max'] == 0                  # a native step after the restore gives exactly +2
    assert pairs['m74-p2-g-hl+1.5-nocycle']['max'] > 0              # the half step is visible against stock +1
    assert pairs['m74-p2-a-hl+1-undialed']['max'] > 0               # the harness defect the correction removed
    assert pairs['m74-c-c7-unsaved']['max'] == 0                    # a never-saved slot recalls HIGHLIGHT 0


def test_custom_slot_saves_and_recalls_a_half_step_across_a_cycle():
    frames = evidence()['sequences']['m74-c4-c2']
    nearest = [min(f['max_to'], key=f['max_to'].get) for f in frames]
    assert nearest == ['+1.5', '0', '+1.5', '+1.5']
    assert all(min(f['max_to'].values()) == 0 for f in frames)
    for failed in ('m74-c2-c2', 'm74-c3-c2'):                       # kept failed harness attempts: no save happened
        assert [min(f['max_to'], key=f['max_to'].get) for f in evidence()['sequences'][failed]] == ['+1.5', '0', '0', '0']


def test_anchor_rule_unchanged():
    assert 'static const unsigned char anchor_index[5] = {0, 2, 1, 0, 3};' in TONE


PICKER_FILMS = {'0000', '0002', '2001', '0006', '0105', '0005', '00f1', '01f1', '02f1', '03f1', '04f1', '06f1', '07f1',
                '08f1', '09f1'}


def test_every_bracket_frame_equals_the_single_shot_of_its_film():
    brackets = {k: v for k, v in runs('multi/fbkt.json', 'multi/fbkt2.json', 'multi/fbkt-cycle.json').items()
                if '-fbkt' in k}
    assert len(brackets) == 9
    modes = set()
    for name, run in brackets.items():
        assert run['frames'] == 3, name
        assert [f['tags']['0x1101'] for f in run['detail']] == ['0100', '0200', '0300'], name
        for frame in run['detail']:
            assert frame['reference']['max'] == 0, (name, frame['file'])
            modes.add(frame['tags']['0x1401'])
    assert modes - {None} == PICKER_FILMS        # 15 tagged films; stock's 4 MONOCHROME and SEPIA carry no FilmMode
    single = runs('multi/fbkt.json')
    assert [f['tags']['0x1401'] for f in single['m74-f-a-fbkt']['detail']] == ['0000', '0002', '2001']


def test_bracket_frames_are_distinct():
    for name in ('multi/fbkt-distinct.txt', 'multi/fbkt2-distinct.txt'):
        for line in (PROV / name).read_text().splitlines():
            pairs = line.split('pairwise')[1]
            assert ', 0)' not in pairs, line


def test_settings_in_brackets_and_bursts():
    fx = runs('multi/burstfx-all.json')
    for name in ('m74-b-g-fbkt-hl+1.5', 'm74-b-g-fbkt-chrome', 'm74-b-g-ch-hl+1.5'):
        assert all(f['reference']['max'] == 0 for f in fx[name]['detail']), name
    # CONTINUOUS frames equal the neutral single shot although Color Chrome STRONG was set: the passes are skipped.
    assert all(f['reference']['run'] == 'm74-d-g-single' and f['reference']['max'] == 0 for f in fx['m74-b-g-cl-chrome']['detail'])
    assert fx['m74-b-g-chrome']['detail'][0]['reference']['max'] > 0
    assert '*(volatile unsigned int *)(0xca2704u + 0x0cu) == 1' in EFFECTS and 'FX_CONTINUOUS_SKIPS' in EFFECTS


def test_runner_corrections_present_and_face_results_opt_in():
    assert 'board.native.sensor_rgb(a.sensor_node, w, h, rgb, a.sensor_white)' in RUNNER.split("elif kind == 'PO':")[1].split('elif kind')[0]
    assert "if control != 'power_switch':" in RUNNER and 'positions_reasserted' in RUNNER
    assert "ap.add_argument('--face-results', choices=['empty'], default=None," in RUNNER
    assert 'face_result_profile=a.face_results' in RUNNER
