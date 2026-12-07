// Copyright cocotb contributors
// Licensed under the Revised BSD License, see LICENSE for details.
// SPDX-License-Identifier: BSD-3-Clause

typedef enum logic [1:0] {
  COLOR_RED   = 2'd0,
  COLOR_GREEN = 2'd1,
  COLOR_BLUE  = 2'd2,
  COLOR_WHITE = 2'd3
} color_e;

typedef union packed {
  logic [7:0] raw;
  struct packed {
    logic [3:0] hi;
    logic [3:0] lo;
  } halves;
} byte_u;

typedef struct packed {
  logic [3:0] a;
  logic [3:0] b;
} pair_t;

module unpacked_array (
    // 1-D unpacked arrays of vectors in each range direction.
    /* verilator lint_off ASCRANGE */
    input  logic [7:0] i_7_downto_4 [7:4],
    output logic [7:0] o_7_downto_4 [7:4],
    input  logic [7:0] i_4_to_7     [4:7],
    output logic [7:0] o_4_to_7     [4:7],
    input  logic [7:0] i_3_downto_0 [3:0],
    output logic [7:0] o_3_downto_0 [3:0],
    input  logic [7:0] i_0_to_3     [0:3],
    output logic [7:0] o_0_to_3     [0:3],

    // 2-D unpacked array of vectors with non-zero ranges.
    input  logic [7:0] i_2d_ranges [0:1][31:28],
    output logic [7:0] o_2d_ranges [0:1][31:28],
    /* verilator lint_on ASCRANGE */

    // 1-D, 2-D, and 3-D unpacked arrays of scalars.
    input  logic i_1d [2:0],
    output logic o_1d [2:0],
    input  logic i_2d [2:0][2:0],
    output logic o_2d [2:0][2:0],
    input  logic i_3d [2:0][2:0][2:0],
    output logic o_3d [2:0][2:0][2:0],

    // Packed dimensions inside unpacked dimensions.
    input  logic [2:0][2:0] i_packed_2d_in_1d [2:0],
    output logic [2:0][2:0] o_packed_2d_in_1d [2:0],
    input  logic [2:0]      i_packed_in_2d    [2:0][2:0],
    output logic [2:0]      o_packed_in_2d    [2:0][2:0],

    // Unpacked arrays of packed enums, unions, and structs.
    input  color_e i_enum_arr   [3:0],
    output color_e o_enum_arr   [3:0],
    input  byte_u  i_union_arr  [3:0],
    output byte_u  o_union_arr  [3:0],
    input  pair_t  i_struct_arr [3:0],
    output pair_t  o_struct_arr [3:0]
);

  assign o_7_downto_4      = i_7_downto_4;
  assign o_4_to_7          = i_4_to_7;
  assign o_3_downto_0      = i_3_downto_0;
  assign o_0_to_3          = i_0_to_3;
  assign o_2d_ranges       = i_2d_ranges;
  assign o_1d              = i_1d;
  assign o_2d              = i_2d;
  assign o_3d              = i_3d;
  assign o_packed_2d_in_1d = i_packed_2d_in_1d;
  assign o_packed_in_2d    = i_packed_in_2d;
  assign o_enum_arr        = i_enum_arr;
  assign o_union_arr       = i_union_arr;
  assign o_struct_arr      = i_struct_arr;

endmodule
