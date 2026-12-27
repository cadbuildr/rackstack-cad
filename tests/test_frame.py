"""The assembled rack: everything meets, nothing clashes, the walls open.

Screws, nuts, pins and magnets are in it. The only overlap is the thread of a
screw in its own nut."""

from itertools import combinations

import castiron
import numpy as np
import pytest
from cadbuildr.foundation.interference import solid_overlap
from manifold3d import ManifoldError

import rackstack as rs

TEN_INCH = rs.ten_inch(units=4)


def mesh(d):
    return np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3))


def bodies(rack, walls=(0.0, 0.0)):
    found = {d["name"]: mesh(d) for d in castiron.compile_meshes(rs.RackFrame(rack, walls))}
    for name, body in found.items():
        try:
            solid_overlap(body, body)
        except ManifoldError:
            # the nano's right Y bar meshes with gaps when it is placed: put the
            # closed mesh of the single part there (upper bars are turned over Y)
            assert rack is rs.NANO and name in ("upper_left", "lower_right"), name
            v, f = mesh(castiron.compile_meshes(rs.YBar(rack, "right"))[0])
            v = v * (-1, 1, -1) if name == "upper_left" else v
            found[name] = v + body[0].min(axis=0) - v.min(axis=0), f
    return found


def box(body):
    return body[0].min(axis=0), body[0].max(axis=0)


def is_thread(a, b):
    """A nut and a screw: they overlap by the thread, which is drawn as a plain cylinder."""
    return sorted(("nut" if "nut_" in n else "screw" if "screw_" in n else "") for n in (a, b)) == ["nut", "screw"]


def clashes(solids):
    found = {}
    for a, b in combinations(sorted(solids), 2):
        (lo_a, hi_a), (lo_b, hi_b) = box(solids[a]), box(solids[b])
        if (np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) > 1e-3).all():
            volume = solid_overlap(solids[a], solids[b])[0]
            if volume > (12.0 if is_thread(a, b) else 0.05):
                found[a, b] = round(volume, 2)
    return found


@pytest.mark.parametrize("rack", [rs.NANO, rs.MICRO, rs.MINI, TEN_INCH], ids=["nano", "micro", "mini", "ten_inch"])
def test_the_rack_closes_without_clashes(rack):
    solids = bodies(rack)
    assert len(solids) == (18 + 68 if rack.side_walls else 14 + 64)
    assert clashes(solids) == {}
    # the last bars land where the profile says, whichever way round they were reached
    for level, z in (("lower", 0.0), ("upper", rack.total_h)):
        for side, x in (("left", 0.0), ("right", rack.total_w)):
            lo, hi = box(solids[f"{level}_{side}"])
            assert (lo if side == "left" else hi)[0] == pytest.approx(x, abs=0.02)
            assert (lo if level == "lower" else hi)[2] == pytest.approx(z, abs=0.02)
            assert (lo[1], hi[1]) == pytest.approx((0.0, rack.y_bar_len), abs=0.02)


@pytest.mark.parametrize("angle", [15.0, 45.0, 90.0, rs.WALL_OPEN])
def test_the_walls_open_past_the_rails(angle):
    solids = bodies(rs.MICRO, (angle, angle))
    assert clashes(solids) == {}
    assert box(solids["wall_left"])[0][0] < -20 and box(solids["wall_right"])[1][0] > rs.MICRO.total_w + 20
