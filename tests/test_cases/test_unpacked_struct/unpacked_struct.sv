// Copyright cocotb contributors
// Licensed under the Revised BSD License, see LICENSE for details.
// SPDX-License-Identifier: BSD-3-Clause

typedef struct {
  logic       a;
  logic [7:0] b [0:2];
} rec_t;

typedef struct {
  rec_t       inner;
  logic [3:0] c;
} nested_t;

module unpacked_struct (
    // Struct with a scalar member and an array member.
    input  rec_t    i_rec,
    output rec_t    o_rec,

    // Array of structs.
    input  rec_t    i_rec_arr [0:1],
    output rec_t    o_rec_arr [0:1],

    // Struct with a struct member.
    input  nested_t i_nested,
    output nested_t o_nested
);

  assign o_rec     = i_rec;
  assign o_rec_arr = i_rec_arr;
  assign o_nested  = i_nested;

endmodule
