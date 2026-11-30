# SPDX-License-Identifier: GPL-2.0-or-later
"""Compile recovered C on the host and compare it with the stock tables."""
import ctypes
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def library(tmp_path_factory):
    output = tmp_path_factory.mktemp('c') / 'film_path.dll'
    subprocess.run(['clang', '-shared', '-O1', '-o', str(output), str(ROOT / 'recovered/film_path.c')], check=True)
    return ctypes.CDLL(str(output))


def jump_table(image, table, count):
    return [image.u32(image.u32(table + 4 * index)) & 0xff for index in range(count)]


def test_film_index_equals_the_stock_x100t_table(library, x100t):
    stock = jump_table(x100t, 0x10a3cd8, 13)
    assert [library.film_index(value) for value in range(1, 14)] == stock


def test_translated_kind_equals_the_stock_x100t_table(library, x100t):
    stock = jump_table(x100t, 0x10a4934, 13)
    assert [library.translated_kind(value) for value in range(1, 14)] == stock


def test_out_of_range_film_takes_the_stock_default(library):
    assert library.film_index(0) == 0 and library.film_index(14) == 0
