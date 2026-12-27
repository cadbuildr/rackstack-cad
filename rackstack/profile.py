"""The rack profile: the sizes you choose and every dimension two parts share.

Change ``Rack`` or ``Fits`` here and all the parts follow. Names keep close to
the original's ``config/rackFrame.scad``, ``config/print.scad`` and
``rack/sharedVariables.scad``. Units are millimetres.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

U = 44.45  # one rack unit, EIA-310
U_HOLES = (6.35, 22.225, 38.1)  # hole heights in one unit


@dataclass(frozen=True)
class Fits:
    """Print clearances. They are taken out of the socket, never off the plug."""

    xy: float = 0.25  # across the layers' plane; a socket is this much wider
    overhang: float = 0.5  # extra depth under a bridged ceiling
    layer: float = 0.3  # layer height, for the bridges over screw holes
    stack_plug: float = -0.2  # stacking plug, on its 10 mm square
    stack_socket: float = 0.2
    magnet_r: float = 0.1
    magnet_h: float = 0.05

    @property
    def radius(self) -> float:
        return self.xy / 2


@dataclass(frozen=True)
class Screw:
    """A screw with its countersunk head and its nut, bare sizes."""

    size: str
    d: float
    head_r: float
    head_h: float
    nut_flats: float
    nut_h: float


M3 = Screw("M3", 3.0, 3.0, 1.7, 5.41, 2.2)
M4 = Screw("M4", 4.0, 4.0, 2.3, 6.89, 3.07)


@dataclass(frozen=True)
class Rack:
    """One rack frame. ``width`` and ``depth`` are the largest device it takes.

    ``units`` replaces the even hole spacing by the EIA-310 one (three holes in
    44.45 mm). ``side_walls=False`` drops the side walls and the strip of the Y
    bars that carries them; the stacking sockets sit in that strip and go too.
    """

    width: float = 180.0
    depth: float = 180.0
    holes: int = 12
    pitch: float = 10.0
    units: int | None = None
    side_walls: bool = True
    round_r: float = 5.0
    fits: Fits = field(default_factory=Fits)
    frame_screw: Screw = M3
    mount_screw: Screw = M4

    # main rail
    foot = 3.0  # end plates, sunk into the Y bars
    rail_front = 8.0  # depth of the front leg, holds the nuts
    rail_side = 2.5  # thickness of the side leg
    rail_side_depth = 19.0
    rail_width = 12.0
    hole_to_outer = 7.0  # mounting hole to the rail's outer edge
    side_hole_y = 23.0  # side holes, from the front face
    rail_margin = 10.0  # foot plate to the first unit, EIA spacing

    # Y and X bars
    bar_h = 15.0
    wall = 3.0
    corner = 32.0  # length of the solid corner of a Y bar, width of an X bar
    end_wall = 8.0  # thickness of an X bar's ends
    edge = 3.0  # slots to the front face
    rail_inset = 2.0  # rail slot to the inner side face
    dovetail_at = 14.0  # dovetail, from the front face
    dovetail = (12.0, 15.0)  # width at its neck and its head
    frame_screw_at = (27.0, 8.0)

    # side wall and what it hangs on
    wall_slot = 7.0
    side_wall_t = 2.5
    module_len = 20.0
    module_h = 3.0
    magnet_r = 3.0
    magnet_h = 2.0
    magnet_face = 2.0  # magnet face to the inner side of the module
    dowel_r = 1.5
    dowel_len = 10.0
    riser = 0.5  # the hinge lifts the wall off the bar
    wall_gap = 0.8  # riser and play, at each end of the wall

    # stacking plugs
    plug = 10.0
    plug_h = 10.0
    plug_straight = 3.0
    plug_top_r = 3.0
    plug_screw_z = 6.0
    plug_at = 5.0  # socket to the Y bar's outer faces

    # base plate
    plate_block = (12.0, 14.0, 10.0)
    plate_screw = 6.0  # screw to the block's corner, both ways
    plate_gap = 1.0

    @property
    def rail_holes(self) -> list[float]:
        """Heights of the mounting holes above the rail's lower end."""
        if self.units is None:
            return [self.foot + self.pitch * i for i in range(1, self.holes + 1)]
        base = self.foot + self.rail_margin
        return [base + U * u + h for u in range(self.units) for h in U_HOLES]

    @property
    def rail_h(self) -> float:
        clear = self.pitch * (self.holes + 1) if self.units is None else U * self.units + 2 * self.rail_margin
        return clear + 2 * self.foot

    @property
    def y_bar_w(self) -> float:
        strip = self.wall_slot + self.edge if self.side_walls else 0.0
        return self.rail_inset + self.rail_width + self.rail_inset + strip

    @property
    def y_bar_len(self) -> float:
        return self.depth + 2 * self.rail_inset

    @property
    def x_bar_len(self) -> float:
        return self.width - 2 * self.rail_inset

    @property
    def total_w(self) -> float:
        return 2 * self.y_bar_w + self.x_bar_len

    @property
    def total_h(self) -> float:
        """Without feet."""
        return self.rail_h + 2 * (self.bar_h - self.foot)

    @property
    def rail_foot(self) -> dict[str, float]:
        """Section of a main rail's end and how deep it sinks into a Y bar."""
        return dict(width=self.rail_width, depth=self.rail_front + self.rail_side_depth, sink=self.foot)

    @property
    def panel_holes(self) -> list[int]:
        """Numbers of the rail holes that hold an M4 nut for a front panel: the
        outer two of each EIA-310 unit. With even spacing the panel decides."""
        if self.units is None:
            return []
        return [3 * u + i for u in range(self.units) for i in (1, 3)]

    @property
    def mount_span(self) -> float:
        """Between the left and right mounting holes."""
        return self.width + 2 * (self.rail_width - self.hole_to_outer)

    @property
    def rail_x(self) -> float:
        """Rail slot, from the Y bar's outer face."""
        return self.y_bar_w - self.rail_width - self.rail_inset

    @property
    def rail_screw(self) -> tuple[float, float]:
        """Rail's slanted frame screw where it crosses the nut, 5 mm under the foot."""
        return self.rail_side + 5.0, self.rail_front + 2.0

    @property
    def wall_len_z(self) -> float:
        return self.rail_h - 2 * self.foot - 2 * self.wall_gap

    @property
    def wall_w(self) -> float:
        return self.edge + self.wall_slot + self.rail_inset - 0.2

    @property
    def magnet_shell_r(self) -> float:
        return self.magnet_r + self.fits.magnet_r + 1.0

    @property
    def magnet_y(self) -> float:
        """Magnet centre from the rack's front face."""
        return self.magnet_shell_r + self.edge + 2.0

    @property
    def magnet_z(self) -> float:
        """Magnet centre above the Y bar."""
        return self.magnet_shell_r + self.wall_gap + 1.0

    @property
    def dowel_y(self) -> float:
        """Dowel centre from the rack's back face."""
        return self.edge + self.dowel_r + self.fits.radius

    @property
    def dowel_x(self) -> float:
        return self.edge + self.wall_slot / 2

    @property
    def plate_screw_y(self) -> float:
        """Base plate screw from the front face."""
        return self.corner + self.plate_screw

    @property
    def stack_dx(self) -> float:
        return self.total_w - 2 * (self.plug_at + self.plug / 2)

    def nut_pocket(self, screw: Screw, bridged: bool = False) -> tuple[float, float]:
        """Corner radius and height of the pocket a nut slides into."""
        corner_r = (screw.nut_flats * 2 / math.sqrt(3) + self.fits.xy) / 2
        return corner_r, screw.nut_h + (self.fits.overhang if bridged else self.fits.xy)

    def hole_r(self, screw: Screw) -> float:
        return screw.d / 2 + self.fits.radius


NANO = Rack(105.0, 105.0, 10)
MICRO = Rack(180.0, 180.0, 12)
MINI = Rack(205.0, 205.0, 16)
SIZES = {"nano": NANO, "micro": MICRO, "mini": MINI}


def ten_inch(units: int = 4, depth: float = 205.0) -> Rack:
    """Rails for 10 inch front panels: 236.525 mm between holes, EIA-310 heights.

    Mounting screws stay M4. Without side walls, because a 254 mm wide panel
    reaches over the strip where the walls stand.
    """
    return Rack(width=226.525, depth=depth, units=units, side_walls=False)


def rack(size: str | Rack) -> Rack:
    return size if isinstance(size, Rack) else SIZES[size]
