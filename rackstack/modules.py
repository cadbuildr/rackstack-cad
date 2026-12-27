"""Loose magnet and hinge seats for the side walls.

The Y bars have both built in. These are the separate, screwed-on versions that
the original keeps as an option (``fixedSideModules = false``).

Frame: X from the inner to the outer side, Y from the rack's end inwards, Z up.
"""

from __future__ import annotations

from cadbuildr.foundation import show

from ._geom import Printed, rect
from .hardware import magnet_seat, pin_bore
from .profile import MICRO, Rack


class _SideModule(Printed):
    BEVEL = 0.25
    SCREW = (3.5, 16.0)

    def begin(self, rack, mirrored):
        self.start(mirrored)
        self.rack = rack
        self.w, self.d, self.h = rack.wall_slot, rack.module_len, rack.module_h
        c = self.BEVEL
        self.add(self.loft("z", (rect(c, self.w - c, c, self.d - c), 0.0), (rect(0, self.w, 0, self.d), c), (rect(0, self.w, 0, self.d), self.h)))

    def screw_hole(self):
        k, screw = self.rack, self.rack.frame_screw
        self.cut(self.countersink("screw", self.h, (*self.SCREW, self.h), (0, 0, 1), k.hole_r(screw), screw, 10.0, 0.6))
        self.site("bar", (*self.SCREW, 0.0), (0, 0, -1), (1, 0, 0))


class MagnetModule(_SideModule):
    def __init__(self, rack: Rack = MICRO, side: str = "right"):
        self.begin(rack, side == "left")
        k = rack
        r, y, z = k.magnet_shell_r, k.magnet_y - k.edge, k.magnet_z + self.h
        x = self.w - k.magnet_face
        post = [(y - r, self.h - 1), (y + r, self.h - 1), (y + r, z + r, r), (y - r, z + r, r)]
        self.add(self.prism("x", post, 0, x))
        self.cut(self.prism("x", (y, z, k.magnet_r + k.fits.magnet_r), x - k.magnet_h - k.fits.magnet_h, x + 1))
        self.screw_hole()
        self.site("magnet", (x, y, z), (1, 0, 0), interface=magnet_seat(k))
        self.finish()


class HingeModule(_SideModule):
    def __init__(self, rack: Rack = MICRO):
        self.begin(rack, False)
        k = rack
        x, y, r = self.w / 2, k.dowel_y - k.edge, k.dowel_r + k.fits.radius
        self.add(self.prism("z", rect(0, self.w, 0, 8.0), self.h - 1, self.h + k.riser))
        self.cut(self.prism("z", (x, y, r), -1, 10), self.prism("z", rect(x - 1, x + 1, -1, 2.5), -1, 10))
        self.screw_hole()
        self.site("dowel", (x, y, 0), (0, 0, 1), interface=pin_bore(k))
        self.finish()


if __name__ == "__main__":
    show(MagnetModule())
