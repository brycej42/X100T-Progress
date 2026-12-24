# SPDX-License-Identifier: GPL-2.0-or-later
"""Taylor's grain and Color Chrome as emulated ARM at the stock JPEG seam, CPU0 only. Emulated RAM only.

Stock calls the passes and stock encodes the result. The host only sets test values and reads results.
These are study settings: nothing here is a menu, a saved setting or a release path. The code sits in
scratch space above the film adapter's data, checked empty at install. That is not a claim of safety.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess

import numpy as np
from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import memory_layout
from . import chart_route, film_assets, film_menu, fx_menu, shooting_menu, test_chart, two_boot
from . import emulator_identity
from .film_bracket_run import FACE_RESULT_TICKS
from .film_bracket_failure import filled_card
from .film_capture import patch_means, patch_scene
from .film_processing_mod import BUILD, LLVM
from .film_processing_run import CARD, NAND
from .first_start import TICKS_PER_SECOND, hold, modes
from .plane_probe import HEIGHT, PLANE, WIDTH, run_to_warp
from . import dial_probe, power_cycle
from .power_cycle import boot_install, film_list, run_to_halt, save_media, start_board, with_charge_bank
from .card_format import cursor
from .rec_sweep import leave_menu, navigate_to_film_row
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved
from fujimod._native.emulator import NativeError
from tools.emulator.prepare.card import CardFiles
from .stock_image import ROOT

PITCH = 9888
SLOT, BEGIN = 0x1cbb5dc, 0x1cb57a4
START_SITES = (0x1cadb54, 0x1cadba4, 0x1cadbd0, 0x1cafbf0, 0x1cb523c)
SUBMIT_SITE = 0x1cb58a8
# M58 ULTRAFINE: submit (0x1cb553c) calls prepare_tables (0x1cb54c0) here; the call is replaced by x100t_prepare_entry.
PREPARE_SITE, PREPARE = 0x1cb5590, 0x1cb54c0
QUALITY_AT = 0x2ca0     # x100t_fx_quality, 8 words (memory_layout.STATE_BLOCKS)
# M58 ULTRAFINE: IMAGE QUALITY's key switch (0x1083664, r5 = key) ends at QUALITY_SITE, the call of the routine that
# composes setting 0x189 from the input fields; the call is replaced by x100t_quality_entry.
QUALITY_SITE, QUALITY_COMPOSE = 0x10836ec, 0x9150a4
# M75 SHAPE & ASPECT (X100T_M75_CROP_ARCHITECTURE.md, X100T_M75_XPAN_CAPTURE.md). Installed with the native menu.
# The encoder-input calls of record_prepare_capture_compression (0x11693bc) and its direct variant (0x1169a14), which
# match the X70's image_setup_descriptors / stream_initialize_image call sites (reports/m75_tools/match_geometry.py,
# body_compare.py); record_prepare_capture_output's capture_build_metadata_blocks (0x11c5430, X70 0x11c95c0); and the
# two setter calls of IMAGE SIZE's case of the key switch (0x10835d0, r5 = key: 0x900aa8 sets ui_input_settings+0x54,
# 0x900db8 +0x64). site -> (stock target, mod entry). X100T_SHAPE=probe adds the development probe ring.
SHAPE_PROBE = os.environ.get('X100T_SHAPE', '') == 'probe'
SHAPE_SETUP, SHAPE_STREAM = 0x1cadd50, 0x1caf310
SHAPE_SITES = {0x1169848: (SHAPE_SETUP, 'x100t_shape_setup_descriptors'), 0x1169984: (SHAPE_STREAM, 'x100t_shape_initialize_stream'),
               0x1169de0: (SHAPE_SETUP, 'x100t_shape_setup_descriptors'), 0x1169f28: (SHAPE_STREAM, 'x100t_shape_initialize_stream'),
               0x116803c: (0x11c5430, 'x100t_shape_build_metadata'),
               0x10835dc: (0x900aa8, 'x100t_size_entry'), 0x10835e8: (0x900db8, 'x100t_aspect_entry')}
# exif_select_ifd_table / exif_ifd_table_count (0x1cacdb0 / 0x1cace64: the X70's bodies 0x20000 lower, only the
# table bases differ; the Exif IFD rules put ExifImageWidth/Height LONGs at offsets 652/656 in both)
SHAPE_LINKS = {'STOCK_IMAGE_SETUP_DESCRIPTORS': SHAPE_SETUP, 'STOCK_STREAM_INITIALIZE_IMAGE': SHAPE_STREAM,
               'STOCK_CAPTURE_BUILD_METADATA_BLOCKS': 0x11c5430, 'STOCK_EXIF_SELECT_IFD_TABLE': 0x1cacdb0,
               'STOCK_EXIF_IFD_TABLE_COUNT': 0x1cace64, 'STOCK_SET_IMAGE_SIZE': 0x900aa8, 'STOCK_SET_ASPECT': 0x900db8,
               'STOCK_FOOTER_BACK': 0x19e792c}
# M80 native playback hooks. M84 (X100T_M84_PLAYBACK_DEFAULT.md): the default; X100T_PLAYBACK=0 builds the
# playback-disabled configuration (stock playback, as M80-M83's default).
PLAYBACK = os.environ.get('X100T_PLAYBACK', '1') != '0'
HEAP_BREAK, HEAP_LIMIT = 0xb681c8, 0xf52b00          # M80: stock heap break word and limit (X100T_MEMORY_SAFETY.md)
# M80 PLAYBACK (mod/x100t_playback.c, X100T_M80_NATIVE_PLAYBACK.md): overlay 4b's allowed-pair test, aspect class,
# RESIZE source and parameter routines and the resident text copy, and the five calls that reach them. Overlay 4b is
# loaded once at boot (about 0.1 G instructions, m80-a-overlay-when), before this install.
PLAYBACK_ALLOWED, PLAYBACK_CLASSIFY, PLAYBACK_SET_PARAMETERS, COPY_TEXT = 0x1cf8e0c, 0x1d257fc, 0x1cfb42c, 0x9c28a0
# M81 (X100T_M81_NATIVE_RESIZE.md): the JPEG encoder's size-index lookup (0x1cb66fc) and its two calls
ENCODE_SIZE_INDEX = 0x1cb66fc
PLAYBACK_LINKS = {'STOCK_PLAYBACK_ALLOWED': PLAYBACK_ALLOWED, 'STOCK_PLAYBACK_CLASSIFY': PLAYBACK_CLASSIFY,
                  'STOCK_PLAYBACK_SOURCE': 0x1d00270, 'STOCK_PLAYBACK_SET_PARAMETERS': PLAYBACK_SET_PARAMETERS,
                  'STOCK_COPY_TEXT': COPY_TEXT, 'STOCK_ENCODE_SIZE_INDEX': ENCODE_SIZE_INDEX}
PLAYBACK_SITES = {0x1d016cc: (PLAYBACK_ALLOWED, 'x100t_playback_allowed'), 0x1d38b1c: (PLAYBACK_ALLOWED, 'x100t_playback_allowed'),
                  0x1d25888: (PLAYBACK_CLASSIFY, 'x100t_playback_class'), 0x1d25a38: (PLAYBACK_SET_PARAMETERS, 'x100t_playback_resize'),
                  0x1d02580: (COPY_TEXT, 'x100t_playback_size_code'),
                  0x1cb6b08: (ENCODE_SIZE_INDEX, 'x100t_playback_encode_index'), 0x1cb6c60: (ENCODE_SIZE_INDEX, 'x100t_playback_encode_index')}
# M87 PHONE COPY (mod/x100t_playback.c, X100T_M87_WIRELESS_GEOMETRY.md, B-29): the reduced copy for a phone keeps an added
# ratio: the aspect class (0x1d30bdc), the size test (0x1d30c9c) and the request (0x1cfb42c) of overlay 4b's phone copy.
# Needs the native playback hooks. On in the proposed default; X100T_PHONE_COPY=0 leaves it out.
PHONE_COPY = PLAYBACK and os.environ.get('X100T_PHONE_COPY', '1') != '0'
PHONE_CLASS, PHONE_FITS, PHONE_CONTEXT = 0x1d30bdc, 0x1d30c9c, 0x193c220
PHONE_LINKS = {'STOCK_PHONE_CLASS': PHONE_CLASS, 'STOCK_PHONE_FITS': PHONE_FITS, 'STOCK_PHONE_CONTEXT': PHONE_CONTEXT}
PHONE_SITES = {**{site: (PHONE_CLASS, 'x100t_phone_class') for site in (0x1d314f0, 0x1d33130, 0x1d331a8)},
               **{site: (PHONE_FITS, 'x100t_phone_fits') for site in (0x1d315cc, 0x1d315f4, 0x1d33270, 0x1d332ac)},
               0x1d3234c: (PLAYBACK_SET_PARAMETERS, 'x100t_phone_request')}
# M81 RAF GEOMETRY (mod/x100t_raf_geometry.c, X100T_M81_RAF_GEOMETRY.md): metadata_write_raf_tags (0x1cb5cf8) calls
# the RAF record writer (0x1ca7998) with its ten tags at 0x1cb5d18. Opt-in (X100T_RAF_GEOMETRY=1) until qualified.
RAF_GEOMETRY = os.environ.get('X100T_RAF_GEOMETRY') == '1'
RAF_WRITE_RECORDS = 0x1ca7998
RAF_LINKS = {'STOCK_RAF_WRITE_RECORDS': RAF_WRITE_RECORDS}
RAF_SITES = {0x1cb5d18: (RAF_WRITE_RECORDS, 'x100t_raf_records')}
# M84 FRAMING hooked the geometry routine 0x1143320, which live view never calls (X100T_M84_FRAMING.md). M85
# (mod/x100t_framing.c, X100T_M85_FRAMING.md): the display composer FUN_013113b0 publishes each frame's live-view clip
# through its call at 0x13117a0 to FUN_012054e4; x100t_framing_compose takes that call and sets the 3:2 entry's four
# margins to an added ratio's centered crop (stock's own 16:9 and 1:1 mechanism, BLACK SURROUND). M86
# (X100T_M86_FRAMING.md): on in the proposed default, LCD and finder; X100T_FRAMING=0 leaves it out.
FRAMING = os.environ.get('X100T_FRAMING', '1') != '0'
COMPOSE_LAYER = 0x12054e4
FRAMING_LINKS = {'STOCK_COMPOSE_LAYER': COMPOSE_LAYER}
FRAMING_SITES = {0x13117a0: (COMPOSE_LAYER, 'x100t_framing_compose')}
if shooting_menu.FILM_ROLL and not FRAMING:
    raise ValueError('X100T_FILM_ROLL needs X100T_FRAMING: its frame counter is drawn by x100t_framing.c')
if shooting_menu.FRAMING_STYLE or shooting_menu.FILM_ROLL:      # M87 (X100T_M87_FRAMING.md): the overlay's grid calls, stand-by and half-press
    # one overlay per display (table 0x1c7fcdc): rear screen, 640 x 480, 480 x 640 turned, 640 x 427 with the information outside the picture
    for suffix, grid, sites in (('', 0x1aa8bb0, (0x1c5a8c4, 0x1c60d00)), ('_640', 0x1aa4f78, (0x1c59b90, 0x1c5e410)),
                                ('_turned', 0x1aa6d94, (0x1c5a1a0, 0x1c5f874)), ('_bars', 0x1aaa9cc, (0x1c5c454, 0x1c62198))):
        FRAMING_LINKS['STOCK_FRAMING_GRID' + suffix.upper()] = grid
        FRAMING_SITES |= {site: (grid, 'x100t_framing_grid' + suffix) for site in sites}
# M86 PHOTO RECORD (mod/x100t_still_effects.c, X100T_M86_DEVELOPMENT_IDENTITY.md, B-27, after upstream a private upstream change): the
# MakerNote FilmMode call at 0x11c4f9c, which the film adapter owns (film_metadata), goes through x100t_photo_metadata,
# so each pass takes its own photo's film. On in the proposed default; X100T_PHOTO_RECORD=0 restores the live-film reading.
PHOTO_RECORD = os.environ.get('X100T_PHOTO_RECORD', '1') != '0'
PHOTO_SITE = 0x11c4f9c
# M86 CUSTOM SETTINGS BKT (mod/x100t_custom_bracket.c, X100T_M86_CUSTOM_SETTINGS_BKT.md): stock's two clone calls of FILM
# SIMULATION BKT give each frame its C slot. M87: in the proposed default, with its own page; needs the photo record.
CUSTOM_BKT = shooting_menu.CUSTOM_BKT      # X100T_CUSTOM_BKT=0 leaves it out; M87's menu, roll, names and guard: shooting_menu.py
if CUSTOM_BKT and not PHOTO_RECORD:
    raise SystemExit('X100T_CUSTOM_BKT=1 needs the photo record (X100T_PHOTO_RECORD=0 is set)')
BKT_CLONE = 0x119e6e0
BKT_SITES = {0x119eb30: 'x100t_bkt_clone_first', 0x119eb34: 'x100t_bkt_clone_last'}
# M86 PLAYBACK FILM ICONS (mod/x100t_playback_film.c, X100T_M86_PLAYBACK_ICONS.md, after upstream a private upstream change): the first film
# question (0x1a06580) of each of the four playback screens and the draw (0x19aba94) of the sprite it selects. On in
# the proposed default; X100T_PLAYBACK_ICONS=0 leaves it out. Needs the native playback hooks' overlay (PLAYBACK).
PLAYBACK_ICONS = PLAYBACK and os.environ.get('X100T_PLAYBACK_ICONS', '1') != '0'
PLAYBACK_FILM, DRAW_SPRITE = 0x1a06580, 0x19aba94
ICON_LINKS = {'STOCK_PLAYBACK_BLOCKED': 0x1a041a0, 'STOCK_PLAYBACK_FILM': PLAYBACK_FILM, 'STOCK_DRAW_SPRITE': DRAW_SPRITE}
ICON_SITES = {**{site: (PLAYBACK_FILM, 'x100t_playback_film_first') for site in (0x1be67c8, 0x1bec040, 0x1bf91c4, 0x1c01098)},
              **{site: (DRAW_SPRITE, 'x100t_playback_film_draw') for site in (0x1be6864, 0x1bec0d0, 0x1bf9244, 0x1c01118)}}
# IMAGE SIZE's footer (0x19e769c): the join of its size cases (0x19e7928, mov r0, r5) branches to x100t_footer_entry.
SHAPE_FOOTER, SHAPE_FOOTER_WORD = 0x19e7928, 0xe1a00005
# M72 half-step tone (X100T_M72_HALF_STEP_TONE.md): every BL of the tone grid lookup 0x93b4cc(key, out) (reports/m71_tools
# xrefs: eight sites, all in the capture configuration code 0x109bf18-0x109c7a0) becomes a BL of x100t_tone_lookup_entry.
TONE_LOOKUP = 0x93b4cc
TONE_SITES = (0x109bf38, 0x109bf48, 0x109c0bc, 0x109c0d8, 0x109c1f0, 0x109c5c4, 0x109c5f0, 0x109c774)
CODE, STATE = 0x5a0000, 0x5f0000
DEV = ROOT / '.tools/x100t-dev'
TAYLOR = DEV / 'adapted/taylor'
WORK = DEV / 'reports/grain-arm/build' / str(os.getpid())
if os.environ.get('X100T_FX_WORK'):
    WORK = WORK.parent / os.environ['X100T_FX_WORK']
TILE_ICONS = 64   # FX_TILE_ICONS in mod/x100t_fx_recipes.c
RECIPE_BYTES = 54   # sizeof(struct fx_recipe): 38 since M47, 42 since M55, 44 since M56, 48 since M57 (seventeen values), 50 since M64 (twenty), 52 since M72 (twenty-two), 54 since M79 (twenty-three; M82: twenty-four, in the byte that was padding); the array is at STATE + 0x2400 (7 slots end at 0x257a, before the library at 0x2600)
# M57: the live values (32 words, x100t_fx_values) and the DATE STAMP report (8 words, x100t_fx_stamp), and the settings
# file's format 3 layout (x100t_fx_settings.h).
VALUES_AT, STAMP_AT = 0x2c00, 0x2c80
EFFECT_COUNT, SET_BYTES, SET_VALUES_AT = 17, 52, 36
# M65: the page table (16 groups, 16 titles) and the row icon table (64 pairs), in the free state gap after UPDATE RECIPE.
PAGES_AT, ICONS_AT, ICONS_BYTES = 0x1500, 0x1580, 0x200
# M65 MONOCHROMATIC COLOR availability: stock's row state routine (asked per row as (page setting, key); 2 dims the row)
# enters the mod first; the rows it dims are listed at STATE + MONO_ROWS_AT (fx_menu TABLE['mono_rows']).
ROW_STATE, ROW_STATE_WORD, MONO_ROWS_AT = 0x10857a0, 0xe92d49f0, 0x1780
# M65 RAW CONVERSION added films (fx_menu.raw_conversion_choices): the conversion commit routine, development's color
# code load and the 0x2d9 slot of the value lookup's jump table enter the mod; x100t_fx_raw lists the films.
RAW_COMMIT, RAW_COMMIT_WORD = 0x1074668, 0xe92d4878
RAW_DEVELOP, RAW_DEVELOP_WORD, RAW_DEVELOP_MONO = 0x1d2dfbc, 0xe5943008, 0x1d2e05c
RAW_VALUE_SLOT, RAW_VALUE_CASE, RAW_VALUE_DONE = 0x108c7a8, 0x108da38, 0x108e2a4
RAW_TAG, RAW_TAG_WORD, RAW_TAG_DONE = 0x1d0273c, 0xe3e03000, 0x1d02744   # MakerNote FilmMode map, default case (AS SHOT)
RAW_AT = 0x17a0
TABLES_BYTES = 4 + 1024 + 1024 + 512 + 512 + 260 + 32768 + 64
FIELDS = ('armed', 'runs', 'effect', 'blue', 'strength', 'size', 'seed', 'order', 'entered', 'exited', 'chrome_pairs', 'grain_ok', 'cache',
          'plane', 'geometry', 'raise', 'starts', 'begins', 'submits', 'raised_from', 'raised_to', 'prepare', 'skipped', 'last_seed', 'repeats', 'log_count', 'core', 'halo', 'halo_color', 'halo_lit',
          'lease_mode', 'lease_status', 'lease_address', 'lease_bytes', 'lease_code', 'lease_acquires', 'lease_releases', 'lease_skips', 'lease_check', 'lease_used',
          'hold_address', 'hold_bytes', 'seed_mode', 'halo_used_color', 'continuous_skips', 'native', 'pitch', 'clock')
STRENGTHS = dict(off=0, weak=1, strong=3)
SIZES = dict(small=1, large=2)
PRIMARY = 0x179aea4
REGISTERS, REGISTERS_WORD = 0x97dff4, 0xe92d09f0
SETTING_READ, SETTING_WRITE, SETTING_APPLY = 0x8a35b8, 0x8a9bb8, 0x10810bc
COMMIT_SITE = 0x107ec68
# Stock's menu event call (hooked by M44's two-level rows, which M46's pages replace); checked by the stock-site tests.
EVENT_SITE, MENU_EVENT = 0x107ec84, 0xf5a894
TRANSLATE, TRANSLATE_WORD = 0x108e2b0, 0xe92d48f0
PROFILE_COPY, PROFILE_COPY_WORD = 0x8b46ec, 0xe92d48f0
SETTING_FILM = 0x1a02598
FIRST_ADDED_FILM = 14
READBACK = ('film', 'film_set', 'color', 'sharpness', 'highlight', 'shadow', 'nr', 'dr', 'wb', 'kelvin', 'red_auto', 'blue_auto', 'red_daylight', 'blue_daylight', 'red_kelvin', 'blue_kelvin')
# Stock routines effects follow: symbol prefix, address, entry word.
PROFILE_OBSERVERS = (('kind', 'KIND', 0x107f5c0, 0xe92d4800), ('restore', 'RESTORE', 0x107e634, 0xe92d4800),
                     ('mode', 'APPLY_MODE', 0x107f4a4, 0xe92d4818), ('context', 'CONTEXT', 0x107e670, 0xe92d4878))
ROW_SITE, ROW_DRAW = 0x19ebfe0, 0x19aa858
MENU_RECORD_LOOKUP = 0xf5a6a4   # stock: record word `word` of the row whose key is `value` under (menu, setting); row 0 if absent (M38)
# The custom-setting slot list (EDIT/SAVE and SELECT): C1-C7 call MENU_RECORD_LOOKUP(0x25, 0x193, slot film, 1) for
# the icon, then draw it at SLOT_ICON_DRAW (r1 row, r2 icon) unless it is 0 (M38).
SLOT_ICON_SITES = tuple(0x19fc9dc + 0x60 * slot for slot in range(7))
SLOT_ICON_DRAW = 0x19fcc44
PROFILE_BASE = 0xc97ae4      # stock profile storage (literal of the profile reader 0x8a35b8, handler 0x8a5cf0)
VALUE_SITE, VALUE_DRAW = 0x19ec264, 0x19ab6e8
# Tab column (M46), drawer 0x19ecdc0-0x19ed018: the SHOOTING count is the immediate 5 at two sites (r3, r0), and each
# SHOOTING and SETUP tab icon is one call of TAB_ICON_DRAW (column, row, icon). With a sixth tab the count becomes 6;
# both calls go through the mod, which supplies the sixth tab's icon and windows nine tabs into the eight slots.
TAB_COUNT_SITES = {0x19ecde8: (0x13a03005, 0x13a03006), 0x19ecdfc: (0x13a00005, 0x13a00006)}
TAB_ICON_DRAW = 0x19aaab0
TAB_DRAW_SITES = {0x19ecf50: 'x100t_tab_shooting_entry', 0x19ed008: 'x100t_tab_setup_entry'}
# Page titles (M46): stock's title switch on the menu group (0x19eddf0, `ldrls pc` table TITLE_CASES from group 0xa);
# our groups' cases go to x100t_page_title_entry, which returns to TITLE_DONE as every stock case does. The title
# drawer's grid draw (TITLE_GRID_SITE, a call of TAB_ICON_DRAW) goes through the row-icon drawer.
TITLE_CASES, TITLE_FIRST_GROUP, TITLE_DONE = 0x19eddf8, 0xa, 0x19f18c0
TITLE_GRID_SITE = 0x19e2af4
# The page drawer's value lookup (a call of MENU_RECORD_LOOKUP): rows that open our pages show no value.
PAGE_VALUE_SITE = 0x19ead6c
# The generic OK handler's popup choice: `mov r0, #0x11` at OK_POPUP_SITE; its open sequence starts at OK_OPEN.
OK_POPUP_SITE, OK_POPUP_WORD, OK_OPEN = 0xfdd3c8, 0xe3a00011, 0xfdd360
# M48 FILM EFFECTS RESET: the shooting menu machine's (0x4b) confirmation OK and BACK handlers, words of its handler
# table (run m48-reset-backtrace: BACK in the confirmation is 0xfdf5f4), and
# the grid draw's text call (inside TAB_ICON_DRAW), through which the confirmation's texts are drawn.
CONFIRM_SLOTS = {0x138c164: (0xfddc18, 'x100t_fx_confirm_ok'), 0x138c1d4: (0xfdf5f4, 'x100t_fx_confirm_back')}
TEXT_GRID_SITE, TEXT_GRID_DRAW = 0x19aaabc, 0x19aa858
# Page screens: stock's UI requests each page's screen in a switch on the menu group (0x106fd8c, `ldrls pc` table
# SCREEN_CASES, groups 0-0xb5). Group 0x2e's case requests page screen 0x41c; our other page groups take that case.
SCREEN_CASES, SCREEN_PAGE_GROUP = 0x106fd94, 0x2e
# That screen's draw callback passes its group as `mov r0, #0x2e` (SCREEN_GROUP_SITE); the mod supplies the current page.
SCREEN_GROUP_SITE, SCREEN_GROUP_WORD = 0x19d7f14, 0xe3a0002e
ITEM_SITES, ITEM_DRAW = (0x19eac58, 0x19eae0c, 0x19eb17c), 0x19ab788
SETTING_WORDS = {SETTING_READ: 0xe92d4818, SETTING_WRITE: 0xe92d49f8, SETTING_APPLY: 0xe92d4df0}
# Located by unique code match against X70 (reports/lease-match.json); data from X100T code literals.
RECORD_STATE = 0x180f700
STORAGE_NAME, STORAGE_DRIVE = 0x99ab08, 0x99d228
# M53: stock's path delete request, located as X70's storage_request_delete_path (0x996bfc): 39 of 40 words equal, the same
# callees (media ready 0x99b910, current task 0x9c5298, request send 0x99e1cc) and request code 0x2c0a.
STORAGE_DELETE = 0x99a4a8
STOCK = dict(STOCK_TONE_LOOKUP=0x93b4cc, menu_title_done=TITLE_DONE, STOCK_OK_OPEN=OK_OPEN, record_object_group=0x11607b0, record_canonical_object_group=0x116089c, record_append_group_object_record=0x11614b4, record_resolve_object_code=0x1161880,
             dispatch_wait_reserved_timed=0x9c6148, dispatch_signal_reserved_wait=0x9c61e0, dispatch_enter_nested_critical=0x9c4bb8, dispatch_leave_nested_critical=0x9c4c90,
             storage_send_request_packet=0x99e1cc, storage_check_media_ready=0x99b910, dispatch_current_task=0x9c5298, storage_open_file_async=0x99a188, storage_read_async_wrapper=0x99a23c, storage_write_file_async=0x99a29c, storage_entry_async=0x99a2fc, storage_submit_handle=0x99a478,
             storage_submit_name=STORAGE_NAME, storage_current_drive_wrapper=STORAGE_DRIVE, storage_request_delete_path=STORAGE_DELETE,
             record_object_group_state=RECORD_STATE, record_group_reservations=RECORD_STATE + 4, record_group_reference_counts=RECORD_STATE + 0x98e, record_group_object_records=RECORD_STATE + 0x22fc)
DEFAULT_SEED = 0x1234abcd


OBSERVER_LINKS = ''.join(f'STOCK_{name}_WORD = {word:#x};' + chr(10) + f'STOCK_{name}_BACK = {at + 4:#x};' + chr(10) for _, name, at, word in PROFILE_OBSERVERS)


# M51: built for size (later flags win over the -O2 in flags): menu, storage and recipe management only; -Oz since M76.
SIZE_OPTIMIZED = frozenset(('x100t_fx_recipes.c', 'x100t_fx_directory.c', 'x100t_fx_settings.c', 'x100t_fx_profiles.c'))
# M78 VIGNETTE: Taylor Chapman's tone-effects library with a private upstream change's VIGNETTE (head 4a9cc2f6), unchanged; -Os as
# upstream's lib.json builds it (its pixel loop is tone_run.S).
TONE = DEV / 'adapted/upstream-m78/tone-effects'
# M81 SMOOTH SKIN (X100T_M81_SMOOTH_SKIN.md): Christopher Rudmin's engine (upstream a private upstream change, rev d41ebb72, unchanged).
# M82 (X100T_M82_SMOOTH_SKIN.md): always linked; the level is the CREATIVE EFFECTS row (value 23). Development only:
# X100T_SMOOTH_SKIN_LEVEL=1 (WEAK) or 2 (STRONG) replaces the row's level, as M81's builds had it.
SKIN = DEV / 'adapted/upstream-m81/smooth-skin'
SMOOTH_SKIN_LEVEL = os.environ.get('X100T_SMOOTH_SKIN_LEVEL', '')
UPSTREAM_SIZE = frozenset(('tone_fx.c',))
# M82 (X100T_M82_THUMB2_OPTIMIZATION.md): opt-in Thumb-2 for named size-optimized files, e.g.
# X100T_THUMB="x100t_fx_profiles.c x100t_fx_directory.c". Only SIZE_OPTIMIZED files may be named; everything else stays
# ARM. arm-ld turns ARM<->Thumb BL into BLX and adds veneers for B; function addresses taken in C carry bit 0.
# M84 (X100T_M84_THUMB_DEFAULT.md): Thumb-2 for all four SIZE_OPTIMIZED files is the default; X100T_THUMB=ARM builds
# the all-ARM reference image (M83's default, 320,700 B), and a file list still selects those files only.
_THUMB = os.environ.get('X100T_THUMB')
THUMB = (frozenset(SIZE_OPTIMIZED) if _THUMB is None else
         frozenset() if _THUMB.strip() in ('', 'ARM') else frozenset(_THUMB.split()))
# M86 (X100T_M86_COMPILER_OPTIMIZATION.md): the seven cold non-pixel files are also built with -Oz. M87
# (X100T_M87_COMPILER.md): on in the proposed default after a full regression; X100T_OZ_COLD=0 keeps them at -O2
# (M84's build_matrix.py "oz", M85's scan_run.py OZ_COLD=1). Every pixel engine keeps its level; the Thumb-2 selection
# above is unchanged (those seven stay ARM).
OZ_COLD_FILES = frozenset(('x100t_fx_memory.c', 'x100t_shape.c', 'x100t_text_entry.c', 'x100t_playback.c',
                           'x100t_raf_geometry.c', 'record_memory.c', 'setting.c'))
if os.environ.get('X100T_OZ_COLD', '1') != '0':
    SIZE_OPTIMIZED = SIZE_OPTIMIZED | OZ_COLD_FILES
# M83 (X100T_M83_THUMB2_QUALIFICATION.md section 4): both X100T 1.11 kernels leave an IRQ (r1) and resume a preempted
# task from the dispatcher (r0) with msr spsr_cf, rN; ldmia sp!, {r0-r3, r12, lr, pc}^. The c and f fields leave
# SPSR[15:10] (IT[7:2]) stale, so Thumb-2 code interrupted inside an IT block would resume with the rest of the block
# unconditional. Upstream a private upstream change (Chris Rudmin, 9fc62d7a) found the same four words at the same addresses on the X70 1.10
# and X-E2S 1.11 and compiles Thumb-2 only where they are rewritten to msr spsr_cxsf, rN (the whole saved status; ARM
# code saves IT as zero). Whenever X100T_THUMB links Thumb code, the installer rewrites them, each checked first.
KERNEL_STATUS_WRITES = {0x40360: 1, 0x438f4: 0, 0xd0360: 1, 0xd38f4: 0}     # address: register
MSR_SPSR_CF, MSR_SPSR_CXSF = 0xe169f000, 0xe16ff000


class ArmSymbols(dict):
    """The image's symbol table for the installers. Every word Python writes into stock (BL, B, handler slots) assumes
    an ARM target, so asking for a Thumb function's address refuses instead of producing a wrong-state branch."""

    def __init__(self, table, thumb):
        super().__init__(table)
        self.thumb = frozenset(thumb)

    def __getitem__(self, name):
        if name in self.thumb:
            raise ValueError(f'{name} is a Thumb function: installers write ARM branches and pointers only')
        return super().__getitem__(name)
