# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 3 regression of the recipe/card-film workflow on the fixed mod: M37's exchange runs with the same arguments
(the M34 exchange card; recall C3 = hidden card film 202; shot; power-off; restart from the saved media).
Emulator only; no camera."""
import sys

sys.path.insert(0, 'src')
from x100t_dev.custom_run import OUT, run  # noqa: E402

RECALL = 'SLOTS OPEN LEFT ROW2 RIGHT ROW15 EXE_M ROW2 EXE_M EXIT WAIT1 SLOTS OPEN FILMROW EXE_M WAIT1 SHOW STATE DISP_B EXIT'
RESTART = 'SLOTS OPEN FILMROW EXE_M WAIT1 SHOW STATE DISP_B EXIT'


def main():
    print(run('m38-exchange-c3', '--media', OUT / 'build7', '--recipe-card', 'reports/m34-prov/cards/from-exchange.json',
              '--drive', RECALL, '--halt', '--save-media', '--lamps'), flush=True)
    print(run('m38-exchange-restart', '--media', OUT / 'm38-exchange-c3', '--drive', RESTART, '--lamps'), flush=True)


if __name__ == '__main__':
    main()
