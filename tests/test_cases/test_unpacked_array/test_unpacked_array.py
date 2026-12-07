# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause
"""Tests of unpacked arrays (Verilog) and arrays (VHDL)."""

from __future__ import annotations

import os
from typing import Any

import pytest

import cocotb
from cocotb.handle import (
    ArrayObject,
    EnumObject,
    IntegerObject,
    LogicArrayObject,
    LogicObject,
    PackedArrayObject,
    PackedStructObject,
    PackedUnionObject,
)
from cocotb.triggers import Timer
from cocotb.types import LogicArray, Range
from cocotb_tools.sim_versions import VerilatorVersion

SIM_NAME = cocotb.SIM_NAME.lower()
LANGUAGE = os.environ["TOPLEVEL_LANG"].lower().strip()

# Vectors are packed in Verilog; VHDL does not distinguish packed and unpacked.
VectorObject = LogicArrayObject if LANGUAGE == "vhdl" else PackedArrayObject

# Icarus flattens multi-dimensional unpacked arrays and packed dimensions (gh-2595).
ICARUS_FLATTENS = SIM_NAME.startswith("icarus")

# GHDL cannot index the elements of arrays of user-defined array types (gh-2588).
GHDL_NO_ARRAY_INDEX = SIM_NAME.startswith("ghdl")

# Icarus and Verilator before 5.053 flatten packed structs and unions.
FLATTENS_PACKED_STRUCT = ICARUS_FLATTENS or (
    SIM_NAME.startswith("verilator")
    and VerilatorVersion(cocotb.SIM_VERSION) < VerilatorVersion("5.053")
)

xfail_without_packed_indexing = cocotb.xfail(
    SIM_NAME.startswith("verilator")
    and VerilatorVersion(cocotb.SIM_VERSION) < VerilatorVersion("5.048"),
    reason="Verilator does not index packed dimensions over VPI before v5.048",
)

# Questa (VPI/compat mode) is unable to access elements of an unpacked array of
# multi-dimensional packed elements (gh-2605).
QUESTA_VPI_COMPAT = (
    LANGUAGE == "verilog"
    and SIM_NAME.startswith("modelsim")
    and os.getenv("COCOTB__QUESTA_MODE", "compat") == "compat"
)

verilog_only = cocotb.skipif(LANGUAGE != "verilog", reason="Verilog-only object")
vhdl_only = cocotb.skipif(LANGUAGE != "vhdl", reason="VHDL-only object")


RANGES_1D = {
    "7_downto_4": Range(7, "downto", 4),
    "4_to_7": Range(4, "to", 7),
    "3_downto_0": Range(3, "downto", 0),
    "0_to_3": Range(0, "to", 3),
}


@cocotb.test
@cocotb.parametrize(direction=[cocotb.Param(value=d, name=d) for d in RANGES_1D])
@cocotb.xfail(GHDL_NO_ARRAY_INDEX, raises=IndexError)
async def array_1d_of_vectors(dut: Any, direction: str) -> None:
    """Read/write/iterate a 1-D array of vectors for each range direction"""

    i = getattr(dut, f"i_{direction}")
    o = getattr(dut, f"o_{direction}")
    rng = RANGES_1D[direction]

    assert type(i) is ArrayObject
    assert i.range == rng
    assert len(i) == 4
    assert type(i[rng.left]) is VectorObject
    assert i[rng.left].size == 8

    values = [0xF0, 0xE0, 0xD0, 0xC0]
    i.value = values
    await Timer(1)
    assert o.value == values
    assert o[rng.left].value == 0xF0
    assert o[rng.right].value == 0xC0
    # Iteration follows the declared range.
    assert [h.value for h in o] == values

    i[rng.left].value = 0x12
    i[rng.right].value = 0x34
    await Timer(1)
    assert o.value == [0x12, 0xE0, 0xD0, 0x34]


