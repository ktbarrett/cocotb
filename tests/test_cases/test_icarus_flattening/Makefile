# Copyright cocotb contributors
# Licensed under the Revised BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-3-Clause

TOPLEVEL_LANG ?= verilog

# Checks that Icarus still flattens packed aggregates (gh-2595), so that a fix in
# Icarus is noticed and test_packed can be enabled for it.
ifeq ($(SIM),)
SIM := icarus
endif

ICARUS_MIN := 12.0
ICARUS_VERSION := $(shell iverilog -V 2>/dev/null | head -n1 | cut -d ' ' -f 4)
MIN_VERSION := $(shell printf "%s\n%s\n" "$(ICARUS_MIN)" "$(ICARUS_VERSION)" | sort -g | head -1)

ifneq ($(shell echo $(SIM) | tr A-Z a-z),icarus)
all:
	@echo "Skipping test_icarus_flattening since SIM=$(SIM) is not icarus"

clean::
# nothing to clean, just define target in this branch

else ifneq ($(MIN_VERSION),$(ICARUS_MIN))
all:
	@echo "Skipping test_icarus_flattening since icarus < v$(ICARUS_MIN) doesn't support the design syntax"

clean::
# nothing to clean, just define target in this branch

else ifneq ($(TOPLEVEL_LANG),verilog)
all:
	@echo "Skipping test_icarus_flattening since the design is SystemVerilog and TOPLEVEL_LANG is $(TOPLEVEL_LANG)"

clean::
# nothing to clean, just define target in this branch

else

include ../../designs/packed_array/Makefile

COCOTB_TEST_MODULES = test_icarus_flattening

endif
