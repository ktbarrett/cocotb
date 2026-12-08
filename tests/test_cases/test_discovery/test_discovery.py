# Copyright cocotb contributors
# Copyright (c) 2013 Potential Ventures Ltd
# Copyright (c) 2013 SolarFlare Communications Inc
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause
from __future__ import annotations

import os

import pytest

import cocotb
from cocotb.handle import (
    ArrayObject,
    FixedStringObject,
    GPIDiscovery,
    HierarchyArrayObject,
    HierarchyObject,
    Immediate,
    PackedObject,
)
from cocotb.triggers import Timer
from cocotb_tools.sim_versions import (
    GhdlVersion,
    NvcVersion,
    RivieraVersion,
    VerilatorVersion,
)

SIM_NAME = cocotb.SIM_NAME.lower()
LANGUAGE = os.environ["TOPLEVEL_LANG"].lower().strip()
SIM_VERSION = cocotb.SIM_VERSION

riviera_before_2025_04 = SIM_NAME.startswith("riviera") and RivieraVersion(
    SIM_VERSION
) < RivieraVersion("2025.04")


# GHDL is unable to access signals in generate loops (gh-2594)
# Verilator doesn't support vpiGenScope or vpiGenScopeArray (gh-1884)
# VCS is unable to access signals in generate loops (gh-4328)
@cocotb.test(
    expect_error=IndexError
    if SIM_NAME.startswith("ghdl")
    else AttributeError
    if SIM_NAME.startswith("verilator")
    else AttributeError
    if "vcs" in SIM_NAME
    else ()
)
async def pseudo_region_access(dut):
    """Test that pseudo-regions are accessible before iteration"""

    # Ensure pseudo-region lookup will fail
    if len(dut._sub_handles) != 0:
        dut._sub_handles = {}

    dut.genblk1[0]


def verilog_test(skip=False, **kwargs):
    return cocotb.test(skip=skip or LANGUAGE in ["vhdl"], **kwargs)


verilator_less_than_5024 = SIM_NAME.startswith("verilator") and VerilatorVersion(
    cocotb.SIM_VERSION
) < VerilatorVersion("5.024")


# VCS is unable to access signals in generate loops (gh-4328)
@verilog_test(
    expect_error=AttributeError
    if verilator_less_than_5024
    else AttributeError
    if "vcs" in SIM_NAME
    else ()
)
async def test_cond_scope(dut):
    assert dut.cond_scope.scoped_sub._path == f"{dut._path}.cond_scope.scoped_sub"


@verilog_test(expect_error=AttributeError)
async def test_bad_var(dut):
    print(dut.cond_scope_else_asdf._path)


# VCS is unable to access signals in generate loops (gh-4328)
@verilog_test(expect_error=IndexError if "vcs" in SIM_NAME else ())
async def test_arr_scope(dut):
    assert dut.arr[1].arr_sub._path == f"{dut._path}.arr[1].arr_sub"


# VCS is unable to access signals in generate loops
@verilog_test(
    expect_error=AttributeError
    if verilator_less_than_5024
    else AttributeError
    if "vcs" in SIM_NAME
    else ()
)
async def test_nested_scope(dut):
    assert (
        dut.outer_scope[1].inner_scope[1]._path
        == f"{dut._path}.outer_scope[1].inner_scope[1]"
    )


# VCS is unable to access signals in generate loops
@verilog_test(
    expect_error=AttributeError
    if verilator_less_than_5024
    else AttributeError
    if "vcs" in SIM_NAME
    else (),
)
async def test_scoped_params(dut):
    assert dut.cond_scope.scoped_param.value == 1
    assert dut.outer_scope[1].outer_param.value == 2
    assert dut.outer_scope[1].inner_scope[1].inner_param.value == 3


@verilog_test(
    expect_error=AttributeError if verilator_less_than_5024 else (),
    expect_fail=SIM_NAME.startswith("riviera"),
)
async def test_intf_array(dut):
    assert len(dut.intf_arr) == 2
    for i, intf in enumerate(dut.intf_arr):
        assert intf._name == f"intf_arr[{i}]"
        assert intf._path == f"{dut._path}.intf_arr[{i}]"


questa_vhpi = (
    SIM_NAME.startswith("modelsim") and os.getenv("VHDL_GPI_INTERFACE", "fli") == "vhpi"
)


@cocotb.test(
    # Questa VHPI reports vhpiIsUpP incorrectly (gh-4236)
    expect_error=IndexError if questa_vhpi else ()
)
async def recursive_discover(dut):
    """Discover absolutely everything in the DUT"""

    def _discover(obj):
        if not isinstance(obj, (HierarchyObject, HierarchyArrayObject, ArrayObject)):
            return
        for thing in obj:
            cocotb.log.debug("Found %s (%s)", thing._name, type(thing))
            _discover(thing)

    _discover(dut)


class ScopeMissingError(Exception):
    pass


class ScopeModuleMissingError(Exception):
    pass


# VCS is unable to access signals in generate loops
@verilog_test(
    expect_error=AttributeError if "vcs" in SIM_NAME else ScopeMissingError,
    skip=verilator_less_than_5024,
)
async def test_both_conds(dut):
    """
    Xcelium returns invalid scopes with vpi_handle_by_name(), which will segfault if iterated
    This is now accounted for in VpiImpl.cpp
    """
    assert dut.cond_scope.scoped_sub._path == f"{dut._path}.cond_scope.scoped_sub"

    try:
        print(dut.cond_scope_else._path)
    except AttributeError as e:
        raise ScopeMissingError from e

    try:
        print(dut.cond_scope_else.scoped_sub_else._path)
    except AttributeError as e:
        raise ScopeModuleMissingError from e


