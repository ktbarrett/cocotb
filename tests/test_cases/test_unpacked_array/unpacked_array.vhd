-- Copyright cocotb contributors
-- Licensed under the Revised BSD License, see LICENSE for details.
-- SPDX-License-Identifier: BSD-3-Clause

library ieee;
use ieee.std_logic_1164.all;

package unpacked_array_pkg is
    type byte_array is array (natural range <>) of std_logic_vector(7 downto 0);
    subtype byte_array_31_downto_28 is byte_array(31 downto 28);
    type array_of_byte_array is array (natural range <>) of byte_array_31_downto_28;
    type byte_array_2d is array (natural range <>, natural range <>) of std_logic_vector(7 downto 0);
    type logic_array is array (natural range <>) of std_logic;
    type integer_array is array (natural range <>) of integer;
end package unpacked_array_pkg;

library ieee;
use ieee.std_logic_1164.all;

use work.unpacked_array_pkg.all;

entity unpacked_array is
    port (
        -- 1-D arrays of vectors in each range direction.
        i_7_downto_4 : in  byte_array(7 downto 4);
        o_7_downto_4 : out byte_array(7 downto 4);
        i_4_to_7     : in  byte_array(4 to 7);
        o_4_to_7     : out byte_array(4 to 7);
        i_3_downto_0 : in  byte_array(3 downto 0);
        o_3_downto_0 : out byte_array(3 downto 0);
        i_0_to_3     : in  byte_array(0 to 3);
        o_0_to_3     : out byte_array(0 to 3);

        -- Array of arrays of vectors with non-zero ranges.
        i_2d_ranges  : in  array_of_byte_array(0 to 1);
        o_2d_ranges  : out array_of_byte_array(0 to 1);

        -- 1-D array of scalars.
        i_1d         : in  logic_array(2 downto 0);
        o_1d         : out logic_array(2 downto 0);

        -- Multi-index (2-D) array of vectors.
        i_2d_multi   : in  byte_array_2d(0 to 1, 2 to 4);
        o_2d_multi   : out byte_array_2d(0 to 1, 2 to 4);

        -- Array of non-logic elements.
        i_int_arr    : in  integer_array(0 to 2);
        o_int_arr    : out integer_array(0 to 2)
    );
end entity unpacked_array;

architecture rtl of unpacked_array is
begin
    o_7_downto_4 <= i_7_downto_4;
    o_4_to_7     <= i_4_to_7;
    o_3_downto_0 <= i_3_downto_0;
    o_0_to_3     <= i_0_to_3;
    o_2d_ranges  <= i_2d_ranges;
    o_1d         <= i_1d;
    o_2d_multi   <= i_2d_multi;
    o_int_arr    <= i_int_arr;
end architecture rtl;
