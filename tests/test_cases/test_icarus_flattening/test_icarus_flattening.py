# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause
"""Icarus flattens packed aggregates into 1-D vectors (gh-2595).

test_packed skips Icarus because of this. If a test here fails, Icarus has
started to report packed dimensions, structs, or unions; enable test_packed
for Icarus and remove the matching test here.
"""

from __future__ import annotations

from typing import Any

import cocotb
from cocotb.handle import LogicObject, PackedArrayObject
from cocotb.types import Range

# Name of each packed aggregate in the design and its width in bits.
SIZES = {
    "i_packed": 32,  # logic [7:0][3:0]
    "i_packed_3d": 24,  # logic [1:0][2:0][3:0]
    "i_packed_mixed": 18,  # logic [5:4][0:2][1:-1]
    "i_typedef_3d": 18,  # entry_2d_t [1:0]
    "i_enum_arr2d": 16,  # color_e [1:0][3:0]
    "i_union_arr2d": 128,  # word_u [1:0][3:0]
    "i_pkt_arr2d": 176,  # noc_hdr_t [1:0][3:0]
    "i_cfg": 21,  # packed struct port
    "pkt_var": 22,  # packed struct variable
    "i_word": 16,  # packed union port
}


@cocotb.test
@cocotb.parametrize(name=[cocotb.Param(value=n, name=n) for n in SIZES])
async def packed_aggregate_is_flat_vector(dut: Any, name: str) -> None:
    """A packed aggregate is a 1-D vector of bits with a normalized range"""

    size = SIZES[name]
    handle = getattr(dut, name)
    assert type(handle) is PackedArrayObject
    assert handle.size == size
    assert handle.range == Range(size - 1, "downto", 0)
    assert type(handle[size - 1]) is LogicObject
