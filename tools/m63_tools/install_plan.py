# SPDX-License-Identifier: GPL-2.0-or-later
"""M63: record the approved installer's complete install plan for the experimental loader.

Runs the unchanged approved path (`still_effects` with `--native --media reports/custom-run/build7`): start_board,
power_cycle.boot_install, 150 M instructions, still_effects.install. Nothing here changes what the installer does: a
proxy board forwards every call to the approved board and records

- boot phase: the region and adapter writes made at the first unit, every planned word row exactly as FilmMenu
  planned it (address, stock word, new word, guard), and every hook (site and absolute target), each tagged with
  the stage that released it (core, sentinel, text);
- install phase: every read the installer verified (address, length, bytes) and every write (address, bytes), in
  order, with the bytes that were present before the write.

Byte payloads go to plan.bin (offset, length referenced from plan.json); plan.json holds no payload over 128 bytes.
The experimental loader (experimental/m63_loader) replays the plan only after verifying each recorded read against
its own guest memory. Run through the canonical launcher:

    python -m x100t_dev.launch --log reports/launch-log -- reports/m63_tools/install_plan.py OUT_DIR"""
import hashlib
import json
import sys
from pathlib import Path

from x100t_dev import film_assets, fx_menu, film_menu, power_cycle, still_effects
from x100t_dev import emulator_identity


class Blob:
    def __init__(self):
        self.data = bytearray()

    def put(self, payload):
        payload = bytes(payload)
        at = len(self.data)
        self.data += payload
        return [at, len(payload)]


class Recorder:
    """Forwards to the approved board; records reads and writes of the current phase."""

    def __init__(self, board, blob):
        self._board, self._blob = board, blob
        self.phase, self.events = 'boot', []

    def __getattr__(self, name):
        return getattr(self._board, name)

    def inspect_memory(self, address, size):
        data = bytes(self._board.inspect_memory(address, size))
        if self.phase == 'install':
            self.events.append(dict(op='read', address=address, blob=self._blob.put(data)))
        return data

    def write_memory(self, address, payload):
        payload = bytes(payload)
        before = bytes(self._board.inspect_memory(address, len(payload)))
        self._board.write_memory(address, payload)
        self.events.append(dict(op='write', phase=self.phase, address=address, instructions=self._board.instructions,
                                before=self._blob.put(before), data=self._blob.put(payload)))


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=False)
    args = still_effects.make_parser().parse_args(['--output', str(out / 'run'), '--media', 'reports/custom-run/build7',
                                                   '--native'])
    args.output.mkdir(parents=True)
    source = args.media
    rec = power_cycle.start_board((source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text(), args.output,
                                  still_effects.card_for(args), scale=1.0, scene=None)
    blob = Blob()
    proxy = Recorder(rec.board, blob)
    rec.board = proxy
    rows = []
    current = {'stage': 'core'}
    original_take = film_menu.FilmMenu.take
    originals = {name: getattr(film_menu.FilmMenu, name) for name in ('plan_sentinel', 'plan_text')}

    def staged(name):
        def plan(self, *a, **k):
            current['stage'] = name[5:]
            return originals[name](self, *a, **k)
        return plan
    for name in originals:
        setattr(film_menu.FilmMenu, name, staged(name))

    def take(self):
        taken = original_take(self)
        stage = current['stage']
        for row in taken:
            rows.append(dict(stage=stage, address=row['address'], old=row['old'], new=row['new'], label=row['label'],
                             guard=list(row['guard']) if row.get('guard') else None))
        return taken
    film_menu.FilmMenu.take = take
    film_menu.EXTRA_ROWS = fx_menu.plan
    manifest = json.loads((still_effects.BUILD / 'manifest.json').read_text())
    report = {}
    power_cycle.boot_install(rec, manifest, still_effects.BUILD, power_cycle.film_list(10 + film_assets.CARD_COUNT), report)
    film_menu.FilmMenu.take = original_take
    for name, fn in originals.items():
        setattr(film_menu.FilmMenu, name, fn)
    names = {k: int(v, 0) for k, v in manifest['symbols'].items()}
    hooks = [dict(name=name, site=site, target=names[target]) for name, site, target in power_cycle.sites()]
    proxy.run(150_000_000)
    proxy.phase = 'install'
    settings = still_effects.settings_for(args)
    code_bytes, symbols = still_effects.install(proxy, settings)
    proxy.phase = 'after'
    plan = dict(
        schema=1,
        source='approved still_effects --native --media reports/custom-run/build7 (default effect settings)',
        emulator=emulator_identity.identity(),
        build_manifest_sha256=hashlib.sha256((still_effects.BUILD / 'manifest.json').read_bytes()).hexdigest(),
        region=dict(address=power_cycle.REGION, sha256=manifest['region_sha256']),
        constants=dict(conversion_slot=film_menu.CONVERSION_SLOT, sentinel_compare=film_menu.SENTINEL_COMPARE,
                       text_routine=power_cycle.TEXT_ROUTINE, text_table=power_cycle.TEXT_TABLE,
                       boot_poll=power_cycle.BOOT_POLL, install_after=150_000_000),
        boot_stages=report.get('boot_stages'), boot_placed=len(report.get('boot_placed', [])),
        rows=rows, hooks=hooks, code_bytes=code_bytes, settings={k: v for k, v in settings.items() if k != 'words'},
        symbols={k: v for k, v in symbols.items() if k.startswith('x100t_')},
        events=proxy.events,
    )
    (out / 'plan.bin').write_bytes(bytes(blob.data))
    plan['blob_sha256'] = hashlib.sha256(bytes(blob.data)).hexdigest()
    (out / 'plan.json').write_text(json.dumps(plan, indent=1))
    counts = {}
    for e in proxy.events:
        key = e['op'] + ':' + e.get('phase', 'install')
        counts[key] = counts.get(key, 0) + 1
    print(json.dumps(dict(rows=len(rows), hooks=len(hooks), code_bytes=code_bytes, events=counts,
                          blob=len(blob.data), stages=report.get('boot_stages'))))


if __name__ == '__main__':
    main()