@cocotb.test()
async def discover_module_values(dut):
    """Discover everything in the DUT"""
    count = 0
    for _ in dut:
        count += 1
    assert count >= 2, "Expected to discover things in the DUT"


@cocotb.test()
async def discover_value_not_in_dut(dut):
    """Try and get a value from the DUT that is not there"""
    with pytest.raises(AttributeError):
        _ = dut.fake_signal


@cocotb.test()
async def access_signal(dut):
    """Access a signal using the assignment mechanism"""
    dut.stream_in_data.value = Immediate(1)
    await Timer(1, "ns")
    assert dut.stream_in_data.value == 1


# TODO: add tests for Verilog "string_input_port" and "STRING_LOCALPARAM" (see issue #802)


@cocotb.test(skip=LANGUAGE in ["vhdl"])
async def access_internal_register_array(dut):
    """Test access to an internal register array"""
    assert isinstance(dut.register_array[1], PackedObject)
    dut.register_array[1].value = 4
    await Timer(1, "ns")
    assert dut.register_array[1].value == 4


@cocotb.test(
    skip=LANGUAGE in ["vhdl"],
    expect_error=AttributeError if SIM_NAME.startswith(("icarus", "verilator")) else (),
)
async def access_gate(dut) -> None:
    """Test access to a gate Object"""
    assert isinstance(dut.test_and_gate, HierarchyObject)


# GHDL is unable to access record types (gh-2591)
@cocotb.test(
    skip=LANGUAGE in ["verilog"],
    expect_error=AttributeError if SIM_NAME.startswith("ghdl") else (),
)
async def custom_type(dut):
    """
    Test iteration over a custom type
    """
    # Hardcoded to ensure correctness
    expected_inner = 7
    expected_outer = 4
    expected_elem = 11

    outer_count = 0
    for inner_array in dut.cosLut:
        inner_count = 0
        for elem in inner_array:
            assert len(elem) == expected_elem
            inner_count += 1
        assert inner_count == expected_inner
        outer_count += 1
    assert expected_outer == outer_count


@cocotb.test(skip=LANGUAGE in ["verilog"])
async def access_block_vhdl(dut):
    """Access a VHDL block statement"""

    _ = dut.isample_module1.SAMPLE_BLOCK
    _ = dut.isample_module1.SAMPLE_BLOCK.clk_inv


@cocotb.test(skip=LANGUAGE in ["verilog"])
async def discover_all_in_component_vhdl(dut):
    """Discover the expected objects inside a VHDL component."""

    questa_vhpi = (
        SIM_NAME.startswith("modelsim")
        and os.getenv("VHDL_GPI_INTERFACE", "fli") == "vhpi"
    )

    def _discover(obj):
        if questa_vhpi and isinstance(obj, FixedStringObject):
            # Iterating over the elements of a string with Questa's VHPI causes a stacktrace
            return 0
        if not isinstance(obj, (HierarchyObject, HierarchyArrayObject, ArrayObject)):
            return 0
        count = 0
        for thing in obj:
            count += 1
            cocotb.log.info("Found %s (%s)", thing._path, type(thing))
            count += _discover(thing)
        return count

    component = dut.isample_module1
    # Some simulators allow generic lookup but omit generics from iteration.
    # Populate the cache explicitly instead of relying on earlier tests.
    _ = component.EXAMPLE_STRING
    _ = component.EXAMPLE_BOOL
    _ = component.EXAMPLE_WIDTH
    _ = component.SAMPLE_BLOCK.clk_inv
    total_count = _discover(component)

    # Ideally should be 9:
    #   1   EXAMPLE_STRING
    #   1   EXAMPLE_BOOL
    #   1   EXAMPLE_WIDTH
    #   1   clk
    #   1   stream_in_data
    #   1   stream_out_data_registered
    #   1   stream_out_data_valid
    #   1   SAMPLE_BLOCK
    #   1   SAMPLE_BLOCK.clk_inv
    if SIM_NAME.startswith("ghdl"):
        # GHDL lowercases identifiers over VPI, so the cached SAMPLE_BLOCK,
        # SAMPLE_BLOCK.clk_inv, and on newer versions the generics are found
        # a second time by iteration. Keep exact counts so fixing duplicate
        # discovery requires updating this test.
        if GhdlVersion(SIM_VERSION) > GhdlVersion("6.0.0"):
            assert total_count == 14
        else:
            assert total_count == 11
    elif SIM_NAME.startswith("nvc") and NvcVersion(SIM_VERSION) < NvcVersion("1.16.0"):
        # Old versions of NVC find clk_inv twice.
        assert total_count == 10
    else:
        assert total_count == 9


@cocotb.test(expect_error=ValueError)
async def test_invalid_discovery_method(dut):
    """Try accessing with an enum value for GPIDiscovery out of bounds."""
    dut._handle.get_handle_by_name("testsignal", 5)


@cocotb.test()
async def test_none_return_on_invalid_signal(dut):
    """Try accessing a signal that does not exist and make sure we get None back."""
    assert dut._handle.get_handle_by_name("notexistingsignal") is None
    assert (
        dut._handle.get_handle_by_name("notexistingsignal", GPIDiscovery.AUTO) is None
    )
    assert (
        dut._handle.get_handle_by_name("notexistingsignal", GPIDiscovery.NATIVE) is None
    )


@cocotb.test()
async def test_native_discovery(dut):
    """Try accessing a signal using native strategy."""
    assert dut._handle.get_handle_by_name("stream_in_data") is not None
    assert (
        dut._handle.get_handle_by_name("stream_in_data", GPIDiscovery.AUTO) is not None
    )
    assert (
        dut._handle.get_handle_by_name("stream_in_data", GPIDiscovery.NATIVE)
        is not None
    )
