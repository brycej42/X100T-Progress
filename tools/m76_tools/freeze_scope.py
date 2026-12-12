# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: restrict a freeze comparison to M75's input scope. M76's freeze (freeze.py) hashed all of reports/, including
the test build directories (host harness executables, film-ui thunks, grain-arm objects) that tests rebuild on every
run; M75's freeze hashed only top-level files, mod/, records/, src/, tests/ and, under reports/, the m*-prov and
m*_tools directories and custom-run. This prints the M38-form comparison over that scope and lists the out-of-scope
differences separately. The broad comparison stays in freeze-compare.txt.

    python reports/m76_tools/freeze_scope.py reports/m76-prov/final"""
import json
import re
import sys
from pathlib import Path

IN_SCOPE = re.compile(r'^(?:[^/]+|(?:mod|records|src|tests)/.*|reports/(?:m\d+-prov|m\d+_tools|custom-run)/.*)$')


def main(out_dir):
    out = Path(out_dir)
    a = json.loads((out / 'freeze-before.json').read_text())
    b = json.loads((out / 'freeze-after.json').read_text())
    prefix = out.as_posix().rstrip('/') + '/'
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k) and not k.startswith(prefix))
    scoped = [k for k in diff if IN_SCOPE.match(k)]
    outside = [k for k in diff if not IN_SCOPE.match(k)]
    na = len([k for k in a if IN_SCOPE.match(k) and not k.startswith(prefix)])
    nb = len([k for k in b if IN_SCOPE.match(k) and not k.startswith(prefix)])
    print('M75 scope: inputs before %d after %d input mutations %d %s' % (na, nb, len(scoped), ' '.join(scoped)))
    print('outside M75 scope (test build outputs): %d %s' % (len(outside), ' '.join(outside)))


if __name__ == '__main__':
    main(sys.argv[1])