# M51 experiment only (X100T_FX_SPILL=1, X100T_M51_ADDITIONAL_REGION.md): the still pass's zero-initialized state
# (Taylor's grain buffers and the Color Chrome and halation tables) is linked NOLOAD at upstream's claimed spill range;
# nothing loads there and nothing else moves. Off by default.
SPILL_SECTIONS = ('.bss : {{ *(EXCLUDE_FILE(*grain-grain.c.o *mod-x100t_still_effects.c.o) .bss*) *(COMMON) }} '
                  '.spill {spill:#x} (NOLOAD) : {{ *grain-grain.c.o(.bss*) *mod-x100t_still_effects.c.o(.bss*) }}')



THUMB_CALLS = ('R_ARM_THM_CALL', 'R_ARM_THM_JUMP24', 'R_ARM_THM_JUMP19')


def arm_call_targets(objects, run):
    """M82 (X100T_M82_INTERWORKING_AUDIT.md): a linker-script assignment is an untyped absolute symbol, and the linker
    neither turns a Thumb BL to it into BLX nor gives a Thumb B.W an interworking thunk, so stock code would run in
    Thumb state (camera-equivalent CPU0 invalid instruction at 0x99b912, run m82-tq-thumb-m49-lib-acros). Every stock
    routine a Thumb object branches to by name moves from fx.ld into an ARM assembly file that types it as an ARM
    function at the same address. A name branched to that is neither defined by an object nor a plain fx.ld address
    refuses the build, and so does one an object defines without the function type (an assembly label: the same
    missing interworking, run m82-tq-thumb-m50-fav-assign)."""
    readelf = lambda *argv: subprocess.run([str(LLVM / 'llvm-readelf.exe'), *map(str, argv)], check=True, capture_output=True, text=True).stdout
    defined, called, types = set(), set(), {}
    for obj in objects:
        for f in (line.split() for line in readelf('--symbols', '--wide', obj).splitlines()):
            if len(f) >= 8 and f[6] != 'UND' and f[1] != 'Value':
                defined.add(f[7])
                if f[4] == 'GLOBAL' or f[7] not in types:
                    types[f[7]] = f[3]
        if obj.name.split('-', 1)[-1].removesuffix('.o') in THUMB:
            called |= {f[4] for f in (line.split() for line in readelf('--relocs', '--wide', obj).splitlines())
                       if len(f) >= 5 and f[2] in THUMB_CALLS}
    script = (WORK / 'fx.ld').read_text()
    assignments = dict(re.findall(r'(?m)^([A-Za-z_][A-Za-z0-9_]*) = (0x[0-9a-fA-F]+);$', script))
    untyped = sorted(name for name in called & defined if types.get(name) != 'FUNC')
    if untyped:
        raise ValueError('Thumb code branches to symbols not typed as functions (the linker would not interwork): %s' % untyped)
    stock = sorted(called - defined)
    missing = [name for name in stock if name not in assignments]
    if missing:
        raise ValueError('Thumb code branches to names fx.ld does not give as plain addresses: %s' % missing)
    for name in stock:
        script = re.sub(r'(?m)^%s = 0x[0-9a-fA-F]+;$' % re.escape(name), '', script)
    (WORK / 'fx.ld').write_text(script)
    source = WORK / 'stock-arm-calls.S'
    source.write_text('.arm\n' + ''.join(f'.globl {n}\n.type {n}, %function\n.set {n}, {assignments[n]}\n' for n in stock))
    target = WORK / 'stock-arm-calls.o'
    run(LLVM / 'clang.exe', '--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-marm', '-c', source, '-o', target)
    return target


