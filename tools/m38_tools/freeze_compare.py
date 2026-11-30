# SPDX-License-Identifier: GPL-2.0-or-later
"""M38: compare two freeze snapshots, separating files written into the run's own output directory (generated outputs)
from input mutations (any other difference). Offline."""
import json
import sys
from pathlib import Path


def main(out_dir):
    out = Path(out_dir)
    a = json.loads((out / 'freeze-before.json').read_text())
    b = json.loads((out / 'freeze-after.json').read_text())
    prefix = out.as_posix().rstrip('/') + '/'
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    generated = [k for k in diff if k.startswith(prefix)]
    inputs = [k for k in diff if not k.startswith(prefix)]
    na = len([k for k in a if not k.startswith(prefix)])
    nb = len([k for k in b if not k.startswith(prefix)])
    print('raw: before %d after %d differences %d' % (len(a), len(b), len(diff)))
    print('generated outputs (run output directory %s): %d %s' % (prefix, len(generated), ', '.join(k[len(prefix):] for k in generated)))
    print('inputs (everything else): before %d after %d input mutations %d %s' % (na, nb, len(inputs), ' '.join(inputs)))


if __name__ == '__main__':
    main(sys.argv[1])
