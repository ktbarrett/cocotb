# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause

TOPLEVEL_LANG ?= verilog

COCOTB_TOPLEVEL := packed_array

PWD=$(shell pwd)

COCOTB?=$(PWD)/../../..

VERILOG_SOURCES = $(COCOTB)/tests/designs/packed_array/packed_array.sv

ifeq ($(SIM),verilator)
    EXTRA_ARGS += --timing
endif

include $(shell cocotb-config --makefiles)/Makefile.sim
