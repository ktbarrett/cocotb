# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause

TOPLEVEL_LANG ?= verilog

# Icarus flattens multi-dimensional packed arrays, structs, and unions (gh-2595).
# test_icarus_flattening checks that behavior instead.
ifeq ($(SIM),)
all:
	@echo "Skipping test_packed since icarus flattens packed aggregates (gh-2595)"

clean::
# nothing to clean, just define target in this branch

else ifneq ($(filter $(shell echo $(SIM) | tr A-Z a-z),icarus),)
all:
	@echo "Skipping test_packed since $(SIM) flattens packed aggregates (gh-2595)"

clean::
# nothing to clean, just define target in this branch

else ifneq ($(TOPLEVEL_LANG),verilog)
all:
	@echo "Skipping test_packed since the design is SystemVerilog and TOPLEVEL_LANG is $(TOPLEVEL_LANG)"

clean::
# nothing to clean, just define target in this branch

else

include ../../designs/packed_array/Makefile

COCOTB_TEST_MODULES = test_packed

endif
