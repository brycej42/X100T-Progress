# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: the approved key driver's own calibration witness. Prints the document's cfgdata_location fact and, at REC and
after 150 M instructions, adc_input's full result (calibration read addresses and bytes) for the ADC keys.
Read-only probe. Usage: python reports/m62_tools/cfg_witness.py OUT_DIR"""
import json
import sys
from pathlib import Path

sys.path.insert(0, 'src')
sys.path.insert(0, '../..')
from tools.bringup.physical_keys import adc_input  # noqa: E402
from x100t_dev import power_cycle, two_boot  # noqa: E402
from x100t_dev.film_processing_run import CARD, NAND  # noqa: E402

KEYS = ('EXE_M', 'DISP_B', 'K_Q', 'UP', 'DOWN', 'LEFT', 'RIGHT')


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True)
    rec = power_cycle.start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, out, CARD.read_bytes(), scale=1.0)
    b = rec.board
    result = dict(location=rec.document['facts'].get('cfgdata_location'), firmware_id=rec.document.get('firmware_id'))
    print(json.dumps(result), flush=True)
    for label, run in (('rec', 0), ('rec+150M', 150_000_000)):
        b.run(run) if run else None
        rows = {}
        for key in KEYS:
            try:
                rows[key] = adc_input(rec.document, b.read_memory, key)
            except Exception as e:
                rows[key] = f'{type(e).__name__}: {e}'
        result[label] = dict(instructions=b.instructions, keys=rows)
        print(json.dumps({label: result[label]}, default=str), flush=True)
    (out / 'witness.json').write_text(json.dumps(result, indent=1, default=str))


if __name__ == '__main__':
    main()
