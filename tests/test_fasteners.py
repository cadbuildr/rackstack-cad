"""Every screw, nut, pin and magnet: where it sits, what it holds, how many."""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from cadbuildr.foundation.compute_functions import tf_in_component
from cadbuildr.foundation.math_utils import quaternion_to_axes

import rackstack as rs
from rackstack import hardware

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bom"))
RACKS = {**rs.SIZES, "ten_inch": rs.ten_inch(units=4)}
BUILT = {}


def built(name):
    if name not in BUILT:
        BUILT[name] = rs.RackFrame(RACKS[name])
    return BUILT[name]


def pose(frame, part, anchor):
    """Position of an anchor in the rack, and its +Z."""
    t, q = tf_in_component(part.anchor(anchor).frame, frame)
    return np.array(t), np.array(quaternion_to_axes(q)[2])


def of_kind(frame, *kinds):
    return {n: p for n, p in frame.bought.items() if hardware.bought_key(p) in kinds}


def nut_on(frame, screw, nuts):
    """The nut on a screw's axis: name, its bearing face and the screw's tip, both from the head."""
    head, inwards = pose(frame, screw, "head_seat")
    inwards = -inwards if np.dot(pose(frame, screw, "tip")[0] - head, inwards) < 0 else inwards
    for name, nut in nuts.items():
        at, out = pose(frame, nut, "bottom")
        along = float(np.dot(at - head, inwards))
        off = np.linalg.norm(at - head - along * inwards)
        if off < 0.02 and 0 < along < screw.length:
            assert np.dot(out, inwards) == pytest.approx(-1, abs=1e-6)  # bears towards the head
            return name, along
    raise AssertionError(f"no nut on {screw.name.value}")


@pytest.mark.parametrize("name", RACKS)
def test_every_screw_holds_a_nut_with_its_full_thread(name):
    frame = built(name)
    nuts, used = of_kind(frame, "M3 nut"), set()
    height = hardware.ISO4032Nut.TABLE["M3"][1]
    for screw in of_kind(frame, "M3x16", "M3x12").values():
        nut, along = nut_on(frame, screw, nuts)
        used.add(nut)
        assert along + height <= screw.length + 1e-6, screw.name.value
    assert used == set(nuts)


def test_a_misplaced_nut_is_found():
    frame = rs.RackFrame(rs.NANO)
    nuts = of_kind(frame, "M3 nut")
    screws = of_kind(frame, "M3x16", "M3x12")
    pairs = {s: nut_on(frame, p, nuts)[0] for s, p in screws.items()}
    screw, nut = next(iter(pairs.items()))
    nuts.pop(nut)
    with pytest.raises(AssertionError, match="no nut"):
        nut_on(frame, screws[screw], nuts)


@pytest.mark.parametrize("name", RACKS)
def test_holes_left_free_are_the_ones_for_the_user(name):
    """Free on purpose: front panel and side holes, and the upper stacking sockets."""
    frame = built(name)
    taken = {id(node) for node in frame.mated}
    free = Counter()
    for part_name, part in frame.printed.items():
        for node in part.interfaces:
            if node.type.value == "ScrewHole" and id(node) not in taken:
                free[part_name.split("_")[0], node.group.value] += 1
    holes = 4 * len(RACKS[name].rail_holes)
    panel_nuts = 2 * len(RACKS[name].panel_holes)
    expected = {("rail", "panel"): holes, ("rail", "side"): holes, ("rail", "panel_nuts"): holes - panel_nuts}
    if RACKS[name].side_walls:
        expected["upper", "stack_screws"] = 4
    assert free == expected


@pytest.mark.parametrize("name", RACKS)
def test_every_joint_closes(name):
    problems = [i for i in built(name).check() if i.get("severity") == "error"]
    assert problems == []


@pytest.mark.parametrize("name", rs.SIZES)
def test_magnets_touch_when_the_wall_is_shut(name):
    frame = built(name)
    for side in ("left", "right"):
        for level in ("lower", "upper"):
            a, out_a = pose(frame, frame.bought[f"magnet_{level}_{side}"], "seat")
            b, out_b = pose(frame, frame.bought[f"magnet_wall_{side}_{level}"], "seat")
            assert np.linalg.norm(a - b) < 0.1
            assert np.dot(out_a, out_b) == pytest.approx(-1)


@pytest.mark.parametrize("name", rs.SIZES)
def test_pins_reach_into_bar_and_wall(name):
    frame = built(name)
    k = RACKS[name]
    for side in ("left", "right"):
        # each bar has a raised pad around its pin hole; the wall ends wall_gap from the bar's face
        faces = {"lower": (k.bar_h + k.riser, k.bar_h + k.wall_gap)}
        faces["upper"] = tuple(k.total_h - z for z in reversed(faces["lower"]))
        for level, (below, above) in faces.items():
            pin = frame.bought[f"pin_{side}_{level}"]
            (a, _), (b, _) = pose(frame, pin, "end_a"), pose(frame, pin, "end_b")
            lo, hi = sorted((a[2], b[2]))
            assert lo + 1.5 < below < above < hi - 1.5
            assert a[:2] == pytest.approx(b[:2], abs=1e-6)


@pytest.mark.parametrize("name", RACKS)
def test_the_parts_list_counts_the_assembly(name):
    from make_bom import render

    file = ROOT / "bom" / ("bom.csv" if name == "micro" else f"{name}.csv")
    assert file.read_text() == render(RACKS[name])
    listed = sum(float(r["quantity"]) for r in csv.DictReader(file.open()) if r["unit"] == "ea")
    assert listed == len(built(name).components)


def test_counts_of_a_rack():
    _, bought = built("micro").counts()
    assert bought == {"M3x16": 16, "M3x12": 12, "M3 nut": 28, "dowel 3x10": 4, "magnet 6x2": 8}
    _, bought = built("ten_inch").counts()
    assert bought == {"M3x16": 16, "M3x12": 8, "M3 nut": 24, "M4 nut": 16}