def build():
    if not THUMB <= SIZE_OPTIMIZED:
        raise ValueError('X100T_THUMB names files outside SIZE_OPTIMIZED: %s' % sorted(THUMB - SIZE_OPTIMIZED))
    adapter_symbols = {name: int(value, 0) for name, value in json.loads((BUILD / 'manifest.json').read_text())['symbols'].items()}
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    defines = [f'-D{name}' for name in os.environ.get('X100T_FX_DEFINES', '').split()] + ([f'-DX100T_SMOOTH_SKIN_LEVEL={int(SMOOTH_SKIN_LEVEL)}'] if SMOOTH_SKIN_LEVEL else []) + (['-DX100T_SHAPE_PROBE'] if SHAPE_PROBE else []) + (['-DX100T_PHOTO_RECORD'] if PHOTO_RECORD else []) + [f'-D{name}' for name in shooting_menu.DEFINES] + ([f'-DX100T_REVIEW_SETTING={shooting_menu.REVIEW_SETTING:#x}', f'-DX100T_REVIEW_OFF={shooting_menu.REVIEW_OFF}'] if shooting_menu.FILM_ROLL else []) + (['-DX100T_PHONE_COPY'] if PHONE_COPY else []) + [f'-DFILM_CARDS={film_assets.CARD_COUNT}']
    chrome, grain, halo = TAYLOR / 'color-chrome', TAYLOR / 'grain', DEV / 'adapted/x100t/halation'
    lease = DEV / 'adapted/jake/record-memory'
    flags = ['--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-marm', '-mfloat-abi=soft', '-O2', '-fno-strict-aliasing', '-ffreestanding', '-fno-builtin',
             '-Wno-int-to-pointer-cast', '-Wno-pointer-to-int-cast', '-I', chrome / 'include', '-I', grain / 'include', '-I', grain, '-I', halo / 'include', '-I', lease / 'include', '-I', TONE / 'include', '-I', SKIN / 'include', '-I', DEV / 'adapted/x100t/shim', '-I', DEV / 'mod', '-I', ROOT / 'decomp/mods/lib/settings/generated']
    from . import film_sources
    generated = WORK / 'film-sources.gen.c'
    generated.write_text(film_sources.source_text(film_sources.all_rows()))
    objects = []
    for source in (chrome / 'color_chrome.c', chrome / 'setting.c', chrome / 'row.S', grain / 'grain.c', grain / 'grain_row.S',
                   halo / 'halation.c', halo / 'setting.c', halo / 'extract_row.S', lease / 'record_memory.c', TONE / 'tone_fx.c', TONE / 'tone_run.S', generated, DEV / 'mod/x100t_fx_memory.c', DEV / 'mod/x100t_fx_directory.c', DEV / 'mod/x100t_fx_profiles.c', DEV / 'mod/x100t_fx_recipes.c', DEV / 'mod/x100t_fx_settings.c', DEV / 'mod/x100t_clarity.c', DEV / 'mod/x100t_light_leaks.c', DEV / 'mod/x100t_film_borders.c', DEV / 'mod/x100t_date_stamp.c', DEV / 'mod/x100t_negative.c', DEV / 'mod/x100t_mono_color.c', DEV / 'mod/x100t_tone.c', DEV / 'mod/x100t_still_effects.c', DEV / 'mod/x100t_still_entry.S', DEV / 'mod/x100t_shape.c', DEV / 'mod/x100t_text_entry.c', DEV / 'mod/x100t_playback.c', DEV / 'mod/x100t_raf_geometry.c', *((DEV / 'mod/x100t_framing.c',) if FRAMING else ()), *((DEV / 'mod/x100t_playback_film.c',) if PLAYBACK_ICONS else ()), *((DEV / 'mod/x100t_custom_bracket.c',) if CUSTOM_BKT else ()), *(DEV / 'mod' / name for name in shooting_menu.SOURCES), SKIN / 'smooth_skin.c', SKIN / 'smooth_skin_row.S'):
        target = WORK / f'{source.parent.name}-{source.name}.o'
        # M51: menu, storage and recipe management are built for size; the still pass (effects, clarity, Taylor's
        # engines) keeps -O2 for speed. -Os on those four files saved 23 KB (X100T_M51_MEMORY_BUDGET.md); M76 builds
        # them with -Oz, a further 8.7 KB of code (X100T_M76_MEMORY_OPTIMIZATION.md). Photographic code is unchanged.
        level = ['-Oz'] if source.name in SIZE_OPTIMIZED else ['-Os'] if source.name in UPSTREAM_SIZE else []
        state = ['-mthumb' if f == '-marm' else f for f in flags] if source.name in THUMB else flags
        run(LLVM / 'clang.exe', *state, *level, *defines, '-c', source, '-o', target)
        objects.append(target)
    sections = SPILL_SECTIONS if os.environ.get('X100T_FX_SPILL') else '.bss : {{ *(.bss*) *(COMMON) }}'
    sections += ' .state_bss {state_bss:#x} (NOLOAD) : {{ *(.state_bss) }}'     # M57: memory_layout.STATE_BSS
    (WORK / 'fx.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text.entry) *(.text*) *(.rodata*) }} .data : {{ *(.data*) }} ' + sections.format(spill=memory_layout.SPILL['start'], state_bss=memory_layout.STATE_BSS['start']).replace('{{', '{').replace('}}', '}') + f' }}\n'
                                + ''.join(f'{name} = {STATE + at:#x};' + chr(10) for name, at in shooting_menu.LINKS.items() if shooting_menu.ANY) + f'STOCK_DEVELOP = {shooting_menu.DEVELOP:#x};' + chr(10) + f'x100t_fx = {STATE:#x};\nx100t_fx_file = {STATE + 0xc00:#x};\nx100t_fx_readback = {STATE + 0xea0:#x};\nx100t_fx_recipes = {STATE + 0x2400:#x};\nx100t_fx_recipe_result = {STATE + 0x2000:#x};\nx100t_fx_diagnostics = {STATE + 0x2020:#x};\nx100t_fx_auto_readback = {STATE + 0x2040:#x};\nx100t_fx_directory = {STATE + 0x2200:#x};\nx100t_fx_recipe_status = {STATE + 0xe80:#x};\nx100t_fx_tile_icons = {STATE + 0x2300:#x};\nx100t_fx_tile_pending = {STATE + 0xac0:#x};\nx100t_fx_card_plan = {STATE + 0x1000:#x};\nx100t_film_card_recipes = {adapter_symbols['film_card_recipes']:#x};\nx100t_film_card_valid = {adapter_symbols['film_card_valid']:#x};\nSTOCK_SETTING_FILM = {SETTING_FILM:#x};\nx100t_fx_profile_counts = {STATE + 0xa20:#x};\n{OBSERVER_LINKS}STOCK_COPY_WORD = {PROFILE_COPY_WORD:#x};\nSTOCK_COPY_BACK = {PROFILE_COPY + 4:#x};\nSTOCK_TRANSLATE_WORD = {TRANSLATE_WORD:#x};\nSTOCK_TRANSLATE_BACK = {TRANSLATE + 4:#x};\nx100t_fx_row_icons = {STATE + ICONS_AT:#x};\nx100t_fx_tab_column = {STATE + 0xae0:#x};\nx100t_fx_pages = {STATE + PAGES_AT:#x};\nx100t_fx_mono_rows = {STATE + MONO_ROWS_AT:#x};\nx100t_fx_raw = {STATE + RAW_AT:#x};\nSTOCK_RAW_COMMIT_WORD = {RAW_COMMIT_WORD:#x};\nSTOCK_RAW_COMMIT_BACK = {RAW_COMMIT + 4:#x};\nSTOCK_RAW_DEVELOP_NEXT = {RAW_DEVELOP + 4:#x};\nSTOCK_RAW_DEVELOP_MONO = {RAW_DEVELOP_MONO:#x};\nSTOCK_RAW_VALUE_CASE = {RAW_VALUE_CASE:#x};\nSTOCK_RAW_VALUE_DONE = {RAW_VALUE_DONE:#x};\nSTOCK_RAW_TAG_DONE = {RAW_TAG_DONE:#x};\nSTOCK_ROW_STATE_WORD = {ROW_STATE_WORD:#x};\nSTOCK_ROW_STATE_BACK = {ROW_STATE + 4:#x};\nx100t_fx_clarity_state = {STATE + 0xb40:#x};\nx100t_fx_reset = {STATE + 0xb60:#x};\nx100t_fx_library = {STATE + 0x2600:#x};\nx100t_fx_library_plan = {STATE + 0x2640:#x};\nx100t_fx_actions = {STATE + 0x27c0:#x};\nx100t_fx_manage = {STATE + 0x2a00:#x};\nx100t_fx_update = {STATE + 0x1400:#x};\nx100t_fx_select = {STATE + 0x1800:#x};\nx100t_fx_text = {STATE + TEXT_AT:#x};\nx100t_fx_menu_state = {STATE + 0xa00:#x};\nx100t_fx_reports = {STATE + 0x600:#x};\nx100t_fx_words = {STATE + 0x400:#x};\nx100t_fx_values = {STATE + VALUES_AT:#x};\nx100t_fx_stamp = {STATE + STAMP_AT:#x};\nx100t_fx_quality = {STATE + QUALITY_AT:#x};\nSTOCK_PREPARE = {PREPARE:#x};\nSTOCK_QUALITY_COMPOSE = {QUALITY_COMPOSE:#x};\nx100t_fx_store = {STATE + 0x540:#x};\nSTOCK_READ_WORD = {SETTING_WORDS[SETTING_READ]:#x};\nSTOCK_READ_BACK = {SETTING_READ + 4:#x};\nSTOCK_WRITE_WORD = {SETTING_WORDS[SETTING_WRITE]:#x};\nSTOCK_WRITE_BACK = {SETTING_WRITE + 4:#x};\nSTOCK_APPLY_WORD = {SETTING_WORDS[SETTING_APPLY]:#x};\nSTOCK_APPLY_BACK = {SETTING_APPLY + 4:#x};\nSTOCK_REGISTERS_BACK = {REGISTERS + 4:#x};\nSTOCK_REGISTERS_WORD = {REGISTERS_WORD:#x};\n' + ''.join(f'{name} = {address:#x};\n' for name, address in STOCK.items()) + ''.join(f'{name} = {address:#x};\n' for name, address in SHAPE_LINKS.items()) + ''.join(f'{name} = {address:#x};\n' for name, address in PLAYBACK_LINKS.items()) + ''.join(f'{name} = {address:#x};\n' for name, address in RAF_LINKS.items()) + ''.join(f'{name} = {address:#x};\n' for name, address in (FRAMING_LINKS.items() if FRAMING else ())) + ''.join(f'{name} = {address:#x};\n' for name, address in ({**(ICON_LINKS if PLAYBACK_ICONS else {}), **(PHONE_LINKS if PHONE_COPY else {})}).items()) + (f"X100T_FILM_METADATA = {adapter_symbols['film_metadata']:#x};\n" if PHOTO_RECORD else ''))
    if THUMB:
        objects.append(arm_call_targets(objects, run))
    run(DEV / 'arm-bin/arm-ld.exe', '-T', WORK / 'fx.ld', *objects, '-o', WORK / 'fx.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', '--set-section-flags', '.bss=alloc,load,contents', WORK / 'fx.elf', WORK / 'fx.bin')
    # M51: the image's sections and largest symbols, checked against its region (memory_layout.LayoutError on overrun).
    layout = memory_layout.image_layout(WORK / 'fx.elf', objects, (WORK / 'fx.bin').stat().st_size)
    (WORK / 'layout.json').write_text(json.dumps(layout, indent=1))
    names = subprocess.run([str(LLVM / 'llvm-nm.exe'), str(WORK / 'fx.elf')], check=True, capture_output=True, text=True).stdout
    rows = [line.split() for line in names.splitlines() if len(line.split()) == 3]
    table = {name: int(value, 16) for value, kind, name in rows}
    symtab = subprocess.run([str(LLVM / 'llvm-readelf.exe'), '--symbols', '--wide', str(WORK / 'fx.elf')], check=True,
                            capture_output=True, text=True).stdout
    thumb = {f[7] for f in (line.split() for line in symtab.splitlines()) if len(f) >= 8 and f[3] == 'FUNC' and int(f[1], 16) & 1}
    if thumb and not THUMB:
        raise ValueError('Thumb functions in an all-ARM build: %s' % sorted(thumb)[:4])
    return (WORK / 'fx.bin').read_bytes(), ArmSymbols(table, thumb)


