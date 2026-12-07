# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause

TOPLEVEL_LANG ?= verilog

ifeq ($(SIM),)
SIM := icarus
endif

# Icarus does not support unpacked structs (gh-2592).
ifeq ($(shell echo $(SIM) | tr A-Z a-z),icarus)
all:
	@echo "Skipping test_unpacked_struct since icarus doesn't support unpacked structs (gh-2592)"

clean::
# nothing to clean, just define target in this branch

else

COCOTB_TOPLEVEL := unpacked_struct
COCOTB_TEST_MODULES := test_unpacked_struct

PWD=$(shell pwd)

ifeq ($(TOPLEVEL_LANG),verilog)
    VERILOG_SOURCES = $(PWD)/unpacked_struct.sv
else ifeq ($(TOPLEVEL_LANG),vhdl)
    VHDL_SOURCES = $(PWD)/unpacked_struct.vhd
    ifneq ($(filter $(SIM),ius xcelium),)
        COMPILE_ARGS += -v93
    endif
else
    $(error A valid value (verilog or vhdl) was not provided for TOPLEVEL_LANG=$(TOPLEVEL_LANG))
endif

include $(shell cocotb-config --makefiles)/Makefile.sim

endif
