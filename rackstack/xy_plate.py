"""Base plate between the bars, the same at the top and the bottom.

Frame: the middle of the opening is the origin, Z from the outer face inwards.
"""

from __future__ import annotations

from cadbuildr.foundation import show

from ._geom import Printed, rect
from .interfaces import PlateKey
from .profile import MICRO, Rack
from .y_bar import key_section, keyway


class XYPlate(Printed):
    BRACE = (3.0, 2.0)  # rim: width, height
    SLITS = (5, 8.0, 28.0)  # count, width, distance to the opening's ends
    KEY = (15.0, 5.0)  # length of a key at its foot and its top

    def __init__(self, rack: Rack = MICRO):
        self.start()
        self.rack = k = rack
        w, d, t = k.x_bar_len / 2, k.y_bar_len / 2 - k.corner, k.wall
        x, y = w - k.plate_gap, d - k.plate_gap
        rim, up = self.BRACE
        self.add(self.prism("z", rect(-x, x, -y, y), 0, t + up))
        self.cut(self.prism("z", rect(rim - x, x - rim, rim - y, y - rim), t, t + up + 1))
        self._keys(w, k.y_bar_len / 2 - k.plate_screw_y)
        self._slits(w, d)
        self.finish()

    def _keys(self, w, y):
        """Tongues that lie in the Y bars' keyways, with their screw holes."""
        k, screw = self.rack, self.rack.frame_screw
        x = w + k.plate_block[0] - k.plate_screw
        (r0, _), (r1, h) = key_section(k)
        spots = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
        for sx, sy in spots:
            plane = ((0, 0, 1), (-sx, 0, 0))
            rings = (keyway(r0, self.KEY[0]), 0.0), (keyway(r1, self.KEY[1]), h)
            self.add(self.loft(plane, *rings, at=(sx * x, sy * y, 0.0)))
        for sx, sy in spots:
            at = (sx * x, sy * y, 0.0)
            name = ("left" if sx < 0 else "right") + ("_front" if sy < 0 else "_back")
            self.cut(self.countersink(f"screw_{name}", h, at, (0, 0, -1), k.hole_r(screw), screw, 10.0, 1.0))
            self.site(name, at, (0, 0, -1), (-sx, 0, 0), PlateKey(foot=r0, height=h))

    def _slits(self, w, d):
        n, wide, end = self.SLITS
        if d - end < wide / 2:  # a small rack leaves no room for them
            return
        step = (2 * w - 60.0) / (n - 1)
        for i in range(n):
            x = 30.0 - w + step * i
            self.cut(self.prism("z", rect(x - wide / 2, x + wide / 2, end - d, d - end, 2.0), -1, 10))


if __name__ == "__main__":
    show(XYPlate())
