"""X bar: runs across the front and the back, between two Y bars.

Frame: X from the outer face inwards, Y along the bar, Z from the plate side to
the rail side.
"""

from __future__ import annotations

from cadbuildr.foundation import show

from ._geom import Printed, rect
from .interfaces import DovetailSlot
from .joints import dovetail, snap_ridge
from .profile import MICRO, Rack


class XBar(Printed):
    def __init__(self, rack: Rack = MICRO):
        self.start()
        self.rack = rack
        self._bar()
        for far in (False, True):
            self._end(far)
        self.finish()

    def _bar(self):
        k = self.rack
        w, d, h, r, t, e, c = k.corner, k.x_bar_len, k.bar_h, k.round_r, k.wall, k.end_wall, 0.75
        self.add(self.prism("x", [(0, c), (c, 0), (d - c, 0), (d, c), (d, h), (0, h)], 0, w))
        self.keep(self.prism("y", [(0, 0, r), (w, 0), (w, h), (0, h)], -1, d + 1))
        hollow = [(t, t, max(r - t, 0.0)), (w + 1, t), (w + 1, h + 1), (t, h + 1)]
        self.cut(self.prism("y", hollow, e, d - e))
        # the inner upper edge of each end is rounded
        q = 2.0
        for y, s in ((e, 1), (d - e, -1)):
            edge = [(y, h, q), (y - s * (q + 1), h), (y - s * (q + 1), h + 1), (y + s, h + 1), (y + s, h - q - 1), (y, h - q - 1)]
            self.cut(self.prism("x", edge, t, w + 1))

    def _end(self, far):
        k = self.rack
        d, s = k.x_bar_len, -1 if far else 1
        face = d if far else 0.0
        play = k.fits.xy
        ridge = face + s * 0.1
        self.add(snap_ridge(self, "x", (ridge, 2.0), 26.0, 28.0))
        slot = dovetail(
            self, k.dovetail_at, face + s, k.dovetail[0] + play, k.dovetail[1] + play, 1.0 + play, k.bar_h,
            foot=(0.5, 1.05), plane=((0, 0, 1), (0, s, 0)),
        )  # fmt: skip
        self.cut(slot, snap_ridge(self, "x", (ridge, 13.5), 26.0, 28.0))
        x, z = k.frame_screw_at
        end, at = "far" if far else "near", (x, face + s * k.end_wall, z)
        self.cut(self.countersink(f"screw_{end}", k.end_wall, at, (0, s, 0), k.hole_r(k.frame_screw), k.frame_screw, 10.0, 10.0))
        slot = DovetailSlot(neck=k.dovetail[0], head=k.dovetail[1], height=k.bar_h)
        self.site(end, (x, face, z), (0, -s, 0), (0, 0, 1), slot)


if __name__ == "__main__":
    show(XBar())
