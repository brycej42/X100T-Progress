# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (copied from M83's reports/m83_tools/interworking_audit.py for X100T_M84_THUMB_DEFAULT.md; M83 Track A,
X100T_M83_THUMB2_QUALIFICATION.md section 3): M82's interworking audit (direct branches, thunks,
function words, installer reach), then the M83 additions on the same linked image:

 5. conditional calls: an ARM bl<cond> to a Thumb function cannot become blx (ARM blx #imm is unconditional), and a
    Thumb bl inside an IT block to an ARM function must be the block's last instruction (lld's blx); both listed
 6. indirect transfers in Thumb code: bx/blx rN and ldr/ldm/pop to pc interwork; mov/add pc in Thumb state do not
 7. stack alignment: at every call, the bytes pushed or reserved since entry (push/pop, sub/add sp, in program
    order) are a multiple of 8 (AAPCS); ARM and Thumb functions alike
 8. register preservation: each Thumb function's push list against its pop lists (callee-saved r4-r11, lr/pc)
 9. VFP/NEON: no floating-point instruction anywhere in the Thumb objects (soft float, no FPU context in callers)
10. relocations: every relocation type in each Thumb object, counted; R_ARM_THM_* to untyped absolutes refused by the
    build (arm_call_targets) and any other type outside the expected set flagged
11. entry state: the X100T_ARM_ENTRY functions in the sources, each linked ARM; every installer symbol ARM
12. assembly entries: every call from the image's ARM assembly (.S) to a Thumb function, listed; each is a crossing
    edge of section 1, which requires blx or an interworking thunk

    X100T_THUMB="files" python reports/m84_tools/interworking_audit.py NAME     (writes reports/m84-prov/interworking/NAME.json)"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m82_tools import interworking_audit as m82  # noqa: E402

S = m82.S
EXPECTED_RELOCS = {'R_ARM_ABS32', 'R_ARM_THM_CALL', 'R_ARM_THM_JUMP24', 'R_ARM_THM_MOVW_ABS_NC', 'R_ARM_THM_MOVT_ABS',
                   'R_ARM_REL32', 'R_ARM_THM_JUMP11', 'R_ARM_THM_JUMP8', 'R_ARM_THM_JUMP19', 'R_ARM_PREL31',
                   'R_ARM_NONE', 'R_ARM_V4BX', 'R_ARM_THM_PC8', 'R_ARM_THM_PC12', 'R_ARM_THM_ALU_PREL_11_0'}
VFP = re.compile(r'^(v[a-z]+|fmrx|fmxr|vmrs|vmsr)(\.|\s|$)')


def functions(dis):
    """(address, name) -> [(addr, raw, op, operands)] in disassembly order. Keyed by address: static functions in
    different files share names (make_path, save_done)."""
    out, current = defaultdict(list), None
    for line in dis.splitlines():
        m = re.match(r'^([0-9a-f]{8}) <(.+)>:$', line)
        if m:
            current = (int(m.group(1), 16), m.group(2))
            continue
        m = re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}(\S+)\s*(.*)$', line)
        if m and current:
            out[current].append((int(m.group(1), 16), m.group(2), m.group(3), m.group(4).split(';')[0].strip()))
    return out


def is_thumb(raw):
    g = raw.split()
    return bool(g) and all(len(x) == 4 for x in g)


def reglist(text):
    m = re.search(r'\{([^}]*)\}', text)
    regs = set()
    for part in (m.group(1).split(',') if m else []):
        part = part.strip()
        if '-' in part:
            a, b = (int(x.strip()[1:]) for x in part.split('-'))
            regs |= {f'r{i}' for i in range(a, b + 1)}
        elif part:
            regs.add(part)
    return regs


