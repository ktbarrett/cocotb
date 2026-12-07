# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause
"""Tests of unpacked structs (Verilog) and records (VHDL)."""

from __future__ import annotations

import os
from typing import Any

import cocotb
from cocotb.handle import (
    ArrayObject,
    HierarchyObject,
    LogicArrayObject,
    LogicObject,
    PackedArrayObject,
)
from cocotb.triggers import Timer
from cocotb.types import Range
from cocotb_tools.sim_versions import VerilatorVersion

SIM_NAME = cocotb.SIM_NAME.lower()
LANGUAGE = os.environ["TOPLEVEL_LANG"].lower().strip()

# Vectors are packed in Verilog; VHDL does not distinguish packed and unpacked.
VectorObject = LogicArrayObject if LANGUAGE == "vhdl" else PackedArrayObject

xfail_verilator_flattens_structs = cocotb.xfail(
    SIM_NAME.startswith("verilator")
    and VerilatorVersion(cocotb.SIM_VERSION) < VerilatorVersion("5.050"),
    raises=AttributeError,
    reason="Verilator before 5.050 doesn't support VPI access to unpacked struct members (gh-1275)",
)
xfail_riviera_struct_ports = cocotb.xfail(
    SIM_NAME.startswith("riviera") and LANGUAGE == "verilog",
    raises=AttributeError,
    reason="Riviera-PRO does not discover unpacked struct ports correctly over VPI (gh-3587, gh-3933)",
)
xfail_ghdl_records = cocotb.xfail(
    SIM_NAME.startswith("ghdl"),
    raises=AttributeError,
    reason="GHDL unable to access record signals (gh-2591)",
)

vhdl_only = cocotb.skipif(LANGUAGE != "vhdl", reason="VHDL-only object")


@cocotb.test
@xfail_verilator_flattens_structs
@xfail_riviera_struct_ports
@xfail_ghdl_records
async def struct_members(dut: Any) -> None:
    """Access, write, and read the members of a struct"""

    i, o = dut.i_rec, dut.o_rec

    assert type(i) is HierarchyObject
    assert set(i._keys()) == {"a", "b"}
    assert type(i.a) is LogicObject
    assert type(i.b) is ArrayObject
    assert i.b.range == Range(0, "to", 2)
    assert type(i.b[1]) is VectorObject

    i.a.value = 1
    i.b.value = [0x01, 0x23, 0x45]
    await Timer(1)
    assert o.a.value == 1
    assert o.b.value == [0x01, 0x23, 0x45]

    i.b[2].value = 0x5A
    await Timer(1)
    assert o.b[2].value == 0x5A


@cocotb.test
@xfail_verilator_flattens_structs
@xfail_riviera_struct_ports
@cocotb.xfail(
    SIM_NAME.startswith("ghdl"),
    raises=IndexError,
    reason="GHDL cannot index the elements of arrays of user-defined types (gh-2588)",
)
async def array_of_structs(dut: Any) -> None:
    """Access, write, and read the members of struct array elements"""

    i, o = dut.i_rec_arr, dut.o_rec_arr

    assert type(i) is ArrayObject
    assert i.range == Range(0, "to", 1)
    assert type(i[1]) is HierarchyObject
    assert type(i[1].b[2]) is VectorObject

    i[0].a.value = 0
    i[0].b[0].value = 0x67
    i[1].a.value = 1
    i[1].b[2].value = 0x55
    await Timer(1)
    assert o[0].a.value == 0
    assert o[0].b[0].value == 0x67
    assert o[1].a.value == 1
    assert o[1].b[2].value == 0x55


@cocotb.test
@xfail_verilator_flattens_structs
@xfail_riviera_struct_ports
@xfail_ghdl_records
async def nested_struct(dut: Any) -> None:
    """Access, write, and read the members of a struct inside a struct"""

    i, o = dut.i_nested, dut.o_nested

    assert type(i) is HierarchyObject
    assert set(i._keys()) == {"inner", "c"}
    assert type(i.inner) is HierarchyObject
    assert type(i.inner.b[0]) is VectorObject
    assert type(i.c) is VectorObject

    i.inner.a.value = 1
    i.inner.b[1].value = 0x77
    i.c.value = 0xA
    await Timer(1)
    assert o.inner.a.value == 1
    assert o.inner.b[1].value == 0x77
    assert o.c.value == 0xA


@cocotb.test
@vhdl_only
# GHDL crashes on record generics (gh-2593).
@cocotb.skipif(SIM_NAME.startswith(("ghdl", "riviera")))
async def record_generics(dut: Any) -> None:
    """Read record and array-of-record generics"""

    assert type(dut.G_REC) is HierarchyObject
    assert type(dut.G_REC.a) is LogicObject
    assert type(dut.G_REC.b[1]) is LogicArrayObject
    assert dut.G_REC.a.value == 0
    assert dut.G_REC.b.value == [0, 0, 0]

    assert type(dut.G_REC_ARR) is ArrayObject
    assert type(dut.G_REC_ARR[1]) is HierarchyObject
    assert dut.G_REC_ARR[1].a.value == 0
    assert dut.G_REC_ARR[1].b[2].value == 0


@cocotb.test
@vhdl_only
@cocotb.skipif(SIM_NAME.startswith("riviera"))
@xfail_ghdl_records
async def record_constants(dut: Any) -> None:
    """Read record and array-of-record constants"""

    assert type(dut.C_REC) is HierarchyObject
    assert type(dut.C_REC.a) is LogicObject
    assert type(dut.C_REC.b[0]) is LogicArrayObject
    assert dut.C_REC.a.value == 1
    assert dut.C_REC.b.value == [0xFF, 0xFF, 0xFF]

    assert type(dut.C_REC_ARR) is ArrayObject
    assert dut.C_REC_ARR.range == Range(1, "to", 2)
    assert type(dut.C_REC_ARR[2]) is HierarchyObject
    assert dut.C_REC_ARR[2].a.value == 1
    assert dut.C_REC_ARR[2].b[2].value == 0xFF
