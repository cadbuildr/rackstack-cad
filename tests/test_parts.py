"""Every part builds as one closed solid of the original's size."""

import json
from pathlib import Path

import castiron
import numpy as np
import pytest
import trimesh

import rackstack as rs
from rackstack.hardware import BOUGHT
from validation import parts

ROOT = Path(__file__).resolve().parent.parent
TARGETS = json.loads((ROOT / "validation" / "targets.json").read_text())["parts"]
SIZES = json.loads((ROOT / "validation" / "sizes.json").read_text())


def mesh(part):
    bodies = []
    for d in castiron.compile_meshes(part):
        for digits in (5, 4, 3):  # welding tolerance, tightest first
            m = trimesh.Trimesh(np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3)), process=False)
            m.merge_vertices(digits_vertex=digits)
            if m.is_watertight:
                break
        bodies.append(m)
    assert len(bodies) == 1
    return bodies[0]


@pytest.mark.parametrize("target", TARGETS, ids=lambda t: t["slug"])
def test_printed_part(target):
    m = mesh(getattr(parts, target["part"].split(":")[1])(**target["args"]))
    want = SIZES[target["slug"]]
    assert m.is_watertight and m.body_count == 1
    assert m.volume == pytest.approx(want["volume"], rel=0.02)
    assert np.sort(m.extents) == pytest.approx(np.sort(want["size"]), abs=0.06)


@pytest.mark.parametrize("make", BOUGHT, ids=lambda f: f.__name__)
def test_bought_part(make):
    assert mesh(make()).volume > 0


def test_frame_without_side_walls():
    rack = rs.Rack(width=180, depth=180, side_walls=False)
    assert rs.MICRO.total_w - rack.total_w == 20
    for part in (rs.YBar(rack), rs.MainRail(rack), rs.XYPlate(rack)):
        m = mesh(part)
        assert m.is_watertight and m.body_count == 1


def test_ten_inch_rack():
    rack = rs.ten_inch(units=4)
    assert rack.mount_span == pytest.approx(236.525)
    assert np.diff(rack.rail_holes)[:3] == pytest.approx([15.875, 15.875, 12.7])
    for part in (rs.MainRail(rack), rs.YBar(rack)):
        m = mesh(part)
        assert m.is_watertight and m.body_count == 1
