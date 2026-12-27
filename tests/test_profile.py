"""Numbers two parts must agree on."""

import dataclasses

import pytest

import rackstack as rs


@pytest.mark.parametrize("rack", rs.SIZES.values(), ids=rs.SIZES)
def test_side_wall_fits_between_the_bars(rack):
    clear = rack.rail_h - 2 * rack.foot
    assert clear - rack.wall_len_z == pytest.approx(1.6)
    assert rack.wall_w < rack.rail_x


@pytest.mark.parametrize("rack", rs.SIZES.values(), ids=rs.SIZES)
def test_magnets_of_wall_and_bar_meet(rack):
    # both faces lie 5 mm inside the rack's outer face
    assert rack.edge + rack.magnet_face == 5.0


def test_thicker_nuts_change_every_slot():
    thick = dataclasses.replace(rs.MICRO.frame_screw, nut_h=2.4)
    rack = dataclasses.replace(rs.MICRO, frame_screw=thick)
    assert rack.nut_pocket(thick)[1] == pytest.approx(2.65)
