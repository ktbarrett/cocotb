-- Copyright cocotb contributors
-- Licensed under the Revised BSD License, see LICENSE for details.
-- SPDX-License-Identifier: BSD-3-Clause

library ieee;
use ieee.std_logic_1164.all;

package unpacked_struct_pkg is
    type byte_array is array (natural range <>) of std_logic_vector(7 downto 0);

    type rec_t is record
        a : std_logic;
        b : byte_array(0 to 2);
    end record rec_t;

    type rec_array is array (natural range <>) of rec_t;

    type nested_t is record
        inner : rec_t;
        c     : std_logic_vector(3 downto 0);
    end record nested_t;

    constant REC_ZERO : rec_t := ('0', (others => (others => '0')));
    constant REC_ONE  : rec_t := ('1', (others => (others => '1')));
end package unpacked_struct_pkg;

library ieee;
use ieee.std_logic_1164.all;

use work.unpacked_struct_pkg.all;

entity unpacked_struct is
    generic (
        -- Record and array-of-record generics.
        G_REC     : rec_t                := REC_ZERO;
        G_REC_ARR : rec_array(0 to 1)    := (others => REC_ZERO)
    );
    port (
        -- Record with a scalar element and an array element.
        i_rec     : in  rec_t;
        o_rec     : out rec_t;

        -- Array of records.
        i_rec_arr : in  rec_array(0 to 1);
        o_rec_arr : out rec_array(0 to 1);

        -- Record with a record element.
        i_nested  : in  nested_t;
        o_nested  : out nested_t
    );
end entity unpacked_struct;

architecture rtl of unpacked_struct is
    -- Record and array-of-record constants.
    constant C_REC     : rec_t             := REC_ONE;
    constant C_REC_ARR : rec_array(1 to 2) := (others => REC_ONE);

    -- Use the generics and constants so that they are not optimized away.
    signal used : boolean;
begin
    o_rec     <= i_rec;
    o_rec_arr <= i_rec_arr;
    o_nested  <= i_nested;

    used <= G_REC = C_REC and G_REC_ARR(0) = C_REC_ARR(1);
end architecture rtl;