def main(name):
    out = PROV / 'interworking' / f'{name}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    m82.main(out)                                        # builds the image (S.build) and writes sections 1-4
    base = json.loads(out.read_text())
    elf = S.WORK / 'fx.elf'
    funcs = {}
    for f in (line.split() for line in m82.tool('llvm-readelf.exe', '--symbols', '--wide', elf).splitlines()):
        if len(f) >= 8 and f[3] == 'FUNC':
            funcs[f[7]] = (int(f[1], 16) & ~1, bool(int(f[1], 16) & 1))
    by_addr = {a: (n, t) for n, (a, t) in funcs.items()}
    dis = m82.tool('llvm-objdump.exe', '-d', '--triple=armv7r-none-eabi', '--mcpu=cortex-r4', elf)
    body = functions(dis)
    cond = 'eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|hs|lo'
    conditional, it_calls, indirect, non_interworking, align, preserve, vfp = [], [], Counter(), [], [], [], []
    leaf = 0
    for (_, fn), rows in body.items():
        thumb_fn = any(is_thumb(r[1]) for r in rows[:2])
        it_left = 0
        pushed, frame = None, 0
        calls = False
        depth, misaligned_at = 0, []      # bytes below the entry SP, tracked through push/pop/sub/add sp to each call
        for addr, raw, op, ops in rows:
            base_op = op.split('.')[0]
            target = re.search(r'0x([0-9a-f]+)', ops)
            dst = by_addr.get(int(target.group(1), 16) & ~1) if target else None
            # 5: conditional calls
            if re.fullmatch(rf'bl({cond})', base_op) and dst and dst[1] != thumb_fn:
                conditional.append(dict(at=hex(addr), function=fn, op=op, target=dst[0]))
            if base_op == 'it' or re.fullmatch(r'i[t]{1,3}|it[te]{1,3}', base_op):
                it_left = len(base_op) - 1
                continue
            if it_left:
                it_left -= 1
                if base_op in ('bl', 'blx') and dst and dst[1] != thumb_fn:
                    it_calls.append(dict(at=hex(addr), function=fn, op=op, target=dst[0], last=it_left == 0,
                                         ok=it_left == 0 and base_op == 'blx'))
            # 6: indirect transfers
            if thumb_fn:
                if base_op in ('bx', 'blx') and re.match(r'^(r\d+|lr|ip|r12)$', ops):
                    indirect[base_op + ' reg'] += 1
                elif base_op in ('ldr', 'pop', 'ldm', 'ldmia') and re.search(r'\bpc\b', ops.split(',')[0] + ops):
                    indirect[base_op + ' pc'] += 1
                elif base_op in ('mov', 'add', 'movs', 'adds') and re.match(r'^pc\b', ops):
                    non_interworking.append(dict(at=hex(addr), function=fn, op=op, operands=ops))
            # 7/8: frame
            if base_op in ('push', 'stmdb', 'stmfd') and ('sp!' in ops or base_op == 'push') and not frame:
                pushed = (pushed or set()) | reglist(ops)     # Thumb prologues may push twice (r4-r7,lr; r8-r11)
            elif pushed is not None and frame == 0 and base_op == 'sub' and re.match(r'^sp,\s*(sp,\s*)?#', ops):
                m = re.search(r'#(0x[0-9a-f]+|\d+)', ops)
                frame = int(m.group(1), 0) if m else 0
            if base_op in ('push', 'stmdb', 'stmfd') and ('sp!' in ops or base_op == 'push'):
                depth += 4 * len(reglist(ops))
            elif base_op in ('pop', 'ldm', 'ldmia') and ('sp!' in ops or base_op == 'pop'):
                depth -= 4 * len(reglist(ops))
            elif base_op in ('sub', 'add') and re.match(r'^sp,\s*(sp,\s*)?#', ops):
                amount = int(re.search(r'#(0x[0-9a-f]+|\d+)', ops).group(1), 0)
                depth += amount if base_op == 'sub' else -amount
            if base_op in ('bl', 'blx'):
                calls = True
                if depth % 8:
                    misaligned_at.append(dict(at=hex(addr), depth=depth))
            if thumb_fn and pushed is not None and base_op in ('pop', 'ldmia', 'ldm') and ('sp!' in ops or base_op == 'pop'):
                popped = reglist(ops)
                # pop {.., pc} returns; pop {.., lr} then bx/b; argument registers pushed for varargs are dropped by
                # add sp. Callee-saved registers popped must be exactly the callee-saved registers pushed.
                saved = lambda regs: {r for r in regs if r in ('r4', 'r5', 'r6', 'r7', 'r8', 'r9', 'r10', 'r11')}
                ret_ok = ('pc' in popped or 'lr' in popped) == ('lr' in pushed) or 'lr' not in pushed
                if saved(popped) != saved(pushed) or not ret_ok:
                    preserve.append(dict(function=fn, at=hex(addr), pushed=sorted(pushed), popped=sorted(popped)))
            # 9: VFP
            if thumb_fn and VFP.match(op) and not op.startswith(('vpush', 'vpop')) or (thumb_fn and op in ('vpush', 'vpop')):
                vfp.append(dict(function=fn, at=hex(addr), op=op))
        if not calls:
            leaf += 1
            continue
        if misaligned_at:
            align.append(dict(function=fn, state='thumb' if thumb_fn else 'arm', calls=misaligned_at[:5]))
    # 11: entry state
    marked = []
    for src in sorted((DEV / 'mod').glob('*.c')):
        marked += [(src.name, m.group(1)) for m in
                   re.finditer(r'X100T_ARM_ENTRY\s+(?:__attribute__\(\(\w+\)\)\s+)?[^(]*?\b([A-Za-z_][A-Za-z0-9_]*)\s*\(',
                               src.read_text())]
    # 10: relocations of the Thumb objects
    relocs, reloc_bad = {}, []
    for obj in sorted(S.WORK.glob('*.o')):
        if not any(obj.name.endswith('-' + f + '.o') for f in S.THUMB):
            continue
        kinds = Counter()
        for line in m82.tool('llvm-readelf.exe', '--relocs', '--wide', obj).splitlines():
            f = line.split()
            if len(f) >= 3 and f[2].startswith('R_ARM_'):
                kinds[f[2]] += 1
        relocs[obj.name] = dict(kinds)
        # R_ARM_CALL/JUMP24 in a Thumb object come from its ARM-state functions (X100T_ARM_ENTRY); section 1 checks
        # each resulting branch
        arm_here = any(obj.name.endswith('-' + f + '.o') for f, _ in marked)
        reloc_bad += [dict(object=obj.name, kind=k) for k in kinds if k not in EXPECTED_RELOCS and
                      not (arm_here and k in ('R_ARM_CALL', 'R_ARM_JUMP24'))]
    entry_rows = [dict(file=f, function=n, linked=('thumb' if funcs.get(n, (0, None))[1] else 'arm') if n in funcs else 'absent')
                  for f, n in marked]
    # 12: assembly entries (ARM .S objects) reaching Thumb code directly
    asm_reach = []
    for obj in sorted(S.WORK.glob('*.o')):
        if not obj.name.endswith('.S.o') and not obj.name.endswith('-row.S.o'):
            continue
        for line in m82.tool('llvm-readelf.exe', '--relocs', '--wide', obj).splitlines():
            f = line.split()
            if len(f) >= 5 and f[2] in ('R_ARM_CALL', 'R_ARM_JUMP24') and funcs.get(f[4], (0, False))[1]:
                asm_reach.append(dict(object=obj.name, target=f[4], kind=f[2]))
    thumb_count = sum(1 for _, t in funcs.values() if t)
    extended = dict(
        thumb_functions=thumb_count, arm_functions=len(funcs) - thumb_count,
        conditional_cross_calls=conditional, it_block_cross_calls=it_calls,
        thumb_indirect=dict(indirect), thumb_non_interworking_pc_writes=non_interworking,
        stack_misaligned=align, non_leaf=len(body) - leaf, leaf=leaf,
        register_mismatch=preserve, thumb_vfp=vfp,
        thumb_relocations=relocs, unexpected_relocations=reloc_bad,
        arm_entry=entry_rows, arm_entry_count=len(entry_rows),
        arm_entry_not_arm=[r for r in entry_rows if r['linked'] != 'arm'],
        assembly_to_thumb=asm_reach)
    defects = (len(conditional) + sum(1 for r in it_calls if not r['ok']) + len(non_interworking) + len(align) +
               len(preserve) + len(vfp) + len(reloc_bad) + len(extended['arm_entry_not_arm']) +
               len(base['defects']) + len(base['function_word_defects']) + len(base['installer_thumb']) +
               len(base['film_menu_thumb']))
    base['m83'] = extended
    base['m83_defects'] = defects
    out.write_bytes(json.dumps(base, indent=1).encode())
    print({k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in extended.items()}, 'defects', defects)


if __name__ == '__main__':
    main(sys.argv[1])
