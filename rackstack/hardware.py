"""Bought parts, from the shared CADbuildr libraries, and the seats they need."""

from __future__ import annotations

from cadbuildr.fabrication.print3d.interfaces import MagnetSeat
from cadbuildr.fabrication.print3d.parts.hardware import Magnet
from cadbuildr.foundation.interfaces import Bore
from cadbuildr.stdlib.fasteners.nuts.iso_nuts_part import ISO4032Nut
from cadbuildr.stdlib.fasteners.pins.dowel_pin_part import DowelPin
from cadbuildr.stdlib.fasteners.screws_and_bolts.socket_head_screws_part import CountersunkSocketScrew


def _screw(length):
    # the countersinks are drawn for the DIN 7991 head, 6 mm wide
    return CountersunkSocketScrew("M3", length, with_thread=False, series="DIN 7991")


def frame_screw():
    """M3 x 16 countersunk: Y bar to X bar, main rail to Y bar."""
    return _screw(16)


def plate_screw():
    """M3 x 12 countersunk: base plates, feet, joiners."""
    return _screw(12)


def nut():
    """M3 hexagon nut."""
    return ISO4032Nut("M3", with_thread=False)


def panel_nut():
    """M4 hexagon nut, slides into a main rail for a front panel's screw."""
    return ISO4032Nut("M4", with_thread=False)


def dowel():
    """3 x 10 mm dowel pin, the side walls' hinge."""
    return DowelPin("3", 10)


def magnet():
    """6 x 2 mm disc magnet, holds a side wall shut."""
    return Magnet("6x2")


BOUGHT = (frame_screw, plate_screw, nut, panel_nut, dowel, magnet)


def bought_key(part) -> str:
    """Short name of a bought part, one for each row of the parts list."""
    if isinstance(part, CountersunkSocketScrew):
        return f"{part.size}x{part.length:g}"
    if isinstance(part, ISO4032Nut):
        return f"{part.size} nut"
    if isinstance(part, DowelPin):
        return f"dowel {part.diameter:g}x{part.length:g}"
    if isinstance(part, Magnet):
        return f"magnet {part.size}"
    raise TypeError(type(part).__name__)


def magnet_seat(rack) -> MagnetSeat:
    """Mouth of the pocket a magnet is glued into."""
    return MagnetSeat(d=2 * rack.magnet_r, t=rack.magnet_h, depth=rack.magnet_h + rack.fits.magnet_h)


def pin_bore(rack) -> Bore:
    """Floor of a hinge pin's hole. The pin is loose in it, so that it turns."""
    return Bore(d=2 * rack.dowel_r, fit="clearance")
