"""Y bar: the corner piece at each side of the rack, top and bottom.

Frame: X from the outer face inwards, Y from the front face to the back, Z from
the plate side to the rail side. The left bar is drawn, the right one mirrored.
Everything but the magnet and hinge seats is the same at the front and the back.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import show

from ._geom import FAR, Printed, rect
from .hardware import magnet_seat, pin_bore
from .interfaces import DovetailTongue, PlateKeyway, RailSeat, StackSocket, WallHinge
from .joints import dovetail, snap_ridge
from .profile import MICRO, Rack
from .stack_ends import plug_rings

S = math.sqrt(0.5)


class YBar(Printed):
    STEPS = 10  # facets of the rounded lower edges

    def __init__(self, rack: Rack = MICRO, side: str = "left"):
        self.start(mirrored=side == "right")
        self.rack = rack
        self.side = side
        self._bar()
        for back in (False, True):
            self._dovetail(back)
        for back in (False, True):
            self._rail_seat(back)
        if rack.side_walls:
            self._magnet_seat()
            self._hinge_seat()
        for back in (False, True):
            if rack.side_walls:
                self._stack_socket(back)
            self._plate_block(back)
        self.finish()

    # a corner's own coordinates to the bar's: the back corner is the front one mirrored
    def _y(self, back, y):
        return self.rack.y_bar_len - y if back else y

    def _dir(self, back, v):
        return (v[0], -v[1], v[2]) if back else v

    def _yspan(self, back, y0, y1):
        a, b = self._y(back, y0), self._y(back, y1)
        return min(a, b), max(a, b)

    def _bar(self):
        k = self.rack
        w, d, h, r, t = k.y_bar_w, k.y_bar_len, k.bar_h, k.round_r, k.wall
        # the lower edges are rounded in steps, like the original's: a ball at the corners
        rings = []
        for i in range(self.STEPS + 1):
            a = math.radians(90.0 * i / self.STEPS)
            c, z = r * (1 - math.sin(a)), r * (1 - math.cos(a))
            q = max(r - c, 0.05)
            rings.append(([(c, c, q), (w + FAR, c), (w + FAR, d - c), (c, d - c, q)], z))
        rings.append((rings[-1][0], h))
        self.add(self.loft("z", *rings))
        self.keep(self.prism("y", [(-1, -1), (w - 2, -1), (w, 1), (w, h + 1), (-1, h + 1)], -1, d + 1))
        hollow = [(t, t, max(r - t, 0.0)), (w + 1, t), (w + 1, h + 1), (t, h + 1)]
        self.cut(self.prism("y", hollow, k.corner, d - k.corner))

    def _dovetail(self, back):
        """Dovetail, snap ridges and nut slot towards the X bar."""
        k = self.rack
        w, y = k.y_bar_w, self._y(back, k.dovetail_at)
        self.add(dovetail(self, w + 1.0, y, k.dovetail[0], k.dovetail[1] - k.fits.xy, 1.0, k.bar_h, foot=(2.0, 0.95)))
        y0, y1 = self._yspan(back, 26.0, 28.0)
        self.add(snap_ridge(self, "y", (w - 0.1, 13.5), y0, y1))
        self.cut(snap_ridge(self, "y", (w - 0.1, 2.0), y0, y1))
        ys, z = k.frame_screw_at
        at = (w - 5.0, self._y(back, ys), z)
        end = "back" if back else "front"
        self.cut(*self.nut_slot(f"nut_x_bar_{end}", 5.0, at, (1, 0, 0), (0, 0, 1), k.frame_screw, 5.0, FAR))
        tongue = DovetailTongue(neck=k.dovetail[0], head=k.dovetail[1], height=k.bar_h)
        self.site(f"x_bar_{end}", (w, self._y(back, ys), z), (1, 0, 0), (0, 0, 1), tongue)

    def _rail_seat(self, back):
        """Recess for the main rail's foot and the slanted nut slot under it."""
        k = self.rack
        z, play = k.bar_h - k.foot, k.fits.xy / 2
        y0, y1 = self._yspan(back, k.edge - play, k.edge + k.rail_front + k.rail_side_depth + play)
        self.cut(self.prism("z", rect(k.rail_x, k.rail_x + k.rail_width, y0, y1), z, z + 5))
        dx, dy = k.rail_screw
        at = (k.rail_x + dx, self._y(back, k.edge + dy), z - 5.0)
        axis, end = self._dir(back, (0, S, S)), "back" if back else "front"
        self.cut(*self.nut_slot(f"nut_rail_{end}", 5.0 / S, at, axis, (1, 0, 0), k.frame_screw, 5.0, FAR))
        self.site(f"rail_{end}", (k.rail_x, self._y(back, k.edge), z), (0, 0, 1), (1, 0, 0), RailSeat(**k.rail_foot))

    def _magnet_seat(self):
        """Post at the front with the magnet that holds the side wall shut."""
        k = self.rack
        x1 = k.edge + k.wall_slot
        x0, xf = x1 - (k.wall_slot - k.magnet_face), x1
        # the magnet looks outwards, at the side wall
        r, y, z = k.magnet_shell_r, k.magnet_y, k.bar_h + k.magnet_z
        foot = k.bar_h - 1.0
        self.add(self.prism("x", [(y - r, foot), (y + r, foot), (y + r, z + r, r), (y - r, z + r, r)], x0, xf))
        self.cut(self.prism("x", (y, z, k.magnet_r + k.fits.magnet_r), x0 - 1.0, x0 + k.magnet_h + k.fits.magnet_h))
        self.site("magnet", (x0, y, z), (-1, 0, 0), interface=magnet_seat(k))

    def _hinge_seat(self):
        """Riser and dowel hole at the back, where the side wall turns."""
        k = self.rack
        x0, x1, top = k.edge, k.edge + k.wall_slot, k.bar_h
        y0, y1 = self._yspan(True, k.edge, k.edge + 8.0)
        self.add(self.prism("z", rect(x0, x1, y0, y1), top - 1.0, top + k.riser))
        r, y = k.dowel_r + k.fits.radius, self._y(True, k.dowel_y)
        z = top - k.module_h
        slot = self._yspan(True, k.edge, k.edge + 2.5)
        self.cut(
            self.prism("z", (k.dowel_x, y, r), z, top + 2),
            self.prism("z", rect(k.dowel_x - 1, k.dowel_x + 1, *slot), z, top + 2),
        )
        self.site("dowel", (k.dowel_x, y, z), (0, 0, 1), interface=pin_bore(k))
        hinge = WallHinge(pin=2 * k.dowel_r, opens=1 if self.mirrored else -1)
        self.site("wall_hinge", (k.dowel_x, y, k.bar_h + k.wall_gap), (0, 0, 1), (1, 0, 0), hinge)

    def _stack_socket(self, back):
        """Socket in the underside for a rack foot or a joiner, with its screw."""
        k = self.rack
        size = k.plug + k.fits.stack_socket
        x0, y0 = k.plug_at, k.plug_at
        cx, cy = x0 + size / 2, self._y(back, y0 + size / 2)
        self.cut(self.loft("z", *plug_rings(k, size, 0.4, (cx, cy), lip=0.3)))
        at = (x0 - 4.0, self._y(back, y0 + k.plug / 2), k.plug_screw_z)
        end = "back" if back else "front"
        self.cut(self.countersink(f"screw_stack_{end}", 4.0, at, (-1, 0, 0), k.hole_r(k.frame_screw), k.frame_screw, 5.0, 10.0, "stack_screws"))
        foot = (x0 + k.plug / 2, self._y(back, y0 + k.plug / 2), 0)
        self.site(f"stack_{end}", foot, (0, 0, -1), (1, 0, 0), StackSocket(size=k.plug, height=k.plug_h))

    def _plate_block(self, back):
        """Block with the nut slot and the keyway for the base plate."""
        k = self.rack
        bx, by, bz = k.plate_block
        w, t = k.y_bar_w, k.wall
        y = [self._y(back, k.corner + v) for v in (-1.0, by, by, by - 2.0)]
        z = [t - 1.0, t + bz - 2.0, t + bz]
        self.add(self.prism("x", [(y[0], z[0]), (y[1], z[0]), (y[2], z[1]), (y[3], z[2]), (y[0], z[2])], w - bx, w))
        at = (w - k.plate_screw, self._y(back, k.plate_screw_y), 7.0)
        corner_r, height = k.nut_pocket(k.frame_screw, bridged=True)
        hole_r = k.hole_r(k.frame_screw)
        end, foot = "back" if back else "front", key_section(k)[0][0]
        self.cut(*self.nut_slot(f"nut_plate_{end}", at[2] - t, at, (0, 0, -1), (1, 0, 0), k.frame_screw, 5.0, 20.0, bridged=True))
        # two bridged layers carry the ceiling over the screw hole
        x, yc, ceiling, f = at[0], at[1], at[2] + height / 2, corner_r * math.sqrt(3) / 2
        self.cut(
            self.prism("z", rect(x - hole_r, x + hole_r, yc - f, yc + f), ceiling - 0.1, ceiling + k.fits.layer),
            self.prism("z", rect(x - hole_r, x + hole_r, yc - hole_r, yc + hole_r), ceiling, ceiling + 1.5 * k.fits.layer),
        )
        key = [(keyway(r + k.fits.xy, FAR), z) for r, z in key_section(k)]
        self.cut(self.loft("z", (key[0][0], 0.0), (key[1][0], key[1][1] + k.fits.overhang), at=(x, yc, 0.0)))
        self.site(f"plate_{end}", (x, yc, 0), (0, 0, -1), (1, 0, 0), PlateKeyway(foot=foot, height=t))


def key_section(k: Rack):
    """(half width, height) of the base plate's key at its foot and its top."""
    return (4.0, 0.0), (k.hole_r(k.frame_screw) + 0.5, k.wall)


def keyway(r, length):
    """Round-nosed tongue of half width ``r`` around the origin, running to +x."""
    return rect(-r, length, -r, r, (r, 0, 0, r))


if __name__ == "__main__":
    show(YBar())
