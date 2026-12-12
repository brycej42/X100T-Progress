# SPDX-License-Identifier: GPL-2.0-or-later
"""X100T layout adapter for native film choices, in emulated RAM only.

Separate from Jake's X70 menu ABI: X100T menu nodes are 44 bytes, its compatibility table
is 12 columns by 1 row, its availability rows are 9 words, and it has three bracket
conversion slots. Every site below was located on X100T and each word is checked against
stock before it changes. Tables are built from the running board's own stock tables.
"""
import json
import struct
import subprocess
from pathlib import Path

from . import film_assets
from .stock_image import ROOT

END = 0x7ffffffe
EXTRA_ROWS = None  # Optional planner of further menu rows, called with the menu and text index.
FIRST_FILM = 14
DATA = 0x510000
DATA_LIMIT = 0x600000
NODE_SIZE = 44
NODE_CHILDREN = 32
NODE_RECORDS = 36
RECORD_WORDS = 8
FILM_SETTING = 0x193
CONVERSION_SLOT = 0xb58bcc
CONVERSION_ROWS = 14
AVAILABILITY_WIDTH = 9
# Table family entries (pointer word) whose rows begin with the film value.
AVAILABILITY_ENTRIES = (0xab7684, 0xab7a5c, 0xab7a68, 0xab7a74)
KEYS = 0xa750d4
RULES = 0xa752a8
COLUMNS = 12
COMPATIBILITY_COLUMNS_SITE = 0x8a1e00
COMPATIBILITY_KEYS_SITE = 0x8a1e1c
COMPATIBILITY_RULES_SITE = 0x8a1e24
SENTINEL_COMPARE = 0x1088268
SENTINEL_CALLS = (0x1087100, 0x1088488)
SENTINEL = 0xe
TEXT_TABLE = 0x4c2230
TEXT_FIRST = 0xcca
TEXT_LAST = 0xd1d
TEXT_STRIDE = 66
METRICS = 0x130000
# Bitmap keys: the last stock key has its own 12-byte catalog, as on X70, at X100T's limit.
BITMAP_BASE = 0xff000000
BITMAP_LAST = 0xbf1
BITMAP_CATALOG = 0x4c3a80
BITMAP_RECORD = 12
ICON_KIND = 1
# Record fields, read from the running board's strings: 0-1 font glyph, 2 and 7 description,
# 3 and 6 name, 5 icon. Q rows hold only an icon, in field 0.
DESCRIPTION_FIELDS = (2, 7)
ICON_FIELD = 5
ICON_KEYS = {}   # Film value to picker icon key, for the status tile.
CARD_PLAN = {}
CARD_TABLES, CARD_TEXTS = 8, 8   # M66: seven picker labels (6 left the seventh unwritten) and RAW CONVERSION's
CARD_TABLE_WORDS = 5            # children, records, count, rows, flags (x100t_fx_recipes.c struct card_table; M66: flags)
KEYS_NOT_FILMS = 1              # flags bit 0: the table's keys are not film values (RAW CONVERSION's picker)
VALUE_FIELD, BADGE_FIELD = 0, 1
Q_ICON_FIELD = 0
RESOURCE_VARIANTS = 0x1c78d4c
RESOURCE_VARIANTS_WORD = 0xe52db004
CATALOG_TEXT = 0x1c790fc
CATALOG_TEXT_WORD = 0xe92d4818
# Nodes with setting 0x193 and film-shaped children, found by structure. Two are unnamed in
# the located symbols. Bracket pickers need their own conversion and stay stock here.
FILM_NODES = {0xa8d094: 'shooting menu', 0xa8675c: 'Fn', 0xa904ec: 'custom', 0xaa5698: 'Q'}
BRACKET_NODES = {0xa9d62c: ('bracket 1', 0x195, 0xb58bd4), 0xa9e054: ('bracket 2', 0x196, 0xb58bd8),
                 0xaa27f4: ('bracket 3', 0x197, 0xb58bdc)}
CATALOG_PLAN = ROOT / 'decomp/mods/lib/resources/catalog/hooks.json'
FACTS = ROOT / 'firmware/x100t/1.11/facts.json'
WORK = ROOT / '.tools/x100t-dev/reports/film-ui/thunks' / str(__import__('os').getpid())