def u32(board, address):
    return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')


def bl(site, target):
    return struct.pack('<I', 0xeb000000 | (((target - (site + 8)) >> 2) & 0xffffff))


def tile_sites(board):
    """Each status chain's film compare and its first block's resource load, recognized from stock's words."""
    arena = bytes(board.inspect_memory(0x1980000, 0x340000))
    sites = []
    for offset in range(0, len(arena) - 64, 4):
        if arena[offset:offset + 4] != b'\x93\x01\x00\xe3':   # movw r0, #0x193
            continue
        words = struct.unpack_from('<11I', arena, offset)
        at = 0x1980000 + offset
        if words[1] != struct.unpack('<I', bl(at + 4, SETTING_FILM))[0] or words[2] != 0xe3510000 or words[3] != 0x03500003:
            continue
        load = next((at + index * 4 for index in range(5, 11) if words[index] == 0xe34f3f00), None)
        if load is not None:
            sites.append((at + 4, load))
    return sites


def install(board, settings):
    code, symbols = build()
    if CODE + len(code) > STATE:
        raise ValueError('Effects exceed their scratch area')
    install_layout(len(code))
    for part in LAYOUT.get('image', {}).get('spill', []):
        start, size = int(part['start'], 16), part['size']
        if any(bytes(board.inspect_memory(start, size))):
            raise memory_layout.LayoutError('Spill experiment range is not empty')
        board.write_memory(start, bytes(size))       # the experiment's zero-initialized state, written explicitly
    for part in LAYOUT.get('image', {}).get('state_bss', []):     # M57: zero-initialized state outside the image
        start, size = int(part['start'], 16), part['size']
        if any(bytes(board.inspect_memory(start, size))):
            raise memory_layout.LayoutError('Mod state area is not empty')
        board.write_memory(start, bytes(size))
    if u32(board, SLOT) != BEGIN:
        raise ValueError('Begin slot differs from stock')
    if any(bytes(board.inspect_memory(CODE, STATE + 0x200 - CODE))):
        raise ValueError('Scratch area is not empty')
    board.write_memory(CODE, code)
    if symbols.thumb:                                     # M83: Thumb-2 needs the IT bits restored (KERNEL_STATUS_WRITES)
        for site, register in KERNEL_STATUS_WRITES.items():
            if u32(board, site) != MSR_SPSR_CF | register:
                raise ValueError('Kernel status write differs from stock at %#x' % site)
        for site, register in KERNEL_STATUS_WRITES.items():
            board.write_memory(site, struct.pack('<I', MSR_SPSR_CXSF | register))
    words = [0] * 128
    for name, value in settings.items():
        if name not in ('words', 'corrupt', 'tile_sites'):
            words[FIELDS.index(name)] = int(value)
    board.write_memory(STATE, struct.pack('<128I', *words))
    for site in START_SITES:
        board.write_memory(site, bl(site, symbols['x100t_fx_start']))
    board.write_memory(SUBMIT_SITE, bl(SUBMIT_SITE, symbols['x100t_fx_submit']))
    if u32(board, PREPARE_SITE) != struct.unpack('<I', bl(PREPARE_SITE, PREPARE))[0]:
        raise ValueError('Table preparation call differs from stock')
    board.write_memory(PREPARE_SITE, bl(PREPARE_SITE, symbols['x100t_prepare_entry']))
    if u32(board, QUALITY_SITE) != struct.unpack('<I', bl(QUALITY_SITE, QUALITY_COMPOSE))[0]:
        raise ValueError('IMAGE QUALITY composition call differs from stock')
    board.write_memory(QUALITY_SITE, bl(QUALITY_SITE, symbols['x100t_quality_entry']))
    for site in TONE_SITES:
        if u32(board, site) != struct.unpack('<I', bl(site, TONE_LOOKUP))[0]:
            raise ValueError('Tone grid lookup call differs from stock at %#x' % site)
        board.write_memory(site, bl(site, symbols['x100t_tone_lookup_entry']))
    board.write_memory(SLOT, struct.pack('<I', symbols['x100t_begin_entry']))
    if settings.get('native'):
        board.write_memory(STATE + 0x540, struct.pack('<16I', 1, 0, 0, 0xffffffff, 0xffffffff, 0, 0, 2 if settings.get('corrupt') else 1, *[0] * 8))
        if u32(board, COMMIT_SITE) >> 24 != 0xeb:
            raise ValueError('Commit site differs from stock')
        board.write_memory(COMMIT_SITE, bl(COMMIT_SITE, symbols['x100t_commit_entry']))
        if u32(board, TRANSLATE) != TRANSLATE_WORD:
            raise ValueError('Setting translation differs from stock')
        board.write_memory(TRANSLATE, struct.pack('<I', 0xea000000 | (((symbols['x100t_translate_entry'] - (TRANSLATE + 8)) >> 2) & 0xffffff)))
        for site, (target, entry) in SHAPE_SITES.items():        # M75
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('Shape call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        # M80: opt-in (X100T_PLAYBACK=1). Crop RESIZE stalls in every emulator build (X100T_M80_NATIVE_PLAYBACK.md
        # section 4), so the default install leaves playback stock. Experiment only: X100T_PLAYBACK_OMIT names sites
        # (hex) left stock, to isolate one hook's effect.
        omit = {int(v, 16) for v in os.environ.get('X100T_PLAYBACK_OMIT', '').split()}
        for site, (target, entry) in PLAYBACK_SITES.items() if PLAYBACK else ():     # M80
            if site in omit:
                continue
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('Playback call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        for site, (target, entry) in PHONE_SITES.items() if PHONE_COPY else ():     # M87
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('Phone copy call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        for site, (target, entry) in FRAMING_SITES.items() if FRAMING else ():     # M84
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('Live-view composer call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        if PHOTO_RECORD:                                                                # M86 B-27
            adapter = int(json.loads((BUILD / 'manifest.json').read_text())['symbols']['film_metadata'], 0)
            if u32(board, PHOTO_SITE) != struct.unpack('<I', bl(PHOTO_SITE, adapter))[0]:
                raise ValueError('The MakerNote film call is not the film adapter\'s')
            board.write_memory(PHOTO_SITE, bl(PHOTO_SITE, symbols['x100t_photo_metadata']))
        if CUSTOM_BKT or shooting_menu.FILM_ROLL:                                       # M87
            site = shooting_menu.DEVELOP_CALL
            if u32(board, site) != struct.unpack('<I', bl(site, shooting_menu.DEVELOP))[0]:
                raise ValueError('The development call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols['x100t_develop_entry']))
        for site, entry in BKT_SITES.items() if CUSTOM_BKT else ():                     # M86
            if u32(board, site) != struct.unpack('<I', bl(site, BKT_CLONE))[0]:
                raise ValueError('Bracket clone call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        for site, (target, entry) in ICON_SITES.items() if PLAYBACK_ICONS else ():     # M86
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('Playback film icon call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        for site, (target, entry) in RAF_SITES.items() if RAF_GEOMETRY else ():     # M81
            if u32(board, site) != struct.unpack('<I', bl(site, target))[0]:
                raise ValueError('RAF record call differs from stock at %#x' % site)
            board.write_memory(site, bl(site, symbols[entry]))
        if u32(board, SHAPE_FOOTER) != SHAPE_FOOTER_WORD:
            raise ValueError('IMAGE SIZE footer differs from stock')
        board.write_memory(SHAPE_FOOTER, struct.pack('<I', 0xea000000 | (((symbols['x100t_footer_entry'] - (SHAPE_FOOTER + 8)) >> 2) & 0xffffff)))
        if len(fx_menu.TABLE['icons']) > ICONS_BYTES:      # M65: at most 64 row and title icon pairs (ROW_ICONS; M56-M64: 16)
            raise ValueError('more than 64 row and title icons')
        board.write_memory(STATE + ICONS_AT, fx_menu.TABLE['icons'].ljust(ICONS_BYTES, bytes(1)))
        if u32(board, PROFILE_COPY) != PROFILE_COPY_WORD:
            raise ValueError('Profile copy differs from stock')
        board.write_memory(PROFILE_COPY, struct.pack('<I', 0xea000000 | (((symbols['x100t_copy_entry'] - (PROFILE_COPY + 8)) >> 2) & 0xffffff)))
        board.write_memory(STATE + 0xa20, bytes(28))
        board.write_memory(STATE + 0xc00, bytes(512))
        board.write_memory(STATE + 0xe80, bytes(0x108))
        board.write_memory(STATE + 0x2000, bytes(0x40))
        board.write_memory(STATE + 0x2400, bytes(7 * RECIPE_BYTES))
        board.write_memory(STATE + VALUES_AT, bytes(0xa0))
        icons = [film_menu.ICON_KEYS.get(value, 0) if FIRST_ADDED_FILM <= value < film_assets.CARD_FIRST else 0 for value in range(TILE_ICONS)]
        board.write_memory(STATE + 0x2300, struct.pack(f'<{TILE_ICONS}I', *icons))
        board.write_memory(STATE + 0x2200, bytes(0x100))
        board.write_memory(STATE + 0xac0, bytes(4))
        board.write_memory(STATE + 0x1000, film_menu.CARD_PLAN['menu'].card_plan())
        tiles = tile_sites(board)
        if not tiles:
            raise ValueError('No status film chain found')
        settings['tile_sites'] = len(tiles)
        for compare, load in tiles:
            board.write_memory(compare, bl(compare, symbols['x100t_tile_film']))
            board.write_memory(load, bl(load, symbols['x100t_tile_resource']))
        for name, _, at, word in PROFILE_OBSERVERS:
            if u32(board, at) != word:
                raise ValueError(f'{name} routine differs from stock')
            board.write_memory(at, struct.pack('<I', 0xea000000 | (((symbols[f'x100t_{name}_entry'] - (at + 8)) >> 2) & 0xffffff)))
        if u32(board, ROW_SITE) != struct.unpack('<I', bl(ROW_SITE, ROW_DRAW))[0]:
            raise ValueError('Menu row draw site differs from stock')
        board.write_memory(ROW_SITE, bl(ROW_SITE, symbols['x100t_fx_row_grid']))
        for site in ITEM_SITES:
            if u32(board, site) != struct.unpack('<I', bl(site, ITEM_DRAW))[0]:
                raise ValueError('Menu item draw site differs from stock')
            board.write_memory(site, bl(site, symbols['x100t_fx_tree_item']))
        if u32(board, VALUE_SITE) != struct.unpack('<I', bl(VALUE_SITE, VALUE_DRAW))[0]:
            raise ValueError('Menu value draw site differs from stock')
        board.write_memory(VALUE_SITE, bl(VALUE_SITE, symbols['x100t_fx_row_value']))
        column = fx_menu.TABLE.get('tab_column')
        board.write_memory(STATE + 0xae0, column or bytes(32))
        board.write_memory(STATE + PAGES_AT, fx_menu.TABLE.get('pages') or bytes(4 * 2 * fx_menu.PAGE_SLOTS))
        board.write_memory(STATE + 0xb40, bytes(16))
        board.write_memory(STATE + 0xb60, fx_menu.TABLE.get('reset') or bytes(128))
        board.write_memory(STATE + 0x2600, bytes(0x40))
        board.write_memory(STATE + 0x2640, library_plan(film_menu.CARD_PLAN.get('menu')))
        board.write_memory(STATE + 0x27c0, actions_plan(film_menu.CARD_PLAN.get('menu')))
        board.write_memory(STATE + 0x2a00, manage_plan(film_menu.CARD_PLAN.get('menu')))
        board.write_memory(STATE + 0x1400, update_plan(film_menu.CARD_PLAN.get('menu')))
        board.write_memory(STATE + 0x1800, select_plan(film_menu.CARD_PLAN.get('menu')))
        board.write_memory(STATE + TEXT_AT, text_plan(film_menu.CARD_PLAN.get('menu')))     # M76
        if film_menu.CARD_PLAN.get('menu') is not None:                                         # M87
            base = film_menu.CARD_PLAN['menu'].text_base
            for at, words in shooting_menu.blocks(lambda ident: base + (ident - film_menu.TEXT_LAST - 1) * film_menu.TEXT_STRIDE).items():
                board.write_memory(STATE + at, struct.pack(f'<{len(words)}I', *words))
        if column:
            for site, (word, sixth) in TAB_COUNT_SITES.items():
                if u32(board, site) != word:
                    raise ValueError('Tab count site differs from stock')
                board.write_memory(site, struct.pack('<I', sixth))
            for site, name in TAB_DRAW_SITES.items():
                if u32(board, site) != struct.unpack('<I', bl(site, TAB_ICON_DRAW))[0]:
                    raise ValueError('Tab icon draw site differs from stock')
                board.write_memory(site, bl(site, symbols[name]))
        pages = fx_menu.TABLE.get('pages')
        if pages:
            groups = struct.unpack(f'<{2 * fx_menu.PAGE_SLOTS}I', pages)[:fx_menu.PAGE_SLOTS]
            for group in [g for g in groups if g]:
                case = TITLE_CASES + 4 * (group - TITLE_FIRST_GROUP)
                stock_case = u32(board, case)
                if not 0x19ee000 <= stock_case < TITLE_DONE:
                    raise ValueError('Title case for group %#x differs from stock' % group)
                board.write_memory(case, struct.pack('<I', symbols['x100t_page_title_entry']))
            if u32(board, TITLE_GRID_SITE) != struct.unpack('<I', bl(TITLE_GRID_SITE, TAB_ICON_DRAW))[0]:
                raise ValueError('Title grid draw site differs from stock')
            board.write_memory(TITLE_GRID_SITE, bl(TITLE_GRID_SITE, symbols['x100t_fx_title_grid']))
            if u32(board, PAGE_VALUE_SITE) != struct.unpack('<I', bl(PAGE_VALUE_SITE, MENU_RECORD_LOOKUP))[0]:
                raise ValueError('Page value lookup site differs from stock')
            board.write_memory(PAGE_VALUE_SITE, bl(PAGE_VALUE_SITE, symbols['x100t_fx_page_value']))
            if u32(board, OK_POPUP_SITE) != OK_POPUP_WORD or u32(board, OK_OPEN) != 0xe3a00010:
                raise ValueError('Generic OK handler differs from stock')
            board.write_memory(OK_POPUP_SITE, bl(OK_POPUP_SITE, symbols['x100t_ok_entry']))
            board.write_memory(STATE + MONO_ROWS_AT, fx_menu.TABLE.get('mono_rows') or bytes(0x20))
            if u32(board, ROW_STATE) != ROW_STATE_WORD:
                raise ValueError('Menu row state routine differs from stock')
            board.write_memory(ROW_STATE, struct.pack('<I', 0xea000000 | (((symbols['x100t_row_state_entry'] - (ROW_STATE + 8)) >> 2) & 0xffffff)))
            raw = fx_menu.TABLE.get('raw')
            board.write_memory(STATE + RAW_AT, raw or bytes(0x60))
            if raw:
                if u32(board, RAW_COMMIT) != RAW_COMMIT_WORD or u32(board, RAW_DEVELOP) != RAW_DEVELOP_WORD or u32(board, RAW_VALUE_SLOT) != RAW_VALUE_CASE or u32(board, RAW_TAG) != RAW_TAG_WORD:
                    raise ValueError('RAW CONVERSION routines differ from stock')
                board.write_memory(RAW_COMMIT, struct.pack('<I', 0xea000000 | (((symbols['x100t_raw_commit_entry'] - (RAW_COMMIT + 8)) >> 2) & 0xffffff)))
                board.write_memory(RAW_DEVELOP, struct.pack('<I', 0xea000000 | (((symbols['x100t_raw_develop_entry'] - (RAW_DEVELOP + 8)) >> 2) & 0xffffff)))
                board.write_memory(RAW_VALUE_SLOT, struct.pack('<I', symbols['x100t_raw_value_entry']))
                board.write_memory(RAW_TAG, struct.pack('<I', 0xea000000 | (((symbols['x100t_raw_tag_entry'] - (RAW_TAG + 8)) >> 2) & 0xffffff)))
            if fx_menu.TABLE.get('reset'):
                if u32(board, TEXT_GRID_SITE) != struct.unpack('<I', bl(TEXT_GRID_SITE, TEXT_GRID_DRAW))[0]:
                    raise ValueError('Text grid draw site differs from stock')
                board.write_memory(TEXT_GRID_SITE, bl(TEXT_GRID_SITE, symbols['x100t_fx_reset_text']))
                for slot, (handler, name) in CONFIRM_SLOTS.items():
                    if u32(board, slot) != handler:
                        raise ValueError('Confirmation handler slot %#x differs from stock' % slot)
                    board.write_memory(slot, struct.pack('<I', symbols[name]))
            page_case = u32(board, SCREEN_CASES + 4 * SCREEN_PAGE_GROUP)
            for group in [g for g in groups if g and g != SCREEN_PAGE_GROUP]:
                if not 0x106f000 <= u32(board, SCREEN_CASES + 4 * group) < 0x1072000:
                    raise ValueError('Screen case for group %#x differs from stock' % group)
                board.write_memory(SCREEN_CASES + 4 * group, struct.pack('<I', page_case))
            if u32(board, SCREEN_GROUP_SITE) != SCREEN_GROUP_WORD:
                raise ValueError('Page screen group site differs from stock')
            board.write_memory(SCREEN_GROUP_SITE, bl(SCREEN_GROUP_SITE, symbols['x100t_fx_page_screen_group']))
        for site in SLOT_ICON_SITES:        # M38: the slot lists' icon lookups (x100t_fx_slot_icon)
            if u32(board, site) != struct.unpack('<I', bl(site, MENU_RECORD_LOOKUP))[0]:
                raise ValueError('Slot list icon lookup site differs from stock')
            board.write_memory(site, bl(site, symbols['x100t_fx_slot_icon']))
        board.write_memory(STATE + 0xa00, bytes(20))
        for site, name in ((SETTING_READ, 'x100t_read_entry'), (SETTING_WRITE, 'x100t_write_entry'), (SETTING_APPLY, 'x100t_apply_entry')):
            if u32(board, site) != SETTING_WORDS[site]:
                raise ValueError('Setting routine differs from stock')
            board.write_memory(site, struct.pack('<I', 0xea000000 | (((symbols[name] - (site + 8)) >> 2) & 0xffffff)))
    pairs = settings.get('words') or []
    if pairs:
        if u32(board, REGISTERS) != REGISTERS_WORD:
            raise ValueError('Register copier differs from stock')
        board.write_memory(STATE + 0x400, struct.pack(f'<{1 + 2 * len(pairs)}I', len(pairs), *[value for pair in pairs for value in pair]))
        board.write_memory(REGISTERS, struct.pack('<I', 0xea000000 | (((symbols['x100t_registers_entry'] - (REGISTERS + 8)) >> 2) & 0xffffff)))
    return len(code), symbols


def pickers(board):
    """Read only: the film value keys each located film picker offers, from its node's children table."""
    out = {}
    for node, name in film_menu.FILM_NODES.items():
        table = u32(board, node + film_menu.NODE_CHILDREN)
        keys = []
        for index in range(80):
            key = u32(board, table + index * 8)
            if key == film_menu.END:
                break
            keys.append(key)
        out[name] = keys
    return out


def store(board):
    words = struct.unpack('<8I', bytes(board.inspect_memory(STATE + 0x540, 32)))
    values = struct.unpack(f'<{EFFECT_COUNT}I', bytes(board.inspect_memory(STATE + VALUES_AT, 4 * EFFECT_COUNT)))
    stamp = struct.unpack('<8I', bytes(board.inspect_memory(STATE + STAMP_AT, 32)))
    file_format = u32(board, STATE + 0x540 + 4 * 15)
    reports = struct.unpack('<129I', bytes(board.inspect_memory(STATE + 0x600, 516)))
    log = [[hex(v) for v in reports[1 + i * 8:9 + i * 8]] for i in range(min(reports[0], 16))]
    menu = struct.unpack('<5I', bytes(board.inspect_memory(STATE + 0xa00, 20)))
    extra = struct.unpack('<7I', bytes(board.inspect_memory(STATE + 0x560, 28)))
    counts = struct.unpack('<8I', bytes(board.inspect_memory(STATE + 0xa20, 32)))
    file = bytes(board.inspect_memory(STATE + 0xc00, 512))
    sets = [dict(present=struct.unpack_from('<I', file, 32 + i * SET_BYTES)[0], values=list(file[SET_VALUES_AT + i * SET_BYTES:SET_VALUES_AT + i * SET_BYTES + EFFECT_COUNT])) for i in range(8)]
    recipes = [list(bytes(board.inspect_memory(STATE + 0x2400 + i * RECIPE_BYTES, RECIPE_BYTES))) for i in range(7)]
    readback = struct.unpack('<16I', bytes(board.inspect_memory(STATE + 0xea0, 64)))
    directory = discovery(board)
    recipe_status = struct.unpack('<8I', bytes(board.inspect_memory(STATE + 0xe80, 32)))
    result = struct.unpack('<8I', bytes(board.inspect_memory(STATE + 0x2000, 32)))
    diagnostics = struct.unpack('<8I', bytes(board.inspect_memory(STATE + 0x2020, 32)))
    live = dict(iso=u32(board, 0xca2788), dr=u32(board, 0xca2790), auto_base=u32(board, 0xca2d68), auto_shutter=u32(board, 0xca27b0), record_mode=u32(board, 0xca2704))
    presets = struct.unpack('<9I', bytes(board.inspect_memory(STATE + 0x2040, 36)))
    iso = dict(presets=dict(base=list(presets[0:3]), maximum=list(presets[3:6]), shutter=list(presets[6:9])), result=dict(zip(('recalls', 'requested', 'accepted', 'partial', 'complete', 'rolled_back', 'auto_requested', 'auto_accepted'), result)), profile=diagnostics[0], dr_rows=list(diagnostics[1:5]), live=live)
    clarity = struct.unpack('<4I', bytes(board.inspect_memory(STATE + 0xb40, 16)))
    return dict(clarity=dict(amount=clarity[0] - (1 << 32) if clarity[0] >> 31 else clarity[0], result=clarity[1] - (1 << 32) if clarity[1] >> 31 else clarity[1], bytes=clarity[2]), iso=iso, directory=directory, readback=dict(zip(READBACK, readback)), recipes=recipes, recipe_status=list(recipe_status), generation=extra[0], source=extra[1], target=extra[2], verify_fails=extra[3], gate=dict(waits=extra[4], reason=extra[5], task=extra[6]), counts=list(counts), sets=sets, reports=log, menu=list(menu), load_pending=words[0], save_pending=words[1], state=words[2], load_status=words[3], save_status=words[4], loads=words[5], saves=words[6], values=list(values), file_format=file_format, stamp=list(stamp))


DIRECTORY_FIELDS = ('status', 'seen', 'candidates', 'duplicates', 'ignored', 'beyond', 'claimed', 'duplicated')


def discovery(board):
    """The card film listing's report: counts, then each slot's claimed file name."""
    head = struct.unpack('<i7I', bytes(board.inspect_memory(STATE + 0x2200, 32)))
    names = bytes(board.inspect_memory(STATE + 0x2220, film_assets.CARD_COUNT * 13))
    report = dict(zip(DIRECTORY_FIELDS, head))
    report['names'] = [names[i * 13:(i + 1) * 13].split(bytes(1))[0].decode('ascii', 'replace') for i in range(film_assets.CARD_COUNT)]
    return report


def state(board):
    row = dict(zip(FIELDS, struct.unpack(f'<{len(FIELDS)}I', bytes(board.inspect_memory(STATE, 4 * len(FIELDS))))))
    log = struct.unpack('<64I', bytes(board.inspect_memory(STATE + 192, 256)))
    row['log'] = [dict(encoded=log[i], plane=hex(log[i + 1]), width=log[i + 2] & 0xffff, height=log[i + 2] >> 16, repeat=log[i + 3] & 1, tick=log[i + 3] >> 1)
                  for i in range(0, 4 * min(row['log_count'], 16), 4)]
    return row


class Meter:
    """Runs in small slices and records instructions and virtual ticks around each pass."""

    def __init__(self, board, slice_size=500_000):
        self.board, self.slice, self.rows, self.open = board, slice_size, [], None

    def poll(self):
        board = self.board
        entered, exited = u32(board, STATE + 4 * FIELDS.index('entered')), u32(board, STATE + 4 * FIELDS.index('exited'))
        if entered > len(self.rows) + (self.open is not None) and self.open is None:
            self.open = dict(start_instructions=self.last[0], start_ticks=self.last[1], first_seen=board.instructions)
        if self.open is not None and exited > len(self.rows):
            self.open.update(end_instructions=board.instructions, end_ticks=board.virtual_ticks)
            self.rows.append(self.open)
            self.open = None
        self.last = board.instructions, board.virtual_ticks

    def run(self, seconds):
        board = self.board
        deadline = board.virtual_ticks + int(seconds * TICKS_PER_SECOND)
        self.last = board.instructions, board.virtual_ticks
        while board.virtual_ticks < deadline:
            board.run(self.slice)
            self.poll()


def plane_digest(board):
    return hashlib.sha256(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT))).hexdigest()


# M76 text entry (x100t_fx_text, STATE + 0x1a00, 64 words; mod/x100t_text_entry.h): the page's group, the NAME row's two
# reserved texts' addresses, the length limit, the first row setting, the SHOOTING pair (words 5-6) and record (24-31)
# of its row, RENAME RECIPE's RECIPE setting (7) and children (8); the development-only TEXT ENTRY page also gets the
# set text (words 48-63) and its length (10): the prefill TEXT_PREFILL. All zero in a build without the page.
TEXT_AT, TEXT_WORDS, TEXT_PREFILL = 0x1a00, 64, b'X100T'


def text_plan(menu):
    table = fx_menu.TABLE.get('text')
    if not table or menu is None:
        return bytes(4 * TEXT_WORDS)
    stride, base = film_menu.TEXT_STRIDE, menu.text_base
    address = lambda ident: base + (ident - film_menu.TEXT_LAST - 1) * stride
    words = [0] * TEXT_WORDS
    words[0:9] = [table['group'], address(table['row_text']), address(table['list_text']), fx_menu.TEXT_MAX,
                  fx_menu.TEXT_FIRST_SETTING, *table['pair'], table['recipe_setting'], table['recipe_children']]
    words[24:24 + film_menu.RECORD_WORDS] = table['record']
    if fx_menu.TEXT_ENTRY_DIAGNOSTIC:
        words[10] = len(TEXT_PREFILL)
        words[48:64] = struct.unpack('<16I', TEXT_PREFILL.ljust(64, b'\0'))
    return struct.pack(f'<{TEXT_WORDS}I', *words)


# M49 RECIPES: what the mod needs to list the card's recipes (x100t_fx_library_plan, STATE + 0x2640, 88 words):
# the RECIPES node's children and records, the SHOOTING list's RECIPES pair and record and the terminator record that
# replaces it while the library is empty, each reserved choice's two text addresses, then the first and last text ID.
LIBRARY_PLAN_WORDS = 88


def library_plan(menu):
    library = fx_menu.TABLE.get('library')
    if not library or menu is None:
        return bytes(4 * LIBRARY_PLAN_WORDS)
    stride, base = film_menu.TEXT_STRIDE, menu.text_base
    texts = [base + (ident - film_menu.TEXT_LAST - 1) * stride for pair in library['texts'] for ident in pair]
    words = [library['children'], library['records'], library['pair_at'], library['record_at'], *library['pair'],
             *library['record'], *library['terminator'][:film_menu.RECORD_WORDS], *texts]
    ids = [ident for pair in library['texts'] for ident in pair]
    words += [min(ids), max(ids)]
    if ids != list(range(min(ids), max(ids) + 1)):
        raise ValueError('library texts are not one range')
    if len(words) != 8 + 2 * film_menu.RECORD_WORDS + 2 * fx_menu.LIBRARY_MAX or len(words) > LIBRARY_PLAN_WORDS:
        raise ValueError('library plan size')
    return struct.pack(f'<{LIBRARY_PLAN_WORDS}I', *words, *[0] * (LIBRARY_PLAN_WORDS - len(words)))


# M49, read only: Exif APP1 headers (FF E1, length, "Exif\0\0") left in emulated DRAM after a shot, with each
# segment's declared length, its TIFF byte order, whether a FUJIFILM MakerNote lies inside it and the bytes just past it.
# DRAM is read in chunks after the run has ended; a chunk the board does not map is skipped and listed.
EXIF_SCAN_RANGE, EXIF_SCAN_CHUNK, EXIF_SCAN_LIMIT = (0x0, 0x20000000), 0x800000, 64


def scan_exif(board):
    hits, skipped = [], []
    for base in range(*EXIF_SCAN_RANGE, EXIF_SCAN_CHUNK):
        try:
            data = bytes(board.inspect_memory(base, EXIF_SCAN_CHUNK + 0x10000))
        except Exception as error:                     # unmapped: listed, not guessed
            skipped.append([hex(base), type(error).__name__])
            continue
        at = data.find(b'Exif\x00\x00', 0, EXIF_SCAN_CHUNK)
        while at >= 4 and len(hits) < EXIF_SCAN_LIMIT:
            if data[at - 4:at - 2] == b'\xff\xe1':
                length = struct.unpack('>H', data[at - 2:at])[0]
                segment = data[at - 2:at - 2 + length]
                end = at - 2 + length
                hits.append(dict(address=hex(base + at - 4), length=length, order=data[at + 6:at + 8].decode('latin1'),
                                 soi_before=data[at - 6:at - 4] == b'\xff\xd8', makernote=b'FUJIFILM' in segment,
                                 after=data[end:end + 16].hex(), sha256=hashlib.sha256(data[at - 4:end]).hexdigest()))
            at = data.find(b'Exif\x00\x00', at + 1, EXIF_SCAN_CHUNK)
    return dict(hits=hits, skipped=skipped, range=[hex(v) for v in EXIF_SCAN_RANGE])


# M50 actions (x100t_fx_actions, STATE + 0x27c0, 128 words): SAVE CURRENT SETTINGS's node, its note text's address,
# its confirmation text pairs (stock ID, ours; at most ten), then the mod's save report (words 22-29, zero here), the
# SHOOTING list pair and record the mod lists after RECIPES (30-39) and the count of left-out values (40); then FAVORITE
# RECIPES: its node (41), question and note text addresses (42, 43), text pairs (44-63), the seven slot labels'
# addresses (64-70), its SHOOTING list pair and record (71-80) and its report (81-88, zero here).
ACTIONS_WORDS = 128


def actions_plan(menu):
    actions = fx_menu.TABLE.get('actions')
    if not actions or menu is None:
        return bytes(4 * ACTIONS_WORDS)
    note = menu.text_base + (actions['note'] - film_menu.TEXT_LAST - 1) * film_menu.TEXT_STRIDE
    pairs = list(actions['pairs'])
    if len(pairs) > 20:
        raise ValueError('at most ten save texts')
    words = [actions['save_node'], note] + pairs + [0] * (20 - len(pairs)) + [0] * 8 + list(actions['pair']) + list(actions['record'])
    if len(words) != 40:
        raise ValueError('actions plan size')
    address = lambda ident: menu.text_base + (ident - film_menu.TEXT_LAST - 1) * film_menu.TEXT_STRIDE
    favorite_pairs = list(actions['favorite_pairs'])
    if len(favorite_pairs) > 20:
        raise ValueError('at most ten favorite texts')
    words += [0, actions['favorites_node'], address(actions['question']), address(actions['favorite_note'])]
    words += favorite_pairs + [0] * (20 - len(favorite_pairs))
    words += [address(ident) for ident in actions['favorite_labels']] + list(actions['favorite_pair']) + list(actions['favorite_record'])
    if len(words) != 81:
        raise ValueError('actions plan size (favorites)')
    return struct.pack(f'<{ACTIONS_WORDS}I', *words, *[0] * (ACTIONS_WORDS - len(words)))


# M53 (x100t_fx_manage, STATE + 0x2a00, 128 words): DUPLICATE RECIPE (words 0-63) and DELETE RECIPE (64-127), each its
# node, its title, question and note text addresses, its confirmation text pairs (4-23), its SHOOTING list pair (24, 25)
# and record (26-33), its choice list (34); the mod's report from word 40 (zero here).
MANAGE_WORDS = 128
UPDATE_WORDS = 64      # M64: UPDATE RECIPE's block at STATE + 0x1400, the same 64-word layout as one manage row


def manage_block(row, menu):
    """One action row's 48 words: node, title, question and note texts, up to ten text pairs, list pair, record,
    children."""
    address = lambda ident: menu.text_base + (ident - film_menu.TEXT_LAST - 1) * film_menu.TEXT_STRIDE
    pairs = list(row['pairs'])
    if len(pairs) > 20:
        raise ValueError('at most ten texts per action')
    block = [row['node'], address(row['title']), address(row['question']), address(row['note'])]
    block += pairs + [0] * (20 - len(pairs)) + list(row['pair']) + list(row['record']) + [row['children']]
    if len(block) != 35:
        raise ValueError('manage plan size')
    return block + [0] * (48 - len(block))


def manage_plan(menu):
    """DUPLICATE RECIPE and DELETE RECIPE (M53), 64 words each at STATE + 0x2a00."""
    manage = fx_menu.TABLE.get('manage')
    if not manage or menu is None:
        return bytes(4 * MANAGE_WORDS)
    words = []
    for row in manage[:2]:
        block = manage_block(row, menu)
        creative = fx_menu.TABLE.get('creative')
        if not words and creative:      # M56: CREATIVE EFFECTS' list pair and record, words 48-57 (the mod lists it last)
            block += list(creative['pair']) + list(creative['record'])
        words += block + [0] * (64 - len(block))
    return struct.pack(f'<{MANAGE_WORDS}I', *words, *[0] * (MANAGE_WORDS - len(words)))


def update_plan(menu):
    """M64 UPDATE RECIPE's row, the third manage row, in its own 64 words at STATE + 0x1400."""
    manage = fx_menu.TABLE.get('manage')
    if not manage or len(manage) < 3 or menu is None:
        return bytes(4 * UPDATE_WORDS)
    block = manage_block(manage[2], menu)
    return struct.pack(f'<{UPDATE_WORDS}I', *block, *[0] * (UPDATE_WORDS - len(block)))


SELECT_WORDS = 128     # M67: UNSELECT RECIPE (words 0-63) and COMPARE WITH CURRENT (64-127) at STATE + 0x1800


def select_plan(menu):
    """M67 UNSELECT RECIPE and COMPARE WITH CURRENT, the manage layout, 64 words each at STATE + 0x1800."""
    select = fx_menu.TABLE.get('select')
    if not select or menu is None:
        return bytes(4 * SELECT_WORDS)
    words = []
    for row in select:
        block = manage_block(row, menu)
        words += block + [0] * (64 - len(block))
    return struct.pack(f'<{SELECT_WORDS}I', *words, *[0] * (SELECT_WORDS - len(words)))


def install_layout(code_bytes):
    """M51: every candidate-region allocation of this install (adapter, menu data, mod image, STATE blocks), checked
    against its region; LayoutError stops the install before anything is written. Kept for the run report."""
    image = json.loads((WORK / 'layout.json').read_text())
    adapter = json.loads((BUILD / 'manifest.json').read_text()).get('size')
    menu = film_menu.CARD_PLAN.get('menu')
    layout = memory_layout.full_layout(image, adapter, getattr(menu, 'cursor', None) if menu is not None else None)
    if image['bytes'] != code_bytes:
        raise memory_layout.LayoutError('image size differs from the built file')
    LAYOUT.clear()
    LAYOUT.update(layout)
    (WORK / 'install-layout.json').write_text(json.dumps(layout, indent=1))
    return layout


LAYOUT = {}


def textured(board, deviation):
    """Stand-in for a detailed scene: white luma noise written before the seam, by the host."""
    rows = np.frombuffer(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT)), np.uint8).reshape(HEIGHT, PITCH).copy()
    rng = np.random.default_rng(7)
    luma = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
    for sample in (0, 1):
        noise = rng.normal(0, deviation, (HEIGHT, WIDTH // 2))
        luma[:, :, sample] = np.clip(luma[:, :, sample] + noise, 0, 255).astype(np.uint8)
    board.write_memory(PLANE, rows.tobytes())


def encode_record(board):
    """The primary request after its encode: attempts, per-attempt history and result."""
    words = struct.unpack('<8I', bytes(board.inspect_memory(PRIMARY, 32)))
    history = struct.unpack('<32i', bytes(board.inspect_memory(PRIMARY + 0x20, 128)))
    channel = struct.unpack('<8I', bytes(board.inspect_memory(PRIMARY + 0xa0, 32)))
    attempts = struct.unpack('<i', struct.pack('<I', words[1]))[0]
    return dict(attempts=attempts, index=words[2], history=[list(history[i:i + 2]) for i in range(0, 2 * (words[2] + 1), 2)],
                capacity=channel[4], bound=channel[5], produced=channel[6], error=channel[7])


def flat(entries):
    for entry in entries:
        yield entry
        yield from flat(entry.get('children', []))


def lamps(board, output):
    """Clipped round lamps on the darkened plane, so highlights have a dark surround. Saved for the oracle."""
    rows = np.frombuffer(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT)), np.uint8).reshape(HEIGHT, PITCH).copy()
    packed = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
    packed[:, :, :2] = packed[:, :, :2] // 3
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH // 2]
    for cy, cx, radius in ((800, 700, 40), (1600, 1200, 90), (2500, 1900, 25), (1000, 2000, 60)):
        inside = (yy - cy) ** 2 + (2 * xx - 2 * cx) ** 2 < radius ** 2
        packed[inside, 0] = packed[inside, 1] = 255
        packed[inside, 2] = packed[inside, 3] = 128
    board.write_memory(PLANE, rows.tobytes())
    (output / 'before.bin').write_bytes(rows.tobytes())


def shot(rec, meter, after=14, texture=0, lamp_output=None, chart_output=None):
    contact(rec, S1, PRESSED)
    meter.run(2.5)
    contact(rec, S2, PRESSED)
    if chart_output is not None:
        # M45: the chart into the plane stock's primary request names, active bytes only, with the bytes around it
        # observed unchanged (chart_route.py); refuses rather than guessing an address.
        entered = lambda: u32(rec.board, STATE + 4 * FIELDS.index('entered'))    # the pass's own primary counter
        evidence = chart_route.inject(rec.board, run_to_warp(rec.board, 3), entered)
        with open(chart_output / 'chart-route.jsonl', 'a') as log:
            log.write(json.dumps(evidence) + '\n')
    elif texture:
        run_to_warp(rec.board, 3)
        textured(rec.board, texture)
    elif lamp_output:
        run_to_warp(rec.board, 3)
        if isinstance(lamp_output, Path) and lamp_output.is_file():
            rec.board.write_memory(PLANE, lamp_output.read_bytes())
        else:
            lamps(rec.board, lamp_output)
    else:
        meter.run(0.3)
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    meter.run(after)


def recipe_card(files):
    """A freshly formatted card with the given files, as a person would prepare one on a computer."""
    from fujimod.emulator.media import format_card
    from .film_bracket_failure import CARD_SECTORS, CLUSTER_SECTORS
    entries = [(path, text.encode()) for path, text in files.items()]
    return format_card(entries, sectors=CARD_SECTORS, sectors_per_cluster=CLUSTER_SECTORS, max_dirty_sectors=400_000).to_bytes()


def swap_film_matrix(board, value):
    """Test: exchange the red and blue rows of one film's matrix in the live table, as an editor would change it."""
    table = int(json.loads((BUILD / 'manifest.json').read_text())['symbols']['film_recipes'], 0)
    at = table + (value - FIRST_ADDED_FILM) * 116
    rows = bytes(board.inspect_memory(at, 18))
    board.write_memory(at, rows[12:18] + rows[6:12] + rows[0:6])


def to_row(rec, row):
    """Move stock's cursor to a row, reading the cursor rather than counting presses."""
    for _ in range(24):
        now = cursor(rec)
        if now == row:
            return
        rec.tap('DOWN' if now < row else 'UP', 0.5)
    raise RuntimeError(f'Row {row} not reached')


def card_capacity(manifest):
    """Card films the adapter build holds: its table runs up to the valid word."""
    symbols = {name: int(value, 0) for name, value in manifest['symbols'].items()}
    return (symbols['film_card_valid'] - symbols['film_card_recipes']) // 116


def reload(board):
    """Test: ask for the whole load again, as at install, and report what it found."""
    before = store(board)['loads']
    board.write_memory(STATE + 0x540, struct.pack('<I', 1))
    for _ in range(400):
        board.run(500_000)
        if store(board)['loads'] > before:
            break
    words = store(board)
    return dict(loads=words['loads'], directory=words['directory'], card_valid=card_valid(board), recipe_status=words['recipe_status'],
                state=words['state'], card=CardFiles.for_board(board).state(), instructions=board.instructions)


def card_valid(board):
    manifest = json.loads((BUILD / 'manifest.json').read_text())
    return u32(board, int(manifest['symbols']['film_card_valid'], 0))


def pick_film(rec, value):
    """Choose a film in the native picker, which opens on the current film."""
    order = film_assets.picker_order(film_assets.load())
    # Loaded card films follow, in slot order.
    order += [film_assets.CARD_FIRST + index for index in range(film_assets.CARD_COUNT) if card_valid(rec.board) >> index & 1]
    now = modes(rec.board)['fsim']
    rec.open_menu()
    rec.tap('LEFT')
    to_row(rec, 0)
    rec.tap('RIGHT')
    navigate_to_film_row(rec)
    rec.tap('EXE_M')
    for _ in range((order.index(value) - order.index(now)) % len(order)):
        rec.tap('DOWN', 0.5)
    rec.tap('EXE_M')
    leave_menu(rec)
    hold(rec.board, 2)
    if modes(rec.board)['fsim'] != value:
        raise RuntimeError(f'Film {value} not reached')


RECIPE_SAVE_STATE = 3        # M50: the store's state while a recipe file is saved (x100t_fx_settings.c SAVING_RECIPE)


def cut_save(rec, instructions, state=2):
    """Press OK and stop the machine that many instructions into the settings write (state 2) or a recipe file save
    (state 3), as a power cut would."""
    board = rec.board
    rec.keys.set_key('EXE_M', True)
    for step in range(40_000):
        board.run(5_000)
        if store(board)['state'] == state:
            break
    else:
        raise ValueError('Settings write never started' if state == 2 else 'Recipe save never started')
    board.run(instructions)
    words = store(board)
    return dict(steps=step, state=words['state'], saves=words['saves'], card=CardFiles.for_board(board).state())


def card_for(args):
    """The card image a run starts with, from its arguments."""
    source = args.media
    card_bytes = (source / 'card.bin').read_bytes() if source else CARD.read_bytes()
    if args.recipe_card:
        card_bytes = recipe_card(json.loads(args.recipe_card.read_text()))
    if args.card_from:
        card_bytes = (args.card_from / 'card.bin').read_bytes()
    if args.big_card:
        card_bytes = filled_card(1024 * 1024 * 1024, 400_000)[0]
    if args.full_card:
        card_bytes = filled_card(0, 400_000)[0]
    if args.card_budget is not None:
        card_bytes = rebind_card_budget(card_bytes, args.card_budget)
    return card_bytes


def rebind_card_budget(card_bytes, sectors):
    """M60 (X100T_M60_RAW_CARD_PERSISTENCE.md): the same medium with another sparse allocation budget.

    The budget is the host's limit on nonzero sectors it keeps in memory, recorded in the saved medium as `max_dirty`.
    It is not the card's capacity, partition or free space, which stay unchanged, as do every sector and the
    revision (FujiMod's Card::set_allocation_limit). The emulator re-validates the result: a budget outside
    1..2^21 sectors or smaller than the retained data is refused, and writes past the card's sectors stay refused."""
    from fujimod._native import emulator as native
    saved = json.loads(card_bytes)
    if set(saved) != {'sectors', 'max_dirty', 'data', 'revision'} or len(saved['data']) > sectors:
        raise ValueError('card budget: not a saved sparse medium, or smaller than its retained data')
    before = native.CardMedium.restored(card_bytes)
    saved['max_dirty'] = sectors
    rebound = json.dumps(saved, separators=(',', ':')).encode()
    after = native.CardMedium.restored(rebound)
    if after.tree() != before.tree() or after.revision != before.revision or after.sectors != before.sectors:
        raise ValueError('card budget: the rebound medium differs')
    return rebound


def settings_for(args):
    """Install settings from a run's arguments."""
    settings = dict(effect=args.effect, blue=args.blue, strength=STRENGTHS[args.strength], size=SIZES[args.size], seed=args.seed, order=args.order,
                    cache=args.cache)
    settings['raise'] = args.raise_percent
    settings['halo'], settings['halo_color'] = args.halo, args.halo_color
    settings['lease_mode'], settings['seed_mode'] = args.lease_mode, args.seed_mode
    if args.words:
        settings['words'] = [[int(a, 16), int(v, 16)] for a, v in json.loads(args.words.read_text())]
    settings['native'] = args.native
    settings['corrupt'] = args.corrupt
    return settings


def drive(rec, card, report, script):
    """Run a still_effects key script; tokens are described in custom_run."""
    board = rec.board
    for index, key in enumerate(script.split()):
        if key == 'OPEN':
            rec.open_menu()
        elif key == 'FILMROW':
            navigate_to_film_row(rec)
        elif key == 'SHOW':
            rec.capture(f'drive-{index:02d}')
        elif key.startswith('SHOW:'):         # M87: a named picture, for the same step repeated between shots
            rec.capture(key[5:])
        elif key.startswith('WAIT'):
            hold(board, float(key[4:]))
        elif key == 'HEAP':
            # Read only (M80, X100T_M80_RUNTIME_MEMORY.md): the stock heap break word and the untouched span above it to
            # the heap limit (X100T_MEMORY_SAFETY.md), and the lease group's reservation bytes, at this point of the run.
            brk = u32(board, HEAP_BREAK)
            report.setdefault('heap', []).append(dict(index=index, break_=hex(brk), top_span=HEAP_LIMIT - brk,
                                                      group=bytes(board.inspect_memory(RECORD_STATE + 4 + 0x22 * 26, 26)).hex(),
                                                      menu_active=board.inspect_memory(rec.menu_active, 1)[0]))
        elif key == 'STATE':
            report.setdefault('states', []).append(dict(index=index, menu_active=board.inspect_memory(rec.menu_active, 1)[0], **modes(board)))
        elif key == 'SLOTS':
            # Read only (M37): the film bytes stock's profile reader 0x8a35b8 returns for setting 0x193 (handler 0x8a5cf0):
            # the live set at 0xc97ae4 + 0xf7, slots C1-C7 at 0xc97ae4 + slot * 0x100 + 0xf5a.
            report.setdefault('slots', []).append(dict(
                index=index, live=board.inspect_memory(PROFILE_BASE + 0xf7, 1)[0], fsim=modes(board)['fsim'],
                menu_active=board.inspect_memory(rec.menu_active, 1)[0],
                slots=[board.inspect_memory(PROFILE_BASE + slot * 0x100 + 0xf5a, 1)[0] for slot in range(7)]))
        elif key.startswith('CALLS:'):
            # Read only (M46): record calls reaching the given entry points (CALLS:addr[,addr...]) until CALLS_STOP, with
            # r0-r3 and the return address, summarized. Nothing feeds back into emulation.
            from fujimod.emulator import registers as REG
            points = [int(v, 16) for v in key[6:].split(',')]
            call_log = dict(begin=index, points=[hex(p) for p in points], calls={})
            call_regs = [REG.R0, REG.R1, REG.R2, REG.R3, REG.LR]

            def observe(cpu, core, pc, log=call_log):
                r0, r1, r2, r3, lr = (cpu.reg_read(x) for x in call_regs)
                k = '%#x lr=%#x r0=%#x r1=%#x r2=%#x r3=%#x' % (pc, lr & ~1, r0, r1, r2, r3)
                log['calls'][k] = log['calls'].get(k, 0) + 1
            board.instruction_observer = observe
            for core in range(len(board.cpus)):
                board._native.instruction_points(core, points)
            report.setdefault('call_logs', []).append(call_log)
        elif key == 'CALLS_STOP':
            for core in range(len(board.cpus)):
                board._native.instruction_points(core, [])
            board.instruction_observer = None
            report['call_logs'][-1]['end'] = index
        elif key.startswith('WATCH:'):
            # Read only (M45): record CPU accesses to the given spans (WATCH:start:end[,start:end...]) until WATCH_STOP,
            # summarized by PC and kind. Nothing feeds back into emulation.
            spans = [tuple(int(v, 16) for v in pair.split(':')) for pair in key[6:].split(',')]
            board._native.memory_watch_begin(spans, limit=2_000_000)
            report.setdefault('watches', []).append(dict(begin=index, spans=[[hex(a), hex(b)] for a, b in spans]))
        elif key == 'WATCH_STOP':
            watch_state = board._native.memory_watch_state()
            board._native.memory_watch_end()
            by_pc = {}
            for r in watch_state['records']:
                k = '%s %s' % (hex(r['pc']) if r['pc'] is not None else None, r['source'])
                entry = by_pc.setdefault(k, dict(count=0, addresses=set()))
                entry['count'] += 1
                entry['addresses'].add(hex(r['physical']))
            report['watches'][-1].update(end=index, violation=watch_state['violation'], records=len(watch_state['records']),
                                          by_pc={k: dict(count=v['count'], addresses=sorted(v['addresses'])[:16]) for k, v in by_pc.items()})
        elif key == 'WATCH_ROWS':
            # Read only (M38): watch CPU reads of the mod's picker tables (children and records, from the card plan at
            # STATE + 0x1000) until WATCH_END. The records are summarized; nothing feeds back into emulation.
            plan = struct.unpack('<33I', bytes(board.inspect_memory(STATE + 0x1000, 33 * 4)))
            tables = [plan[1 + 4 * t:5 + 4 * t] for t in range(plan[0])]
            spans = []
            for children, records, count, _ in tables:
                rows = count + 1 + film_assets.CARD_COUNT
                spans += [(children, children + rows * 8), (records, records + rows * film_menu.RECORD_WORDS * 4)]
            board._native.memory_watch_begin(spans, limit=4_000_000)
            row_watch = dict(index=index, tables=[[hex(v) for v in t[:3]] for t in tables], spans=spans, lookups={},
                             slot_icons={}, icon_draws={})
            from fujimod.emulator import registers as REG
            lookup_regs = [REG.R0, REG.R1, REG.R2, REG.R3, REG.LR]
            returns = {site + 4: slot for slot, site in enumerate(SLOT_ICON_SITES)}

            def lookup(cpu, core, pc, w=row_watch):
                r0, r1, r2, r3, lr = (cpu.reg_read(x) for x in lookup_regs)
                if pc == MENU_RECORD_LOOKUP and r1 == 0x193:             # the film simulation setting
                    k = 'lr=%#x menu=%#x value=%d word=%d' % (lr & ~1, r0, r2, r3)
                    w['lookups'][k] = w['lookups'].get(k, 0) + 1
                elif pc in returns:         # the icon the slot list's lookup returned (0: stock draws none)
                    k = 'C%d icon=%#x' % (returns[pc] + 1, r0)
                    w['slot_icons'][k] = w['slot_icons'].get(k, 0) + 1
                elif pc == SLOT_ICON_DRAW:  # stock's draw call: row r1, icon r2
                    k = 'row%d icon=%#x' % (r1 if r1 < 0x80 else r1 - 0x100000000, r2)
                    w['icon_draws'][k] = w['icon_draws'].get(k, 0) + 1
            board.instruction_observer = lookup
            for core in range(len(board.cpus)):
                board._native.instruction_points(core, [MENU_RECORD_LOOKUP, SLOT_ICON_DRAW, *returns])
        elif key == 'WATCH_END':
            watch_state = board._native.memory_watch_state()
            board._native.memory_watch_end()
            for core in range(len(board.cpus)):
                board._native.instruction_points(core, [])
            board.instruction_observer = None
            reads = {}
            for r in watch_state['records']:
                if not r['source'].endswith('read'):
                    continue
                spans = row_watch['spans']
                for t, (children, records) in enumerate(zip(spans[0::2], spans[1::2])):
                    a = r['physical']
                    if children[0] <= a < children[1]:
                        where = ('children', t, (a - children[0]) // 8, (a - children[0]) % 8)
                    elif records[0] <= a < records[1]:
                        where = ('records', t, (a - records[0]) // (film_menu.RECORD_WORDS * 4), (a - records[0]) % (film_menu.RECORD_WORDS * 4))
                    else:
                        continue
                    pc = hex(r['pc']) if r['pc'] is not None else None
                    entry = reads.setdefault(pc, dict(count=0, where={}))
                    entry['count'] += 1
                    label = '%s t%d row%d +%d' % where
                    entry['where'][label] = entry['where'].get(label, 0) + 1
            report.setdefault('row_watch', []).append(dict(begin=row_watch['index'], end=index, tables=row_watch['tables'],
                                                           violation=watch_state['violation'],
                                                           records=len(watch_state['records']), reads=reads,
                                                           lookups=row_watch['lookups'], slot_icons=row_watch['slot_icons'],
                                                           icon_draws=row_watch['icon_draws']))
        elif key == 'CPU':
            samples = []
            for _ in range(40):
                board.run(137_000)
                samples.append(json.loads(json.dumps(board.state(), default=str)))
            report.setdefault('cpu', []).append(samples)
        elif key.startswith('DIAL'):
            rec.keys.rotate('command_dial', int(key[4:]))
            hold(board, 1)
        elif key.startswith('SWAPRB'):
            swap_film_matrix(board, int(key[6:]))
        elif key.startswith('ULTRA'):
            # M58 test control: x100t_fx_quality word 0 (1 arms ULTRAFINE for the next primaries, 0 stock)
            board.write_memory(STATE + QUALITY_AT, struct.pack('<I', int(key[5:], 0)))
        elif key.startswith('LEAKS'):
            # M54 test control: the LIGHT LEAKS setting word (leaks | color << 4 | expired << 8), x100t_fx word 120
            board.write_memory(STATE + 4 * 120, struct.pack('<I', int(key[5:], 0) | 0x80000000))   # M55: an override
        elif key == 'CURSOR':
            report.setdefault('cursors', []).append(cursor(rec))    # M54: the menu cursor byte, for navigation checks
        elif key.startswith('ROW'):
            to_row(rec, int(key[3:]))
        elif key.startswith('FILM') and key != 'FILMROW':
            pick_film(rec, int(key[4:]))
        elif key == 'EXIT':
            leave_menu(rec)
            hold(board, 1)
        elif key == 'RELOAD':
            # Test: the whole card load again (as --reload), then the pickers it published.
            report.setdefault('reloads', []).append(reload(board))
            report.setdefault('reload_pickers', []).append(pickers(board))
        elif key == 'PLAYBACK':
            rec.tap('K_PLAY', 4)
        elif key == 'EJECT':
            card.set_inserted(False)
            try:
                hold(board, 2.0)
            except NativeError as error:
                report['eject'] = str(error)
                return
        elif key == 'LOCK':
            # Test (M64): the card's write-protect contact set while it stays inserted (an external input, as
            # --locked-card sets it at boot, where stock's menu then does not open: run m50-save-locked).
            board._native.card_contacts(card.name, True, True)
            hold(board, 1.0)
        elif key.startswith('CUT'):
            report['cut'] = cut_save(rec, int(key[3:]))
        elif key.startswith('RCUT'):
            # Test (M50): OK on SAVE CURRENT SETTINGS's confirmation, then a power cut that many instructions into the
            # recipe file save (store state 3).
            report['cut'] = cut_save(rec, int(key[4:]), RECIPE_SAVE_STATE)
        elif key == 'HALF':
            contact(rec, S1, PRESSED)
            hold(board, 0.6)
            contact(rec, S1, RELEASED)
            hold(board, 1.0)
        elif key.startswith('BURST'):
            # M59: a continuous-drive shot: half press, then the full press held for the given seconds, then 14 s to
            # let the card writes finish. Native contacts only; nothing is read back into emulation.
            contact(rec, S1, PRESSED)
            hold(board, 2.5)
            contact(rec, S2, PRESSED)
            hold(board, float(key[5:]))
            contact(rec, S2, RELEASED)
            contact(rec, S1, RELEASED)
            hold(board, 14)
        else:
            rec.tap(key, 0.8)


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--strength', default='off', choices=tuple(STRENGTHS))
    parser.add_argument('--size', default='small', choices=tuple(SIZES))
    parser.add_argument('--effect', type=int, default=0)
    parser.add_argument('--blue', type=int, default=0)
    parser.add_argument('--order', type=int, default=0, help='0 color then grain, 1 grain then color')
    parser.add_argument('--seed', type=lambda v: int(v, 0), default=DEFAULT_SEED)
    parser.add_argument('--raise-percent', type=int, default=0)
    parser.add_argument('--shots', type=int, default=1)
    parser.add_argument('--cache', type=int, default=2, choices=(0, 1, 2), help='0 uncached alias, 1 set/way, 2 stock entry')
    parser.add_argument('--control', action='store_true', help='no patches at all')
    parser.add_argument('--drive', default='', help='keys before shooting')
    parser.add_argument('--film', type=int, help='native value, with the film adapter')
    parser.add_argument('--media', type=Path)
    parser.add_argument('--save-plane', action='store_true')
    parser.add_argument('--after', type=float, default=14)
    parser.add_argument('--big-card', action='store_true')
    parser.add_argument('--full-card', action='store_true', help='a valid card with no free clusters')
    parser.add_argument('--no-card', action='store_true')
    parser.add_argument('--recipe-card', type=Path, help='JSON of card paths to text: a new card holding those files')
    parser.add_argument('--dial', action='store_true', help='the provisional command dial of dial_probe')
    parser.add_argument('--locked-card', action='store_true')
    parser.add_argument('--card-from', type=Path, help='this media card, with the camera memory of --media')
    parser.add_argument('--card-budget', type=int, help='sparse allocation budget in sectors for the starting card (M60)')
    parser.add_argument('--corrupt', action='store_true', help='test: damage the loaded record')
    parser.add_argument('--save-media', action='store_true')
    parser.add_argument('--native', action='store_true', help='native rows and card settings, with the film menu')
    parser.add_argument('--no-load', action='store_true')
    parser.add_argument('--words', type=Path, help='JSON pairs of stock register address and value')
    parser.add_argument('--peek', type=Path, help='JSON pairs of address and length read after the run (read only)')
    parser.add_argument('--scan-exif', action='store_true',
                        help='M49, read only: after the run, list every Exif APP1 header found in emulated DRAM')
    parser.add_argument('--watch-ranges', type=Path, help='JSON [[start, end], ...]: RAM write watch from the first instruction (read only)')
    parser.add_argument('--watch-bank', action='store_true', help='record still-engine register writes through the shot')
    parser.add_argument('--watch-writes', action='store_true', help='every register written through the shot, with its distinct values')
    parser.add_argument('--halt', action='store_true', help='then idle to stock auto power-off')
    parser.add_argument('--lease-mode', type=int, default=0, help='1 no slot, 2 stale handle, 3 concurrent lease')
    parser.add_argument('--seed-mode', type=int, default=0, help='1 seed from the stock tick, 2 from stock clock (also with --seed 0)')
    parser.add_argument('--host-plane', type=Path, help='plane file written by the host before the seam')
    parser.add_argument('--halo', type=int, default=0, help='0 off, 1 weak, 2 medium, 3 strong')
    parser.add_argument('--halo-color', type=int, default=0, help='0 warm, 1 neutral, 2 red')
    parser.add_argument('--lamps', action='store_true', help='host draws clipped lamps on dark ground before the seam')
    parser.add_argument('--chart', action='store_true', help='M44: host writes the reference chart (test_chart.py) before the seam')
    parser.add_argument('--film-scene', type=float, help='M45: the camera-side reference scene (test_chart.film_scene) at this brightness scale')
    parser.add_argument('--watch-pass', action='store_true', help='record device register traffic around the pass')
    parser.add_argument('--live-snapshot', action='store_true', help='M53: --save-media without stock power-off (settings not yet persisted)')
    parser.add_argument('--between', default='', help='keys after the first shot')
    parser.add_argument('--face-empty', action='store_true', help="Jake's declared face result, needed for bracket frames")
    parser.add_argument('--texture', type=float, default=0, help='white luma noise sd written before the seam')
    parser.add_argument('--reload', type=int, default=0, help='test: run the whole settings and card film load again this many times')
    parser.add_argument('--card-fault', type=Path, help='test: JSON list of card data faults injected just before the first load')
    return parser


def main():
    args = make_parser().parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty' if args.face_empty else None
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    source = args.media
    card_bytes = card_for(args)
    if args.dial:
        power_cycle.second_boot = dial_probe.second_boot
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, card_bytes, scale=1.0,
                      scene=test_chart.film_scene(scale=args.film_scene) if args.film_scene else None)
    board = rec.board
    if args.watch_ranges:
        # Read-only RAM write watch from the first instruction; reported at the end, never fed back into emulation.
        watch_ranges = [tuple(int(v, 0) for v in pair) for pair in json.loads(args.watch_ranges.read_text())]
        board._native.memory_watch_begin(watch_ranges, limit=2_000_000)
    if args.dial:
        rec.keys.document['facts']['controls']['value']['controls']['command_dial'] = dial_probe.control(1)
    card = CardFiles.for_board(board)
    if args.no_card:
        card.set_inserted(False)
    if args.locked_card:
        board._native.card_contacts(card.name, True, True)
    report = dict(failure=None, arguments={key: str(value) for key, value in vars(args).items()}, shots=[])
    report['emulator'] = emulator_identity.identity()        # M40: the verified emulator this run used
    settings = settings_for(args)
    if args.native:
        film_menu.EXTRA_ROWS = fx_menu.plan
    if args.film is not None or args.native:
        boot_install(rec, json.loads((BUILD / 'manifest.json').read_text()), BUILD, film_list(10 + film_assets.CARD_COUNT), report)
    board.run(150_000_000)
    if args.native:
        capacity = card_capacity(json.loads((BUILD / 'manifest.json').read_text()))
        if capacity != film_assets.CARD_COUNT:
            raise ValueError(f'Adapter build holds {capacity} card films, the plan {film_assets.CARD_COUNT}')
    if args.native and not args.control:
        if args.card_fault:
            for fault in json.loads(args.card_fault.read_text()):
                board._native.card_data_fault(card.name, json.dumps(fault))
        report['code_bytes'], symbols = install(board, settings)
        report['memory_layout'] = {r['name']: dict(start=r['start'], used=r['used'], headroom=r['headroom']) for r in LAYOUT.get('regions', [])}
        report['halo_tables'] = symbols['x100t_halo_tables']
        board.run(40_000_000)
        report['loaded'] = store(board)
        report['loaded']['card_valid'] = card_valid(board)
        if args.card_fault:
            report['card_after_load'] = card.state()
        for _ in range(args.reload):
            report.setdefault('reloads', []).append(reload(board))
        report['hook_words'] = {site: u32(board, site) for site in (COMMIT_SITE, TRANSLATE, ROW_SITE, VALUE_SITE, *ITEM_SITES, *SLOT_ICON_SITES, *TAB_COUNT_SITES, *TAB_DRAW_SITES, TITLE_GRID_SITE, PAGE_VALUE_SITE, OK_POPUP_SITE, SCREEN_GROUP_SITE, PROFILE_COPY, *[row[2] for row in PROFILE_OBSERVERS], SETTING_READ, SETTING_WRITE, SETTING_APPLY, *(PLAYBACK_SITES if PLAYBACK else ()), *(RAF_SITES if RAF_GEOMETRY else ()), *(FRAMING_SITES if FRAMING else ()), *(PHONE_SITES if PHONE_COPY else ()), *(ICON_SITES if PLAYBACK_ICONS else ()), *((PHOTO_SITE,) if PHOTO_RECORD else ()), *((shooting_menu.DEVELOP_CALL,) if CUSTOM_BKT or shooting_menu.FILM_ROLL else ()))}
    if args.film is not None:
        from .film_menu_run import choose
        choose(rec, film_assets.picker_order(film_assets.load()).index(args.film), 'DOWN', args.output, 'select')
        report['film'] = modes(board)
    keys = lambda script: drive(rec, card, report, script)

    keys(args.drive)
    between = args.between.split('|')
    meter = Meter(board)
    report['continuous_word'] = u32(board, 0xca2704 + 0x0c)
    report['ui_settings'] = bytes(board.inspect_memory(0xca2704, 0x800)).hex()
    if not args.control and not args.native:
        report['code_bytes'], symbols = install(board, settings)
        report['memory_layout'] = {r['name']: dict(start=r['start'], used=r['used'], headroom=r['headroom']) for r in LAYOUT.get('regions', [])}
        report['halo_tables'] = symbols['x100t_halo_tables']
    if args.watch_pass:
        board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=8_000_000)
    if args.watch_bank:
        board.begin_mmio_watch((MmioWindow(0xfff40000, 0xfff48000),), limit=2_000_000)
    if args.watch_writes:
        try:
            board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=8_000_000)
        except NativeError:
            # The boot's own watch has served its purpose by now.
            report['earlier_watch_rows'] = len(board.end_mmio_watch())
            board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=8_000_000)
    try:
        for index in range(args.shots):
            shot(rec, meter, args.after, args.texture, args.host_plane or (args.output if args.lamps else None),
                 args.output if args.chart else None)
            row = dict(index=index, plane=plane_digest(board), modes=modes(board), encode=encode_record(board))
            if not args.control:
                row['state'] = state(board)
            report['shots'].append(row)
            print(json.dumps({key: value for key, value in row.items() if key != 'state'})[:200], flush=True)
            if index < len(between):
                keys(between[index])
        if args.watch_writes:
            seen = {}
            for row in board.end_mmio_watch():
                if row.operation.value == 'write':
                    seen.setdefault(row.address, {}).setdefault(row.value, 0)
                    seen[row.address][row.value] += 1
            (args.output / 'writes.json').write_text(json.dumps({hex(key): {hex(value): count for value, count in sorted(values.items())[:64]} for key, values in sorted(seen.items())}))
        if args.watch_bank:
            bank = {}
            for row in board.end_mmio_watch():
                if row.operation.value == 'write':
                    values = bank.setdefault(hex(row.address), [])
                    if not values or values[-1] != hex(row.value):
                        values.append(hex(row.value))
            (args.output / 'bank.json').write_text(json.dumps({key: value[:12] for key, value in bank.items()}))
        if args.watch_pass:
            rows = board.end_mmio_watch()
            first, last = meter.rows[0]['start_ticks'], meter.rows[0]['end_ticks']
            blocks, stills = {}, []
            for row in rows:
                if first <= row.tick <= last and row.operation.value == 'write':
                    block = hex(row.address & 0xfffff000)
                    blocks[block] = blocks.get(block, 0) + 1
                if row.operation.value == 'write' and row.address in (0xfff65010, 0xfff62100):
                    stills.append([hex(row.address), hex(row.value), row.tick])
            report['during_pass'] = dict(window=[first, last], rows=len(rows), write_blocks=blocks, source_writes=stills)
        if args.save_plane:
            (args.output / 'plane.bin').write_bytes(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT)))
        photos = [] if args.no_card or 'cut' in report else saved(board, args.output)
        report['photos'] = photos
        medium = CardFiles.for_board(board).medium()
        for photo in photos:
            raf = photo['path'][:-4] + '.RAF'
            if photo['path'].endswith('.JPG') and any(entry['name'] == Path(raf).name for entry in flat(json.loads(medium.tree()))):
                data = bytes(medium.read(raf[2:], max_bytes=64 * 1024 * 1024))
                (args.output / Path(raf).name).write_bytes(data)
                report.setdefault('rafs', []).append(dict(path=raf, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        report['patches'] = [patch_means(args.output / Path(photo['path']).name)[:8] for photo in photos if photo['path'].upper().endswith('.JPG')]
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    report['passes'] = meter.rows
    report['group_after'] = bytes(board.inspect_memory(RECORD_STATE + 4 + 0x22 * 26, 26)).hex()
    report['records_after'] = int.from_bytes(bytes(board.inspect_memory(RECORD_STATE + 0x22fc, 2)), 'little')
    # M53 (X100T_M53_PERSISTENCE.md): stock writes the shooting settings to NAND only in its power-off sequence, so media
    # saved mid-session restore the settings of the media the run started from (build7: ASTIA). --save-media therefore
    # runs stock's power-off first, as --halt does; --live-snapshot keeps the mid-session dump, and a modeled power cut
    # ('cut') is saved where it stopped.
    power_off = args.halt or (args.save_media and not args.live_snapshot and 'cut' not in report)
    if power_off and report['failure'] is None:
        report['halt'] = run_to_halt(rec)
    if args.save_media:
        report['save_point'] = 'after stock power-off' if 'halt' in report else 'cut' if 'cut' in report else 'live snapshot'
        save_media(rec, args.output, report)
    if args.native and not args.control:
        report['hooks'] = {hex(site): u32(board, site) == word for site, word in report['hook_words'].items()}
    report['card'] = card.state()
    if report['card']['present'] and not report['card']['busy']:
        report['card_tree'] = card.tree()
    if not args.control:
        report['state'] = state(board)
        report['store'] = store(board)
    if args.halo and not args.control:
        (args.output / 'halo-tables.bin').write_bytes(bytes(board.inspect_memory(report['halo_tables'], TABLES_BYTES)))
    if args.native and not args.control:
        report['pickers'] = pickers(board)
    if args.watch_ranges:
        watch_state = board._native.memory_watch_state()       # not `state`: that name is the module function used above
        writes = {}
        for r in watch_state['records']:
            if not r['source'].endswith('read'):
                key = '%s %s pc=%s' % (r['source'], hex(r['physical'] & ~0xFFF), hex(r['pc']) if r['pc'] is not None else None)
                writes[key] = writes.get(key, 0) + r['size']
        report['watch'] = dict(ranges=[[hex(a), hex(b)] for a, b in watch_ranges], violation=watch_state['violation'],
                               records=len(watch_state['records']), writes=writes)
    if args.scan_exif:
        report['exif_scan'] = scan_exif(board)
    if args.peek:
        # Read-only inspection after the run has ended; nothing here feeds back into emulation.
        report['peek'] = {hex(address): bytes(board.inspect_memory(address, length)).hex()
                          for address, length in ((int(a, 0), int(n, 0)) for a, n in json.loads(args.peek.read_text()))}
    report.pop('hook_words', None)
    from . import code_buffer_commit
    report['runtime'] = code_buffer_commit.runtime()        # M43: emulator plus the local correction, as run
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({key: report.get(key) for key in ('failure', 'code_bytes', 'passes')})
    print([(photo['bytes'], photo['sha256'][:16]) for photo in report.get('photos', [])])


if __name__ == '__main__':
    main()
