# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: find X100T counterparts of the X70 routines that the X70 aspect-ratio mod (the private upstream repository decomp/mods/aspect-ratio,
lib/shaped-capture, read only) hooks or relies on. Reverse direction of reports/m71_tools/match.py: an X70 routine's
masked signature (same masking) is searched in the verified X100T 1.11 image at several prefix lengths. X70 names and
addresses come from the private upstream repository decomp/app/symbols/*.txt. A hit is a candidate only; installation needs byte, caller and
runtime evidence (X100T_M75_CROP_ARCHITECTURE.md). Read only.

    python reports/m75_tools/match_geometry.py OUT.json"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m71_tools import match as m71  # noqa: E402

X70_ROUTINES = {
    'image_setup_descriptors': 0x01ccdd50,
    'stream_initialize_image': 0x01ccf310,
    'record_prepare_capture_output': 0x0116bcfc,
    'capture_build_metadata_blocks': 0x011c95c0,
    'image_warp_build_parameters': 0x0097b170,
    'record_current_resize_planes': 0x01181350,
    'record_compression_state': 0x01551228,
    'record_compute_capture_window': 0x011616f4,
    'metadata_get_quality': 0x01cd6c38,
    'metadata_find_quality_profile_index': 0x01cd66fc,
    'record_prepare_capture_compression': 0x0116d194,
    'record_prepare_direct_capture_compression': 0x0116d7ec,
    'playback_prepare_image_warp': 0x01d1d07c,
    'exif_select_ifd_table': 0x01cccdb0,
    'exif_ifd_table_count': 0x01ccce64,
    # Track D: the X70 framing library's drawing contract (the private upstream repository decomp/mods/lib/framing/display.c)
    'overlay_draw_canvas_packet': 0x019cb9bc,
    'update_descriptor_pair_01a3f894': 0x01a3f894,
    'update_descriptor_pair_01a40d58': 0x01a40d58,
    'update_descriptor_pair_01a4221c': 0x01a4221c,
    'overlay_set_dimensions': 0x019cc4a0,
    'display_apply_scale_layout': 0x00968358,
    's53c_apply_display_buffers': 0x0120a3f8,
}
LENGTHS = (6, 8, 12, 16)


def word_at(regions, address):
    for base, words in regions:
        if base <= address < base + 4 * len(words):
            return words[(address - base) // 4]
    raise KeyError(hex(address))


def main(out):
    img, xt = m71.x100t_words()
    x70, syms = m71.x70_image()
    rows = []
    for name, address in X70_ROUTINES.items():
        row = dict(name=name, x70=hex(address), symbol=syms.get(address))
        try:
            words = [word_at(x70, address + 4 * k) for k in range(max(LENGTHS))]
        except KeyError:
            row['error'] = 'not in the X70 loadable segments'
            rows.append(row); print(row); continue
        for n in LENGTHS:
            sig = m71.signature(words[:n])
            row['x70_self_%d' % n] = [hex(a) for a in m71.search(sig, x70)]
            row['x100t_%d' % n] = [hex(a) for a in m71.search(sig, xt)][:12]
        rows.append(row)
        print({k: v for k, v in row.items() if k.startswith(('name', 'x100t_'))})
    Path(out).write_text(json.dumps(dict(lengths=LENGTHS, routines=rows), indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