@cocotb.test
@cocotb.xfail(ICARUS_FLATTENS)
@cocotb.xfail(GHDL_NO_ARRAY_INDEX, raises=IndexError)
async def array_2d_of_vectors(dut: Any) -> None:
    """Read/write a 2-D array of vectors with non-zero ranges"""

    i, o = dut.i_2d_ranges, dut.o_2d_ranges

    assert type(i) is ArrayObject
    assert i.range == Range(0, "to", 1)
    assert type(i[1]) is ArrayObject
    assert i[1].range == Range(31, "downto", 28)
    assert type(i[1][29]) is VectorObject
    assert i[1][29].size == 8

    values = [[0xF0, 0xE0, 0xD0, 0xC0], [0xB0, 0xA0, 0x90, 0x80]]
    i.value = values
    await Timer(1)
    assert o.value == values
    assert o[1].value == values[1]
    assert o[0][31].value == 0xF0
    assert o[1][28].value == 0x80

    i[1].value = [0xDE, 0xAD, 0xBE, 0xEF]
    i[0][31].value = 0x0F
    await Timer(1)
    assert o.value == [[0x0F, 0xE0, 0xD0, 0xC0], [0xDE, 0xAD, 0xBE, 0xEF]]


@cocotb.test
@cocotb.xfail(GHDL_NO_ARRAY_INDEX, raises=IndexError)
async def array_1d_of_scalars(dut: Any) -> None:
    """Read/write a 1-D array of scalars"""

    i, o = dut.i_1d, dut.o_1d

    if LANGUAGE == "vhdl":
        # A VHDL array of std_logic is a logic vector.
        assert type(i) is LogicArrayObject
        i.value = LogicArray("101")
        await Timer(1)
        assert o.value == "101"
    else:
        assert type(i) is ArrayObject
        assert type(i[2]) is LogicObject
        i.value = [1, 0, 1]
        await Timer(1)
        assert o.value == [1, 0, 1]

    i[1].value = 1
    await Timer(1)
    assert o[1].value == 1


@cocotb.test
@verilog_only
@cocotb.xfail(ICARUS_FLATTENS)
async def array_2d_of_scalars(dut: Any) -> None:
    """Read/write a 2-D unpacked array of scalars"""

    i, o = dut.i_2d, dut.o_2d

    assert type(i) is ArrayObject
    assert type(i[2]) is ArrayObject
    assert len(i[2]) == 3
    assert type(i[2][0]) is LogicObject

    values = [[1, 0, 1], [0, 1, 0], [1, 1, 0]]
    i.value = values
    await Timer(1)
    assert o.value == values

    i[0][2].value = 0
    await Timer(1)
    assert o[0].value == [0, 1, 0]


@cocotb.test
@verilog_only
@cocotb.xfail(ICARUS_FLATTENS)
async def array_3d_of_scalars(dut: Any) -> None:
    """Read/write a 3-D unpacked array of scalars"""

    i, o = dut.i_3d, dut.o_3d

    assert type(i) is ArrayObject
    assert type(i[2]) is ArrayObject
    assert type(i[2][1]) is ArrayObject
    assert len(i[2][1]) == 3
    assert type(i[2][1][0]) is LogicObject

    values = 3 * [3 * [[1, 0, 1]]]
    i.value = values
    await Timer(1)
    assert o.value == values

    i[1][2][0].value = 0
    await Timer(1)
    assert o[1][2].value == [1, 0, 0]


@cocotb.test
@verilog_only
@cocotb.xfail(QUESTA_VPI_COMPAT, raises=IndexError)
@cocotb.xfail(ICARUS_FLATTENS)
@xfail_without_packed_indexing
async def packed_2d_in_unpacked_1d(dut: Any) -> None:
    """Read/write a 1-D unpacked array of 2-D packed elements"""

    i, o = dut.i_packed_2d_in_1d, dut.o_packed_2d_in_1d

    assert type(i) is ArrayObject
    assert type(i[2]) is PackedArrayObject
    assert i[2].size == 9
    assert type(i[2][1]) is PackedArrayObject
    assert i[2][1].size == 3

    values = [0b101_110_111, 0, 0b000_000_001]
    i.value = values
    await Timer(1)
    assert o.value == values
    assert o[2][1].value == 0b110

    i[0][2].value = 0b111
    await Timer(1)
    assert o[0].value == 0b111_000_001


@cocotb.test
@verilog_only
@cocotb.xfail(ICARUS_FLATTENS)
async def packed_in_unpacked_2d(dut: Any) -> None:
    """Read/write a 2-D unpacked array of packed elements"""

    i, o = dut.i_packed_in_2d, dut.o_packed_in_2d

    assert type(i) is ArrayObject
    assert type(i[2]) is ArrayObject
    assert type(i[2][1]) is PackedArrayObject
    assert i[2][1].size == 3

    values = [[5, 4, 3], [2, 1, 0], [7, 6, 5]]
    i.value = values
    await Timer(1)
    assert o.value == values

    i[1][0].value = 7
    await Timer(1)
    assert o[1].value == [2, 1, 7]


