"""Side wall: a door that turns on two dowels at the back and is held by two
magnets at the front.

Frame: X from the outer face inwards, Y from the front to the back, Z up, zero
at the wall's lower end. The left wall is drawn, the right one mirrored.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import show

from ._geom import FAR, Printed, rect
from .hardware import magnet_seat, pin_bore
from .interfaces import WallEnd
from .profile import MICRO, Rack


class SideWall(Printed):
    RIB = (4.0, 3.0, 30.0)  # upright ribs: height, thickness, distance to the ends
    BRACE = 2.5  # thickness of the braces along the lower and upper edge
    NOTCH_R = 7.0  # finger notch
    VENT = (6.0, 40.0, 25.0, 10.0)  # width, distance to the front and the ends, largest spacing

    def __init__(self, rack: Rack = MICRO, side: str = "left", vents: bool = True):
        if not rack.side_walls:
            raise ValueError("this rack has no side walls")
        self.start(mirrored=side == "right")
        self.rack = rack
        self.side = side
        self.w, self.d, self.h, self.t = rack.wall_w, rack.y_bar_len, rack.wall_len_z, rack.side_wall_t
        self._shell()
        self._finger_notch()
        self._braces()
        self._magnets()
        self._hinge()
        if vents:
            self._vents()
        self.finish()

    def _shell(self):
        w, d, t, r = self.w, self.d, self.t, self.rack.round_r
        q = max(r - t, 0.0)
        self.add(self.prism("z", rect(0, w, 0, d, (r, 0, 0, r)), 0, self.h))
        self.cut(self.prism("z", rect(t, w + 1, t, d - t, (q, 0, 0, q)), -1, self.h + 1))

    def _finger_notch(self):
        r, z = self.NOTCH_R, self.h / 2
        x = self.w + 2.0 - r
        self.cut(self.prism("y", rect(x, FAR, z - 37.0, z + 30.0, (r, 0, 0, r)), -1, self.t + 1))

    def _braces(self):
        t, d, h = self.t, self.d, self.h
        rise, thick, end = self.RIB
        root = t - 0.5
        for y in (end, d - end):
            self.add(self.prism("z", rect(root, t + rise, y - thick / 2, y + thick / 2), 0, h))
        brace = [(root, end - 10.0), (t, end - 10.0), (t + rise, end - 5.0), (t + rise, d - 1.0), (root, d - 1.0)]
        for z in (0.0, h - self.BRACE):
            self.add(self.prism("z", brace, z, z + self.BRACE))

    def _magnets(self):
        k = self.rack
        r, deep = k.magnet_shell_r, k.magnet_h + k.fits.magnet_h
        z0 = k.magnet_z - k.wall_gap
        face = k.edge + k.magnet_face  # meets the magnet of the Y bar
        for name, z in (("lower", z0), ("upper", self.h - z0)):
            wide = r + 1.0 - 0.01  # just clear of the wall's end
            self.add(
                self.prism("x", (k.magnet_y, z, wide), self.t - 0.5, self.t + 0.01),
                self.loft("x", ((k.magnet_y, z, wide), self.t), ((k.magnet_y, z, r), face)),
            )
            self.cut(self.prism("x", (k.magnet_y, z, k.magnet_r + k.fits.magnet_r), face - deep, face + 1))
            self.site(f"magnet_{name}", (face, k.magnet_y, z), (1, 0, 0), interface=magnet_seat(k))

    def _hinge(self):
        k, d, h = self.rack, self.d, self.h
        x, y = k.dowel_x, d - k.dowel_y
        r = k.dowel_r + 1.0
        self.add(self.prism("z", rect(self.t - 0.5, x + r, y - r, y + r, (0, r, r, 0)), 0, h))
        # clear the back corner, so that the wall can turn past the rail
        self.cut(
            self.prism("z", [(-1, d - 3.0), (6, d + 0.5), (6, d + 5), (-1, d + 5)], -1, h + 1),
            self.prism("z", [(1.8, d), (self.w + 1, d - (self.w - 0.8) / 2.5), (self.w + 1, d + 5), (1.8, d + 5)], -1, h + 1),
        )
        deep = k.dowel_len - k.module_h + 1.0
        for name, z0, z1, out in (("lower", 0.0, deep, -1), ("upper", h, h - deep, 1)):
            end = z0 + out
            self.cut(self.prism("z", (x, y, k.dowel_r + k.fits.radius), z1, end))
            self.site(f"dowel_{name}", (x, y, z1), (0, 0, out), interface=pin_bore(k))
        self.site("hinge", (x, y, 0), (0, 0, -1), (1, 0, 0), WallEnd(pin=2 * k.dowel_r))

    def _vents(self):
        wide, y, z, spacing = self.VENT
        span = self.h - 2 * z
        n = math.ceil(span / spacing)
        for i in range(n):
            zi = z + (i * span / (n - 1) if n > 1 else 0.0) - 5.0
            self.cut(self.prism("x", rect(y, self.d - y, zi, zi + wide, 2.0), -1, self.t + 1))


if __name__ == "__main__":
    show(SideWall())