def movw_immediate(word):
    return ((word >> 4) & 0xf000) | (word & 0xfff)


def with_immediate(word, value):
    return (word & 0xfff0f000) | ((value & 0xf000) << 4) | (value & 0xfff)


def pack(words):
    return struct.pack(f'<{len(words)}I', *words)


class FilmMenu:
    def __init__(self, board, films, assets=None):
        """films: [(native value, label)], consecutive from FIRST_FILM. assets: their Film records."""
        if [value for value, _ in films] != list(range(FIRST_FILM, FIRST_FILM + len(films))):
            raise ValueError('Added films must be consecutive from the first free native value')
        self.board, self.films = board, films
        self.assets = {film.value: film for film in assets or ()}
        self.order = film_assets.picker_order(assets) if assets else None
        self.hidden = {film.value for film in assets or () if not film.visible}
        self.icons = {}
        self.descriptions = {}
        self.card_tables, self.card_text, self.card_lines, self.description_owner = [], {}, {}, {}
        self.extra_bitmaps = []
        self.symbols = json.loads(FACTS.read_text())['facts']['mod_symbols']['value']['symbols']
        self.words, self.blocks, self.cursor = [], [], DATA

    def u32(self, address):
        return int.from_bytes(bytes(self.board.inspect_memory(address, 4)), 'little')

    def read(self, address, count):
        return list(struct.unpack(f'<{count}I', bytes(self.board.inspect_memory(address, count * 4))))

    def place(self, data):
        address = self.cursor
        self.blocks.append((address, bytes(data)))
        self.cursor = (address + len(data) + 7) & ~7
        if self.cursor > DATA_LIMIT:
            raise ValueError('Menu data exceeds its emulated region')
        return address

    def change(self, address, expected, new, label, guard=None):
        """Queue one word. guard=(address, word): the write also waits until that stock word is present, for a
        location whose stock value (often 0) cannot by itself show that its section has loaded."""
        self.words.append(dict(address=address, old=expected, new=new, label=label, guard=guard))

    def conversion(self):
        old = self.u32(CONVERSION_SLOT)
        rows = self.read(old, CONVERSION_ROWS * 4)
        if rows[0::4] != list(range(CONVERSION_ROWS)):
            raise ValueError('Conversion rows differ from the located layout')
        extra = [v for value, _ in self.films for v in (value, value - 3, value, END)]
        table = self.place(pack(rows + extra + [0xffff] * 4))
        self.change(CONVERSION_SLOT, old, table, 'film conversion slot')

    def bracket_conversion(self):
        for name, _, slot in BRACKET_NODES.values():
            old = self.u32(slot)
            rows = self.read(old, CONVERSION_ROWS * 4)
            if rows[0::4] != list(range(CONVERSION_ROWS)):
                raise ValueError(f'{name}: conversion rows differ')
            extra = [v for value, _ in self.films for v in (value, END, value, END)]
            self.change(slot, old, self.place(pack(rows + extra + [0xffff] * 4)), name + ' conversion slot')

    def availability(self):
        for entry in AVAILABILITY_ENTRIES:
            old = self.u32(entry)
            rows = []
            for index in range(14):
                row = self.read(old + index * AVAILABILITY_WIDTH * 4, AVAILABILITY_WIDTH)
                rows.append(row)
                if row[0] == END:
                    break
            if rows[-1][0] != END or [row[0] for row in rows[:-1]].count(13) != 1:
                raise ValueError('Availability rows differ from the located layout')
            flags = next(row[1:] for row in rows if row[0] == 13)
            body = rows[:-1] + [[value] + flags for value, _ in self.films] + rows[-1:]
            table = self.place(pack([v for row in body for v in row]))
            self.change(entry, old, table, f'availability table {entry:#x}')

    def compatibility(self):
        keys, rules = self.read(KEYS, COLUMNS), self.read(RULES, COLUMNS)
        if keys[:2] != [0, 0x24] or keys[-1] != 13:
            raise ValueError('Compatibility keys differ from the located layout')
        values = [value for value, _ in self.films]
        new_keys = self.place(pack(keys + values))
        new_rules = self.place(pack(rules + [rules[-1]] * len(values)))
        old = self.u32(COMPATIBILITY_COLUMNS_SITE)
        if old != 0xe3a0300c:
            raise ValueError('Compatibility column count instruction changed')
        self.change(COMPATIBILITY_COLUMNS_SITE, old, 0xe3a03000 | (COLUMNS + len(values)), 'compatibility columns')
        for site, table, register, stock in ((COMPATIBILITY_KEYS_SITE, new_keys, 2, KEYS),
                                             (COMPATIBILITY_RULES_SITE, new_rules, 3, RULES)):
            self.pointer(site, register, stock, table, 'compatibility table')

    def pointer(self, site, register, stock, table, label):
        low, high = self.read(site, 2)
        if (low & 0x0ff0f000 != 0x03000000 | register << 12 or high & 0x0ff0f000 != 0x03400000 | register << 12
                or movw_immediate(low) | movw_immediate(high) << 16 != stock):
            raise ValueError(f'{label}: pointer pair at {site:#x} differs')
        self.change(site, low, with_immediate(low, table & 0xffff), label)
        self.change(site + 4, high, with_immediate(high, table >> 16), label)

    def sentinel(self):
        limit = FIRST_FILM + len(self.films)
        word = self.u32(SENTINEL_COMPARE)
        if word != 0xe3560000 | SENTINEL:
            raise ValueError('Availability sentinel compare changed')
        self.change(SENTINEL_COMPARE, word, 0xe3560000 | limit, 'availability sentinel')
        for site in SENTINEL_CALLS:
            word = self.u32(site)
            if word != 0xe3a01000 | SENTINEL:
                raise ValueError('Availability sentinel argument changed')
            self.change(site, word, 0xe3a01000 | limit, 'availability sentinel call')

    def text_sites(self):
        plan = json.loads(CATALOG_PLAN.read_text())
        bounds, routines = [], set()
        for hook in plan['hooks']:
            if hook['kind'] == 'text_bound':
                bounds.append((self.symbols[hook['symbol']]['address'] + hook['offset'], hook.get('adjust', 0)))
            if hook['kind'] == 'text_pointer':
                routines.add(self.symbols[hook['symbol']]['address'])
        pointers = []
        for routine in sorted(routines):
            words = self.read(routine, 40)
            found = [routine + i * 4 for i in range(39)
                     if words[i] & 0xfff00000 == 0xe3000000 and words[i + 1] & 0xfff00000 == 0xe3400000
                     and movw_immediate(words[i]) | movw_immediate(words[i + 1]) << 16 == TEXT_TABLE]
            if len(found) != 1:
                raise ValueError(f'Text pointer not unique in {routine:#x}')
            pointers.append(found[0])
        return bounds, pointers

    def text(self, entries):
        """entries: [(label, metric role)], at consecutive IDs after stock."""
        bounds, pointers = self.text_sites()
        stock = bytes(self.board.inspect_memory(TEXT_TABLE, (TEXT_LAST - TEXT_FIRST + 1) * TEXT_STRIDE))
        data = bytearray(stock)
        for label, role in entries:
            # role: a stock text ID whose 10 metric bytes the entry takes, or (ID, x shift) to move the entry's own
            # metric x (the first halfword, read by 0x1c78a54 for halign 4), as right-aligned values need (M46).
            role, shift = role if isinstance(role, tuple) else (role, 0)
            glyphs = struct.pack(f'<{len(label)}H', *(0xe100 + ord(c) for c in label)).ljust(56, b'\0')
            metric = bytearray(self.board.inspect_memory(METRICS + role * 10, 10))
            struct.pack_into('<h', metric, 0, struct.unpack_from('<h', metric, 0)[0] + shift)
            data += glyphs + bytes(metric)
        table = self.place(data)
        self.text_base = table + len(stock)
        for site, adjust in bounds:
            word = self.u32(site)
            if word & 0xfff00fff != 0xe3000000 | (TEXT_LAST + adjust) & 0xfff or movw_immediate(word) != TEXT_LAST + adjust:
                raise ValueError(f'Text bound at {site:#x} differs')
            self.change(site, word, with_immediate(word, TEXT_LAST + adjust + len(entries)), 'text bound')
        for site in pointers:
            register = self.u32(site) >> 12 & 15
            self.pointer(site, register, TEXT_TABLE, table, 'text table')

    def add_bitmap(self, blob, size, kind=ICON_KIND):
        """Reserve a key after the film icons for one more vector icon. Kind is the catalog record's kind word:
        1 for film and row icons, 2 for stock's tab icons and their derivatives."""
        self.extra_bitmaps.append((blob, size, kind))
        return BITMAP_BASE + BITMAP_LAST + 2 * len(self.assets) + len(self.extra_bitmaps)

    def icon_ids(self):
        """Keys for each film's picker and Q icon, after the last stock key."""
        index = BITMAP_LAST + 1
        for value in self.assets:
            self.icons[value] = (BITMAP_BASE + index, BITMAP_BASE + index + 1)
            ICON_KEYS[value] = self.icons[value][0]
            index += 2

    def film_row(self, value, label, template, ids, entries):
        film = self.assets.get(value)
        row = []
        for field, word in enumerate(template):
            described = field in DESCRIPTION_FIELDS
            if not 0 < word < TEXT_FIRST:
                row.append(word)
            elif film and described and not film.lines:
                row.append(0)
            else:
                key = value, word
                if key not in ids:
                    ids[key] = TEXT_LAST + 1 + len(entries)
                    if film and film.slug.startswith('card-') and not described:
                        self.card_text.setdefault(value, []).append(ids[key])
                    entries.append(('' if film and described else label, word))
                    if film and described:
                        self.descriptions[ids[key]] = film.lines
                        self.description_owner[ids[key]] = value
                row.append(ids[key])
        if film and template[ICON_FIELD] >> 24 == 0xff:
            row[ICON_FIELD] = self.icons[value][0]
            # Stock's words 0 and 1 are one-glyph film symbols. Added films have no glyph, so their icon stands in.
            row[VALUE_FIELD] = row[BADGE_FIELD] = self.icons[value][0]
        if film and template[Q_ICON_FIELD] >> 24 == 0xff:
            row[Q_ICON_FIELD] = self.icons[value][1]
        return row

    def ordered(self, children, rows):
        """Stock and added rows in picker order. Rows carry their own native value."""
        pairs = list(zip(children, rows))
        if self.order is None:
            return pairs
        by_value = {pair[0][0]: pair for pair in pairs if pair[0][0] not in self.hidden}
        if sorted(by_value) != sorted(self.order):
            raise ValueError('Picker order does not cover every choice')
        return [by_value[value] for value in self.order]

    def pickers(self):
        """Extend children and records; returns text entries the records use."""
        entries, ids, shared = [], {}, {}
        self.icon_ids()
        nodes = [(node, name, FILM_SETTING) for node, name in FILM_NODES.items()]
        nodes += [(node, name, setting) for node, (name, setting, _) in BRACKET_NODES.items()]
        for node, name, setting in nodes:
            words = self.read(node, NODE_SIZE // 4)
            if words[2] != setting:
                raise ValueError(f'{name}: node setting differs')
            children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
            if (children_at, records_at) not in shared:
                children = []
                for index in range(32):
                    key, child = self.read(children_at + index * 8, 2)
                    if key == END:
                        break
                    children.append((key, child))
                count = len(children)
                if count != 11:
                    raise ValueError('Picker children differ from the 11 located films')
                rows = [self.read(records_at + index * RECORD_WORDS * 4, RECORD_WORDS) for index in range(count + 1)]
                if rows[-1] != [0xffffffff] * RECORD_WORDS:
                    raise ValueError('Picker records lack their terminator')
                added = [self.film_row(value, label, rows[0], ids, entries) for value, label in self.films]
                pairs = self.ordered(children + [(value, 0) for value, _ in self.films], rows[:-1] + added)
                cards = [row for (value, _), row in zip(self.films, added) if value >= film_assets.CARD_FIRST]
                # Room for the card rows a load publishes: the terminators move down as rows arrive.
                shared[children_at, records_at] = (
                    self.place(pack([v for (key, child), _ in pairs for v in (key, child)] + [END, 0] + [0, 0] * len(cards))),
                    self.place(pack([v for _, row in pairs for v in row] + rows[-1] + [0] * RECORD_WORDS * len(cards))))
                if cards:
                    self.card_tables.append((*shared[children_at, records_at], len(pairs), self.place(pack([v for row in cards for v in row]))))
            new_children, new_records = shared[children_at, records_at]
            self.change(node + NODE_CHILDREN, children_at, new_children, name + ' children')
            self.change(node + NODE_RECORDS, records_at, new_records, name + ' records')
        return entries

    def bitmap_sites(self):
        plan = json.loads(CATALOG_PLAN.read_text())
        bounds, pointers = [], []
        for hook in plan['hooks']:
            if hook['kind'] == 'bitmap_bound':
                bounds.append(self.symbols[hook['symbol']]['address'] + hook['offset'])
            if hook['kind'] == 'bitmap_pointer':
                pointers.append(self.symbols[hook['symbol']]['address'] + hook['offset'])
        return bounds, pointers

    def bitmaps(self):
        """Keep the last stock record, then append each film's original vector blobs."""
        bounds, pointers = self.bitmap_sites()
        data = bytearray(self.board.inspect_memory(BITMAP_CATALOG, BITMAP_RECORD))
        for film in self.assets.values():
            for blob, (width, height) in ((film.picker, film_assets.PICKER), (film.q, film_assets.Q)):
                if blob[:4] != b'GVFF' or blob[8:12] != bytes.fromhex('02000100'):
                    raise ValueError(f'{film.slug}: icon is not a known vector resource')
                data += struct.pack('<HHII', width, height, ICON_KIND, self.place(blob))
        for blob, (width, height), kind in self.extra_bitmaps:
            if blob[:4] != b'GVFF' or blob[8:12] != bytes.fromhex('02000100'):
                raise ValueError('Row icon is not a known vector resource')
            data += struct.pack('<HHII', width, height, kind, self.place(blob))
        table = self.place(data)
        limit = BITMAP_LAST + 2 * len(self.assets) + len(self.extra_bitmaps)
        for site in bounds:
            word = self.u32(site)
            if word & 0x0ff00000 != 0x03000000 or movw_immediate(word) != BITMAP_LAST:
                raise ValueError(f'Bitmap bound at {site:#x} differs')
            self.change(site, word, with_immediate(word, limit), 'bitmap bound')
        for site in pointers:
            self.pointer(site, self.u32(site) >> 12 & 15, BITMAP_CATALOG, table, 'bitmap catalog')

    def description_data(self):
        """UTF-16 lines in Fuji's 0xe100 encoding, with one pointer table per description."""
        tables = {}
        for ident, lines in self.descriptions.items():
            pointers = [self.place(struct.pack(f'<{len(line) + 1}H', *(0xe100 + ord(c) for c in line), 0)) for line in lines]
            if self.description_owner.get(ident, 0) >= film_assets.CARD_FIRST:
                self.card_lines[self.description_owner[ident]] = pointers
            tables[ident] = self.place(pack(pointers)), len(lines)
        return tables

    def assemble(self, lines, defines):
        from .film_processing_mod import LLVM
        WORK.mkdir(parents=True, exist_ok=True)
        address = self.cursor
        (WORK / 'text.S').write_text('.syntax unified\n.arm\n.text\n' + '\n'.join(lines) + '\n')
        (WORK / 'text.ld').write_text(f'SECTIONS {{ . = {address:#x}; .text : {{ *(.text) }} }}\n')
        run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
        run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-c', WORK / 'text.S', '-o', WORK / 'text.o')
        run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'text.ld',
            *[f'--defsym={key}={value:#x}' for key, value in defines.items()], '-o', WORK / 'text.elf', WORK / 'text.o')
        run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'text.elf', WORK / 'text.bin')
        symbols = {}
        for line in run(LLVM / 'llvm-nm.exe', WORK / 'text.elf').stdout.splitlines():
            fields = line.split()
            if len(fields) == 3:
                symbols[fields[2]] = int(fields[0], 16)
        return address, (WORK / 'text.bin').read_bytes(), symbols

    def description_hooks(self):
        """Only description IDs take these branches. Every other ID replays the stock word."""
        tables = self.description_data()
        variants, lines = ['variants_thunk:'], ['lines_thunk:']
        for ident, (table, count) in tables.items():
            variants += [f'movw ip, #{ident}', 'cmp r0, ip', f'moveq r0, #{count}', 'bxeq lr']
            lines += [f'movw ip, #{ident}', 'cmp r0, ip', f'beq line_{ident}']
        variants += [f'.word {RESOURCE_VARIANTS_WORD:#x}', 'b variants_back']
        lines += [f'.word {CATALOG_TEXT_WORD:#x}', 'b lines_back']
        for ident, (table, count) in tables.items():
            lines += [f'line_{ident}:', f'cmp r1, #{count}', 'movhs r0, #0', 'bxhs lr',
                      f'movw ip, #{table & 0xffff}', f'movt ip, #{table >> 16}', 'ldr r0, [ip, r1, lsl #2]', 'bx lr']
        address, code, symbols = self.assemble(variants + lines, dict(variants_back=RESOURCE_VARIANTS + 4, lines_back=CATALOG_TEXT + 4))
        if self.place(code) != address:
            raise ValueError('Description thunks moved after assembly')
        for entry, stock, thunk in ((RESOURCE_VARIANTS, RESOURCE_VARIANTS_WORD, 'variants_thunk'),
                                    (CATALOG_TEXT, CATALOG_TEXT_WORD, 'lines_thunk')):
            if self.u32(entry) != stock:
                raise ValueError(f'Description entry at {entry:#x} differs')
            delta = symbols[thunk] - (entry + 8)
            self.change(entry, stock, 0xea000000 | ((delta >> 2) & 0xffffff), 'description branch')

    def plan_core(self):
        """Everything held in the first unit, plus the sentinel words in the second."""
        self.conversion()
        self.bracket_conversion()
        self.availability()
        self.compatibility()
        self.entries = self.pickers()
        if EXTRA_ROWS:
            self.entries += EXTRA_ROWS(self, len(self.entries))
        return self

    def plan_sentinel(self):
        self.sentinel()
        return self

    def plan_text(self):
        self.text(self.entries)
        if self.assets:
            self.bitmaps()
            self.description_hooks()
        CARD_PLAN['menu'] = self
        return self

    def card_plan(self):
        """The words the settings code needs to publish a card film: picker tables, then each slot's text and lines."""
        if len(self.card_tables) > CARD_TABLES:
            raise ValueError('more card picker tables than the settings code holds')
        words = [len(self.card_tables)]
        # (children, records, count, rows, flags); M66: flags bit 0 marks a table whose keys are not film values
        for row in self.card_tables + [(0, 0, 0, 0, 0)] * (CARD_TABLES - len(self.card_tables)):
            words += (list(row) + [0])[:CARD_TABLE_WORDS]
        for index in range(film_assets.CARD_COUNT):
            value = film_assets.CARD_FIRST + index
            if len(self.card_text.get(value, [])) > CARD_TEXTS:
                raise ValueError('a card film has more labels than the settings code writes: %d %r' % (value, self.card_text[value]))
            text = [self.text_base + (ident - TEXT_LAST - 1) * TEXT_STRIDE for ident in self.card_text.get(value, [])]
            lines = self.card_lines.get(value, [])
            words += (text + [0] * CARD_TEXTS)[:CARD_TEXTS] + (lines + [0] * 3)[:3] + [self.icons[value][0]]
        return pack(words)

    def plan(self):
        return self.plan_core().plan_sentinel().plan_text()

    def take(self):
        """Blocks written now and words handed to the caller, for staged boot install."""
        for address, data in self.blocks:
            if any(bytes(self.board.inspect_memory(address, len(data)))):
                raise ValueError('Menu data region is not empty')
            self.board.write_memory(address, data)
        self.blocks, words, self.words = [], self.words, []
        return words

    def install(self):
        for row in self.words:
            if self.u32(row['address']) != row['old']:
                raise ValueError(f"{row['label']}: {row['address']:#x} differs from stock")
            if row.get('guard') and self.u32(row['guard'][0]) != row['guard'][1]:
                raise ValueError(f"{row['label']}: guard {row['guard'][0]:#x} differs from stock")
        for address, data in self.blocks:
            if any(bytes(self.board.inspect_memory(address, len(data)))):
                raise ValueError('Menu data region is not empty')
            self.board.write_memory(address, data)
        for row in self.words:
            self.board.write_memory(row['address'], struct.pack('<I', row['new']))
        return [dict(address=hex(row['address']), old=hex(row['old']), new=hex(row['new']), label=row['label'])
                for row in self.words]