@cocotb.test
@verilog_only
async def unpacked_array_of_enums(dut: Any) -> None:
    """Read/write an unpacked array of packed enums"""

    i, o = dut.i_enum_arr, dut.o_enum_arr

    assert type(i) is ArrayObject
    # Simulators may or may not keep the enum type on the elements.
    assert type(i[3]) in (EnumObject, PackedArrayObject)

    i.value = [3, 2, 1, 0]
    await Timer(1)
    assert o.value == [3, 2, 1, 0]

    i[0].value = 2
    await Timer(1)
    assert o[0].value == 2


@cocotb.test
@verilog_only
@cocotb.xfail(FLATTENS_PACKED_STRUCT)
async def unpacked_array_of_unions(dut: Any) -> None:
    """Read/write an unpacked array of packed unions and their members"""

    i, o = dut.i_union_arr, dut.o_union_arr

    assert type(i) is ArrayObject
    assert type(i[3]) is PackedUnionObject

    i.value = [0x12, 0x34, 0x56, 0x78]
    await Timer(1)
    assert o.value == [0x12, 0x34, 0x56, 0x78]

    i[1].halves.hi.value = 0xA
    await Timer(1)
    assert o[1].raw.value == 0xA6


@cocotb.test
@verilog_only
@cocotb.xfail(FLATTENS_PACKED_STRUCT)
async def unpacked_array_of_structs(dut: Any) -> None:
    """Read/write an unpacked array of packed structs and their members"""

    i, o = dut.i_struct_arr, dut.o_struct_arr

    assert type(i) is ArrayObject
    assert type(i[3]) is PackedStructObject

    i.value = [0x12, 0x34, 0x56, 0x78]
    await Timer(1)
    assert o.value == [0x12, 0x34, 0x56, 0x78]

    i[1].b.value = 0xA
    await Timer(1)
    assert o[1].value == 0x5A
    assert o[1].a.value == 0x5


@cocotb.test
@vhdl_only
@cocotb.xfail(
    SIM_NAME.startswith("ghdl"),
    raises=AttributeError,
    reason="GHDL does not discover multi-index arrays (gh-2587)",
)
async def multi_index_array(dut: Any) -> None:
    """Read/write a VHDL multi-index (2-D) array"""

    i, o = dut.i_2d_multi, dut.o_2d_multi

    assert type(i) is ArrayObject
    assert i.range == Range(0, "to", 1)
    assert type(i[1]) is ArrayObject
    assert i[1].range == Range(2, "to", 4)
    assert type(i[1][3]) is LogicArrayObject

    values = [[1, 2, 3], [4, 5, 6]]
    i.value = values
    await Timer(1)
    assert o.value == values

    i[1][4].value = 0xFF
    await Timer(1)
    assert o[1].value == [4, 5, 0xFF]


@cocotb.test
@vhdl_only
@cocotb.xfail(GHDL_NO_ARRAY_INDEX, raises=IndexError)
async def array_of_integers(dut: Any) -> None:
    """Read/write an array of non-logic elements"""

    i, o = dut.i_int_arr, dut.o_int_arr

    assert type(i) is ArrayObject
    assert type(i[0]) is IntegerObject

    i.value = [1, -2, 3]
    await Timer(1)
    assert o.value == [1, -2, 3]

    i[2].value = 7
    await Timer(1)
    assert o[2].value == 7


@cocotb.test
async def invalid_operations(dut: Any) -> None:
    """Writes of the wrong type or length and invalid indexes raise"""

    with pytest.raises(TypeError):
        dut.i_4_to_7.value = Exception("Exception Object")
    with pytest.raises(ValueError):
        dut.i_3_downto_0.value = [0x70, 0x60, 0x50]
    with pytest.raises(ValueError):
        dut.i_0_to_3.value = [0x40, 0x30, 0x20, 0x10, 0x00]
    with pytest.raises(IndexError):
        dut.i_0_to_3[4]
    with pytest.raises(IndexError):
        dut.i_7_downto_4[3]
