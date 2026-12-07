# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause
"""Test getting and setting values of arrays"""

from __future__ import annotations

import logging
import os

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer
from cocotb_tools.sim_versions import VerilatorVersion

tlog = logging.getLogger("cocotb.test")
SIM_NAME = cocotb.SIM_NAME.lower()
LANGUAGE = os.environ["TOPLEVEL_LANG"].lower().strip()


def _check_value(tlog, hdl, expected):
    assert hdl.value == expected
    tlog.info(f"   Found {hdl!r} ({hdl._type}) with value={hdl.value}")


@cocotb.xfail(
    SIM_NAME.startswith("icarus"),
    reason="Icarus doesn't support structs (gh-2592)",
    raises=AttributeError,
)
@cocotb.xfail(
    SIM_NAME.startswith("ghdl"),
    reason="GHDL unable to access record signals (gh-2591)",
    raises=AttributeError,
)
@cocotb.xfail(
    SIM_NAME.startswith("verilator")
    and VerilatorVersion(cocotb.SIM_VERSION) < VerilatorVersion("5.050"),
    reason="Verilator before 5.050 doesn't support VPI access to unpacked struct members (gh-1275)",
    raises=AttributeError,
)
@cocotb.xfail(
    SIM_NAME.startswith("riviera") and LANGUAGE == "verilog",
    reason="Riviera-PRO does not discover inout_if correctly over VPI (gh-3587, gh-3933)",
    raises=AttributeError,
)
async def test_struct_unpacked(dut):
    """Test accessing, setting, and getting unpacked struct members."""
    cocotb.start_soon(Clock(dut.clk, 1000, "ns").start())
    dut.inout_if.a_in.value = 1
    await Timer(1000, "ns")
    _check_value(tlog, dut.inout_if.a_in, 1)
    dut.inout_if.a_in.value = 0
    await Timer(1000, "ns")
    _check_value(tlog, dut.inout_if.a_in, 0)
