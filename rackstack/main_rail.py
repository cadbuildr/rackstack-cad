"""Main rail: the upright at each corner. The front leg holds the M4 nuts for
the front panels, the side leg takes shelf rails.

Frame: X from the outer edge inwards, Y from the front face backwards, Z up.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import show
from cadbuildr.foundation.interfaces import ScrewHole

from ._geom import FAR, Printed, rect
from .interfaces import RailFoot
from .profile import MICRO, Rack

S = math.sqrt(0.5)


class MainRail(Printed):
    def __init__(self, rack: Rack = MICRO):
        self.start()
        self.rack = k = rack
        w, d, h = k.rail_width, k.rail_front, k.rail_h
        depth = d + k.rail_side_depth
        leg = k.rail_side
        self.add(self.prism("z", [(0, 0), (w, 0), (w, d, 1.0), (leg, d), (leg, depth), (0, depth)], 0, h))
        for top in (False, True):
            z = [h - v if top else v for v in (0.0, k.foot, k.foot + 4.0)]
            foot = [(0, z[0]), (depth, z[0]), (depth, z[1]), (d + 15.0, z[1]), (d + 8.0, z[2]), (0, z[2])]
            self.add(self.prism("x", foot, 0, w))
        self.keep(self.prism("z", [(0, 0, -1.0), (w, 0, 1.0), (w, depth), (0, depth)], -1, h + 1))
        self._holes()
        for top in (False, True):
            self._frame_screw(top)
        self._bevels()
        self.finish()

    def _holes(self):
        k, screw = self.rack, self.rack.mount_screw
        r, x, y = k.hole_r(screw), k.hole_to_outer, k.rail_front / 2
        for i, z in enumerate(k.rail_holes, 1):
            self.cut(*self.nut_slot(f"nut_{i}", y, (x, y, z), (0, -1, 0), (1, 0, 0), screw, 10.0, 10.0, group="panel_nuts"))
            self.cut(self.prism("y", rect(x - r, FAR, z - r, z + r, (r, 0, 0, r)), -1, y))
            self.cut(self.prism("x", (k.side_hole_y, z, r), -1, k.rail_side + 1))
            self.site(f"hole_{i}", (x, 0, z), (0, -1, 0), (1, 0, 0), ScrewHole(size=screw.size, depth=k.rail_front), "panel")
            side = ScrewHole(size=screw.size, depth=k.rail_side)
            self.site(f"side_{i}", (k.rail_side, k.side_hole_y, z), (1, 0, 0), interface=side, group="side")

    def _frame_screw(self, top):
        """Slanted screw into the nut in the Y bar."""
        k, screw = self.rack, self.rack.frame_screw
        x, y = k.rail_screw
        z, sz = (k.rail_h - 4.0, -1) if top else (4.0, 1)
        name = "top" if top else "bottom"
        self.cut(self.countersink(f"screw_{name}", 4.0 / S, (x, y + 9.0, z), (0, S, sz * S), k.hole_r(screw), screw, 20.0, FAR))
        self.site(name, (0, 0, k.rail_h if top else 0), (0, 0, -sz), (1, 0, 0), RailFoot(**k.rail_foot))

    def _bevels(self):
        """1 mm off the outer edges of both ends."""
        h, depth = self.rack.rail_h, 40.0
        self.cut(
            self.prism("y", [(-1, -1), (1, -1), (1, 0), (0, 1), (-1, 1)], -1, depth),
            self.prism("y", [(-1, h + 1), (1, h + 1), (1, h), (0, h - 1), (-1, h - 1)], -1, depth),
        )


if __name__ == "__main__":
    show(MainRail())
