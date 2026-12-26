"""Bought parts, from the shared CADbuildr library, and how many a rack takes."""

from __future__ import annotations

from cadbuildr.stdlib.fasteners.nuts.iso_nuts_part import ISO4032Nut
from cadbuildr.stdlib.fasteners.pins.dowel_pin_part import DowelPin
from cadbuildr.stdlib.fasteners.screws_and_bolts.socket_head_screws_part import CountersunkSocketScrew

from .profile import MICRO, Rack


def frame_screw():
    """M3 x 16 countersunk: Y bar to X bar, main rail to Y bar."""
    return CountersunkSocketScrew("M3", 16, with_thread=False)


def plate_screw():
    """M3 x 12 countersunk: base plates, feet, joiners."""
    return CountersunkSocketScrew("M3", 12, with_thread=False)


def nut():
    """M3 hexagon nut."""
    return ISO4032Nut("M3", with_thread=False)


def dowel():
    """3 x 10 mm dowel pin, the side walls' hinge."""
    return DowelPin("3", 10)


BOUGHT = (frame_screw, plate_screw, nut, dowel)


def printed_count(rack: Rack = MICRO, feet: bool = True) -> list[tuple[str, str, int]]:
    """(part number, class call, quantity) of one rack's printed parts."""
    rows = [
        ("RS-101", 'YBar(rack, "left")', 2),
        ("RS-102", 'YBar(rack, "right")', 2),
        ("RS-103", "XBar(rack)", 4),
        ("RS-104", "MainRail(rack)", 4),
        ("RS-105", "XYPlate(rack)", 2),
    ]
    if rack.side_walls:
        rows += [("RS-106", 'SideWall(rack, "left")', 1), ("RS-107", 'SideWall(rack, "right")', 1)]
        if feet:
            rows.append(("RS-108", "RackFeet(rack)", 2))
    return rows


def bought_count(rack: Rack = MICRO, feet: bool = True) -> dict[str, int]:
    """Screws, nuts, pins and magnets of one rack."""
    long, short = 2 * 4 + 2 * 4, 2 * 4  # bars and rails; plates
    if rack.side_walls and feet:
        short += 2 * 2
    out = {"M3x16": long, "M3x12": short, "M3 nut": long + short}
    if rack.side_walls:
        out |= {"dowel 3x10": 4, "magnet 6x2": 8}
    return out
