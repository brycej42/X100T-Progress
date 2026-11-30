# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock power cycle with preserved storage, in separate emulator processes.

Needs the local fork of the native emulator: it adds X70's declared usbcharge register
contract at address 10 as a second bus 1 bank. Register values there are X70's
unmeasured zero defaults, not X100T measurements, so results carry that limit.

shutdown  select a film with keys, idle until stock auto power-off reaches its halt, save media
start     boot from saved media, with adapter at boot, at REC, or absent; report what stock does
"""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import struct

from emulator.boards.profile import freeze, thaw
from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import film_assets, rec_film, two_boot
from .boot_probe import SHADOW, SHADOW_BYTES
from .bus1_profile import with_mode9
from .film_capture import patch_means, patch_scene, shoot
from .film_menu import CONVERSION_SLOT, SENTINEL_COMPARE, FilmMenu
from .film_menu_run import NAMES, choose
from .film_processing_mod import BUILD, REGION, Adapter, branch, sites
from .film_processing_run import CARD, NAND, shadow_words
from .first_start import hold, modes
from .rec_film import BANK, Rec
from .rec_sweep import leave_menu, navigate_to_film_row
from .shutdown_probe import STOP
from .shutter_probe import saved

CHARGE_BANK = 0x80
X70_CHARGE_VALUES = (2, 5, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19)
X70_CHARGE_MASKS = (7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18)
real_second_boot = two_boot.second_boot
BOOT_POLL = 50_000
TEXT_TABLE = 0x4c2230
BRACKETS = 0xca2704 + 0x684
FILM_TOTAL = len(NAMES)
TEXT_ROUTINE = 0x1c78a54
DUMP = (0, 0x2000000)


def with_charge_bank(profile):
    profile = with_mode9(profile)
    board = thaw(profile.board)
    replies = board['service_controllers']['control_bus1']['replies']
    replies['register_values'] = replies['register_values'] + [[CHARGE_BANK + r, 0] for r in X70_CHARGE_VALUES]
    replies['register_write_masks'] = replies['register_write_masks'] + [[CHARGE_BANK + r, 255] for r in X70_CHARGE_MASKS]
    return replace(profile, board=freeze(board))


def second_boot(packet, nand, profile, scene=None, card=False, capture=0):
    return real_second_boot(packet, nand, with_charge_bank(profile), scene, card, capture)


def packet_of(board):
    from .two_boot import persistent_packet
    power = next(device for device in board.devices if type(device).__name__ == 'PowerInputs')
    return persistent_packet(power).hex()


def start_board(nand, packet, output, card_bytes, scale=0.3, scene=None):
    """scene: an RGB image for the emulated sensor (M45: test_chart.film_scene); default the twelve-patch scene."""
    rec_film.second_boot = second_boot
    rec_film.JAKE_RECORDED_PACKET = packet
    rec = Rec(nand, output, card=True, capture=2, scene=scene if scene is not None else patch_scene(scale=scale))
    CardFiles.for_board(rec.board).retain(CardMedium.restored(card_bytes), True, False)
    return rec


def code_ready(board):
    """True once stock code occupies every hook site and the text table holds data."""
    return all(bytes(board.inspect_memory(site, 4))[3] == 0xeb for _, site, _ in sites())


def run_to_halt(rec, limit_seconds=900):
    board, seen = rec.board, []
    for second in range(limit_seconds):
        try:
            hold(board, 1)
        except Exception as error:
            text = str(error)
            if 'supply off' in text or 'supply off' in str(board.failure):
                return dict(kind='supply-off', second=second, modes=seen, message=text[:200])
            return dict(kind='refused', second=second, modes=seen, message=text[:400])
        row = modes(board)
        if not seen or seen[-1][2:] != [row['ui'], row['system']]:
            seen.append([second, row['instructions'], row['ui'], row['system']])
            print(seen[-1], flush=True)
        pcs = [registers[0] for registers in board.execution_boundary()[3]]
        if STOP in pcs:
            return dict(kind='stock-halt', second=second, modes=seen, pcs=[hex(pc) for pc in pcs])
    return dict(kind='timeout', modes=seen)


def interrupted(rec, changes):
    """Stop at the Nth NAND change after POWOFF begins: a modeled power loss between pages."""
    board = rec.board
    for second in range(900):
        hold(board, 1)
        if modes(board)['ui'] == 14:
            break
    previous = hashlib.sha256(board.nand.medium().to_bytes()).digest()
    seen = 0
    for step in range(40000):
        try:
            board.run(50_000)
        except Exception as error:
            if 'supply off' not in str(error):
                raise
            return dict(kind='supply-off-before-change', changes=seen, step=step)
        current = hashlib.sha256(board.nand.medium().to_bytes()).digest()
        if current != previous:
            previous, seen = current, seen + 1
            if seen >= changes:
                return dict(kind='interrupted', changes=seen, step=step, instructions=board.instructions,
                            busy=board.nand.state()['busy'])
    return dict(kind='no-change', changes=seen)


def save_media(rec, output, report):
    board = rec.board
    nand = board.nand.medium().to_bytes()
    (output / 'nand.bin').write_bytes(nand)
    (output / 'packet.txt').write_text(packet_of(board))
    card = CardFiles.for_board(board).medium()
    (output / 'card.bin').write_bytes(card.to_bytes())
    report['nand_sha256'] = hashlib.sha256(nand).hexdigest()
    report['nand_busy'] = board.nand.state()['busy']


def shutdown(args):
    output = args.output
    original = (args.media / 'nand.bin').read_bytes() if args.media else NAND.read_bytes()
    packet = (args.media / 'packet.txt').read_text() if args.media else two_boot.JAKE_RECORDED_PACKET
    card = (args.media / 'card.bin').read_bytes() if args.media else CARD.read_bytes()
    rec = start_board(original, packet, output, card)
    board = rec.board
    board.run(150_000_000)
    report = dict(failure=None, film=args.film)
    if args.film or (args.keys and not args.stock_keys):
        adapter = Adapter(board, json.loads((BUILD / 'manifest.json').read_text()))
        adapter.install()
        FilmMenu(board, film_list(args.menu_films), film_assets.load()[:args.menu_films]).plan().install()
        if args.film:
            choose(rec, film_assets.picker_order(film_assets.load()).index(args.film), 'DOWN', output, 'select')
    elif args.stock_film is not None:
        choose(rec, args.stock_film, 'DOWN', output, 'select')
    for key in args.keys.split():
        if key == 'OPEN':
            rec.open_menu()
        else:
            rec.tap(key, 0.8)
    report['selected'] = modes(board)
    report['brackets'] = list(struct.unpack('<3I', bytes(board.inspect_memory(BRACKETS, 12))))
    if args.interrupt:
        report['halt'] = interrupted(rec, args.interrupt)
    else:
        report['halt'] = run_to_halt(rec)
    report['final'] = modes(board)
    save_media(rec, output, report)
    now = (output / 'nand.bin').read_bytes()
    changed = [i for i in range(0, len(now), 0x800) if now[i:i + 0x800] != original[i:i + 0x800]]
    report['nand_changed_pages'] = len(changed)
    report['nand_first_changed'] = [hex(i) for i in changed[:8]]
    (output / 'shutdown.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != 'halt'})[:900], report['halt']['kind'], str(report['halt'].get('message'))[:300])


def boot_install(rec, manifest, directory, films, report):
    """Place each checked word as soon as its stock value appears, from the first unit onward.

    Nothing is written to a stock location until that location holds its expected stock word.
    """
    board = rec.board
    stages = {}

    def u32(address):
        return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')

    while u32(CONVERSION_SLOT) == 0:
        board.run(BOOT_POLL)
    stages['first_unit'] = board.instructions
    data = (directory / 'emulated-ram-region.bin').read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest['region_sha256']:
        raise ValueError('Region differs from its manifest')
    if any(bytes(board.inspect_memory(REGION, len(data)))):
        raise ValueError('Emulated region is not empty at boot')
    board.write_memory(REGION, data)
    adapter = Adapter(board, manifest, directory)
    board.write_memory(adapter.state + 16, struct.pack('<12I', *[site + 4 for _, site, _ in sites()]))
    menu = FilmMenu(board, films, film_assets.with_cards(film_assets.load())[:len(films)]).plan_core()
    pending = menu.take()
    names = {k: int(v, 0) for k, v in manifest['symbols'].items()}
    hooks = [(site, target) for _, site, target in sites()]
    placed = []
    sentinel_planned = text_planned = False
    limit = board.instructions + 150_000_000
    while board.instructions < limit and (pending or hooks or not text_planned):
        board.run(BOOT_POLL)
        for row in list(pending):
            if u32(row['address']) == row['old'] and (not row.get('guard') or u32(row['guard'][0]) == row['guard'][1]):
                board.write_memory(row['address'], struct.pack('<I', row['new']))
                placed.append([row['label'], hex(row['address']), board.instructions])
                pending.remove(row)
        for item in list(hooks):
            word = u32(item[0])
            if word >> 24 == 0xeb:
                board.write_memory(item[0], struct.pack('<I', branch(item[0], names[item[1]])))
                placed.append(['hook', hex(item[0]), board.instructions])
                hooks.remove(item)
        if not sentinel_planned and u32(SENTINEL_COMPARE) != 0:
            pending += menu.plan_sentinel().take()
            sentinel_planned = True
        if not text_planned and u32(TEXT_ROUTINE) != 0 and any(bytes(board.inspect_memory(TEXT_TABLE, 66))):
            stages['text'] = board.instructions
            pending += menu.plan_text().take()
            text_planned = True
    if pending or hooks or not text_planned:
        raise RuntimeError(f'Boot install incomplete: {pending[:3]} {hooks[:3]} {text_planned}')
    stages['complete'] = board.instructions
    report['boot_stages'] = stages
    report['boot_placed'] = placed
    return adapter


def film_list(count):
    return [(14 + i, NAMES[i] if i < len(NAMES) else f'Test {14 + i}') for i in range(count)]


def load_film(rec, manifest, directory, early):
    board = rec.board
    adapter = Adapter(board, manifest, directory)
    adapter.install()
    return adapter


def start(args):
    source = args.media
    nand, packet = (source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text()
    output = args.output
    rec = start_board(nand, packet, output, (source / 'card.bin').read_bytes())
    board = rec.board
    report = dict(failure=None, mode=args.adapter, source=str(source))
    directory = BUILD.with_name('build-trace') if args.trace else BUILD
    manifest = json.loads((directory / 'manifest.json').read_text())
    adapter = None
    try:
        if args.adapter == 'boot':
            adapter = boot_install(rec, manifest, directory, film_list(args.menu_films), report)
        board.run(150_000_000)
        if args.adapter == 'rec':
            adapter = load_film(rec, manifest, directory, False)
            FilmMenu(board, film_list(args.menu_films), film_assets.load()[:args.menu_films]).plan().install()
        if args.dump:
            (output / 'ram.bin').write_bytes(bytes(board.inspect_memory(*DUMP)))
        report['after_boot'] = modes(board)
        report['brackets'] = list(struct.unpack('<3I', bytes(board.inspect_memory(BRACKETS, 12))))
        _, report['words'] = shadow_words(board)
        if args.regression:
            from .film_menu_run import regression
            regression(rec, adapter, output)
            return
        rec.capture('rec')
        rec.open_menu()
        navigate_to_film_row(rec)
        rec.capture('menu')
        rec.tap('EXE_M')
        rec.capture('picker')
        rec.tap('DISP_B')
        leave_menu(rec)
        report['after_menu'] = modes(board)
        shoot(rec)
        photos = saved(board, output)
        report['photos'] = [dict(file=Path(p['path']).name, sha256=p['sha256'], patches=patch_means(output / Path(p['path']).name))
                            for p in photos]
        report['after_photo'] = modes(board)
        _, report['words_after'] = shadow_words(board)
        if adapter:
            report['adapter'] = adapter.read()
            if args.trace:
                (output / 'trace.json').write_text(json.dumps(adapter.trace(), indent=0))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:500]}'
        report['failure_state'] = modes(board)
    (output / 'start.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('words', 'words_after', 'adapter')})[:1000])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('shutdown', 'start'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--film', type=int, default=0)
    parser.add_argument('--stock-film', type=int)
    parser.add_argument('--media', type=Path)
    parser.add_argument('--adapter', choices=('boot', 'rec', 'none'), default='none')
    parser.add_argument('--trace', action='store_true')
    parser.add_argument('--menu-films', type=int, default=FILM_TOTAL)
    parser.add_argument('--interrupt', type=int, default=0)
    parser.add_argument('--keys', default='')
    parser.add_argument('--stock-keys', action='store_true', help='press --keys with no adapter')
    parser.add_argument('--dump', action='store_true')
    parser.add_argument('--regression', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    {'shutdown': shutdown, 'start': start}[args.mode](args)


if __name__ == '__main__':
    main()
