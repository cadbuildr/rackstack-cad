"""The assembled rack, with every screw, nut, pin and magnet.

The lower left Y bar is fixed and the rest is connected to it, interface to
interface. The upper bars are the same two prints turned over, and each main
rail fits any corner, so one side of the rack is the other one turned. Where a
part touches several others, each of these joints is connected too: a size that
does not close raises an error. The side walls hang on hinges and open.
"""

from __future__ import annotations

import math
from collections import Counter

from cadbuildr.foundation import Assembly, show

from .hardware import bought_key, dowel, frame_screw, magnet, nut, panel_nut, plate_screw
from .interfaces import WALL_OPEN
from .main_rail import MainRail
from .profile import MICRO, Rack
from .side_wall import SideWall
from .stack_ends import RackFeet
from .x_bar import XBar
from .xy_plate import XYPlate
from .y_bar import YBar

ENDS = ("front", "back")
SIDES = ("left", "right")


class RackFrame(Assembly):
    """One rack. ``walls`` opens the left and right side wall, in degrees.

    ``printed`` and ``bought`` hold its parts by name; ``counts`` adds them up.
    """

    def __init__(self, rack: Rack = MICRO, walls: tuple[float, float] = (0.0, 0.0), feet: bool = True):
        self.rack = rack
        self.printed, self.bought = {}, {}
        self.mated = []  # every interface that has a counterpart
        base = self._print("lower_left", YBar(rack))
        self.ground(base)
        self._level("lower", base)
        self._rails()
        self.hinges = [self._wall(side, turn) for side, turn in zip(SIDES, walls)] if rack.side_walls else []
        if rack.side_walls and feet:
            self._feet()
        self._screws_and_nuts()

    def connect(self, a, b, **how):
        self.mated += (a, b)
        return super().connect(a, b, **how)

    # prints
    def _print(self, name, part):
        part.name.value = name
        self.printed[name] = part
        return part

    def _join(self, a, ia, b, ib, **how):
        return self.connect(self.printed[a].interface(ia), self.printed[b].interface(ib), **how)

    def _level(self, level, left):
        """Two X bars, the second Y bar and the plate, from the left bar on."""
        turned = level == "upper"
        self._print(f"{level}_right", YBar(self.rack, "left" if turned else "right"))
        for end in ENDS:
            bar = self._print(f"{level}_{end}", XBar(self.rack)).name.value
            ways = ("far", "near") if (end == "front") != turned else ("near", "far")
            for side, way in zip(SIDES, ways):
                self._join(f"{level}_{side}", f"x_bar_{end}", bar, way)
        self._print(f"{level}_plate", XYPlate(self.rack))
        for side in SIDES:
            for end in ENDS:
                corner = ENDS[1 - ENDS.index(end)] if turned else end
                self._join(f"{level}_{side}", f"plate_{end}", f"{level}_plate", f"{side}_{corner}")

    def _rails(self):
        """The four main rails and the upper level that stands on them."""
        ways = {("front", "left"): "bottom", ("back", "left"): "top", ("front", "right"): "top", ("back", "right"): "bottom"}
        for (end, side), way in ways.items():
            self._print(f"rail_{end}_{side}", MainRail(self.rack))
            self._join(f"lower_{side}", f"rail_{end}", f"rail_{end}_{side}", way)
        upper = self._print("upper_left", YBar(self.rack, "right"))
        other = {"top": "bottom", "bottom": "top"}
        for i, ((end, side), way) in enumerate(ways.items()):
            self._join(f"rail_{end}_{side}", other[way], f"upper_{side}", f"rail_{end}")
            if i == 0:
                self._level("upper", upper)

    def _wall(self, side, turn):
        """A side wall with its two pins and four magnets."""
        name = f"wall_{side}"
        wall = self._print(name, SideWall(self.rack, side))
        lower, upper = self.printed[f"lower_{side}"], self.printed[f"upper_{side}"]
        sign = -1 if side == "left" else 1
        hinge = self._join(f"lower_{side}", "wall_hinge", name, "hinge", angle=sign * math.radians(turn))
        # one pin stands in the lower bar, the other in the wall's upper end
        self._buy(f"pin_{side}_lower", dowel(), "end_a", lower.interface("dowel"))
        self._buy(f"pin_{side}_upper", dowel(), "end_a", wall.interface("dowel_upper"))
        for level, bar in (("lower", lower), ("upper", upper)):
            self._buy(f"magnet_{level}_{side}", magnet(), "seat", bar.interface("magnet"))
            self._buy(f"magnet_wall_{side}_{level}", magnet(), "seat", wall.interface(f"magnet_{level}"))
        return hinge.joint

    def _feet(self):
        for end in ENDS:
            self._print(f"feet_{end}", RackFeet(self.rack))
            for side in SIDES:
                self._join(f"lower_{side}", f"stack_{end}", f"feet_{end}", side)

    # bought parts
    def _buy(self, name, part, by, where):
        """Put a bought part on ``where``, an interface of the print that holds it."""
        part.name.value = name
        self.bought[name] = part
        self.connect(part.interface(by), where)

    def _screws_and_nuts(self):
        """One in every hole of the frame. The upper stacking sockets stay free."""
        for name, part in self.printed.items():
            groups = {n.group.value for n in part.interfaces if n.group is not None}
            for kind, make, by in (("screws", frame_screw if isinstance(part, (XBar, MainRail)) else plate_screw, "head_seat"),
                                   ("nuts", nut, "bottom")):  # fmt: skip
                for hole in part.group(kind) if kind in groups else ():
                    self._buy(f"{name}_{hole.anchor.name.value}", make(), by, hole)
            if name.startswith("lower") and self._has_feet and "stack_screws" in groups:
                for hole in part.group("stack_screws"):
                    self._buy(f"{name}_{hole.anchor.name.value}", plate_screw(), "head_seat", hole)
            if name.startswith("rail_front"):
                for i in self.rack.panel_holes:
                    self._buy(f"{name}_nut_{i}", panel_nut(), "bottom", part.interface(f"nut_{i}"))

    @property
    def _has_feet(self):
        return "feet_front" in self.printed

    def counts(self) -> tuple[Counter, Counter]:
        """How many of each print and of each bought part are in this rack."""
        prints = Counter((type(p).__name__, getattr(p, "side", None)) for p in self.printed.values())
        return prints, Counter(bought_key(p) for p in self.bought.values())


if __name__ == "__main__":
    show(RackFrame())
