"""What goes into the sockets under and above a rack: the joiner that stacks two
racks, a plain plug, and the foot bar.

Frame: the plug's centre is the origin, Z up into the socket.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import show

from ._geom import FAR, Printed, rect
from .interfaces import StackPlug
from .profile import MICRO, Rack


def plug_rings(k: Rack, size, extra=0.0, centre=(0.0, 0.0), lip=0.0, base=0.0, sign=1):
    """Rings of a stacking plug or its socket: a square that tapers to a round top.

    ``lip`` flares the lowest 0.6 mm of a socket, to guide the plug in.
    """
    (cx, cy), h, sharp = centre, size / 2, 0.02
    top = k.plug_top_r + (size - k.plug) / 2

    def square(half, r):
        return rect(cx - half, cx + half, cy - half, cy + half, r)

    rings = [(square(h + lip, sharp), 0.0)]
    if lip:
        rings.append((square(h, sharp), 2 * lip))
    rings += [(square(h, sharp), k.plug_straight), (square(top, top - sharp / 2), k.plug_h + extra)]
    return [(o, base + sign * z) for o, z in rings][::sign]


class _Plugged(Printed):
    """Plugs around a socket's centre. The clearance comes off two sides of the
    plug, so its own centre sits ``off`` beside the socket's."""

    def begin(self, rack: Rack, turn: float = 0.0):
        self.start(turn=turn)
        self.rack = rack
        self.size = rack.plug + rack.fits.stack_plug
        self.off = rack.fits.stack_plug / 2

    def pad(self, a, b, x=0.0):
        h, c = self.size / 2, self.off
        self.add(self.prism("z", rect(x + c - h, x + c + h, c - h, c + h), a, b))

    def plug(self, base, sign=1, x=0.0):
        """A plug standing on ``base``, or hanging from it when ``sign`` is -1."""
        self.add(self.loft("z", *plug_rings(self.rack, self.size, 0.0, (x + self.off, self.off), 0.0, base, sign)))

    def plug_nut(self, name, base, sign=1, x=0.0, right=False):
        """The plug's nut slot. The screw comes from the rack's left side, or its ``right``."""
        k, to_head = self.rack, 1.0 if right else -1.0
        at = (x, 0.0, base + sign * k.plug_screw_z)
        self.cut(*self.nut_slot(f"nut_{name}", self.size / 2, at, (to_head, 0, 0), (0, 1, 0), k.frame_screw, 10.0, 10.0))
        self.site(name, (x, 0, base), (0, 0, sign), (-to_head, 0, 0), StackPlug(size=k.plug, height=k.plug_h))


class RackJoiner(_Plugged):
    """Two plugs back to back: four of them hold one rack on another."""

    GAP = 0.5  # between two stacked racks

    def __init__(self, rack: Rack = MICRO):
        self.begin(rack)
        g = self.GAP / 2
        self.pad(-g - 1.0, g + 1.0)
        for sign in (1, -1):
            self.plug(sign * g, sign)
        self.plug_nut("upper", g, 1)
        self.plug_nut("lower", -g, -1)
        self.finish()


class StackConnectorBottom(_Plugged):
    """One plug on a 2 mm pad, a foot of its own."""

    PAD = 2.0

    def __init__(self, rack: Rack = MICRO):
        self.begin(rack)
        self.pad(-self.PAD, 1.0)
        self.plug(0.0)
        self.plug_nut("rack", 0.0)
        self.finish()


class RackFeet(_Plugged):
    """Slanted band with a plug at each end; one stands under the front, one
    under the back. ``as_printed`` lays the band flat on the print bed."""

    HEIGHT = 18.0
    T = 3.0  # thickness of the band
    ANGLE = 40.0  # how far it leans forward
    PLUG_Z = 0.5

    def __init__(self, rack: Rack = MICRO, as_printed: bool = False):
        self.begin(rack, 90.0 - self.ANGLE if as_printed else 0.0)
        k = rack
        dx, h, t = k.stack_dx, self.HEIGHT, self.T
        x0, x1 = dx / 2 - k.total_w / 2, dx / 2 + k.total_w / 2
        lean = math.tan(math.radians(self.ANGLE))
        front, back = lambda z: -8.0 - lean * z, lambda z: 6.0 - lean * z
        zf, zb = -3.0 / lean, -10.0 / lean
        side = [(-5.0, 0.0), (-5.0, zf), (front(-h), -h), (16.0, -h), (16.0, zb), (back(0.0), 0.0)]
        self.add(self.prism("x", side, x0, x1))
        self.keep(self.prism("y", rect(x0, x1, -h, 0.0, 5.0), -FAR, FAR))
        self.cut(self.prism("y", rect(x0 + t, x1 - t, t - h, -t, 3.0), -FAR, FAR))
        for x in (0.0, dx):
            self.pad(self.PLUG_Z - 2.0, self.PLUG_Z + 1.0, x)
            self.plug(self.PLUG_Z, 1, x)
        for name, x in (("left", 0.0), ("right", dx)):
            self.plug_nut(name, self.PLUG_Z, 1, x, right=name == "right")
        self.finish()


if __name__ == "__main__":
    show(RackFeet())
