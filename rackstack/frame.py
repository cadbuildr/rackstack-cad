"""The assembled rack: every part sits on the anchors it is screwed or clicked to.

The lower left Y bar is fixed. The upper bars are the same two prints turned
over, and each main rail fits any corner, so one side of the rack is the other
one turned. The side walls hang on hinges and open.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import Assembly, BoolParameter, FloatParameter, JointLimits, RevoluteJoint, RigidJoint, show

from .main_rail import MainRail
from .profile import MICRO, Rack
from .side_wall import SideWall
from .stack_ends import RackFeet
from .x_bar import XBar
from .xy_plate import XYPlate
from .y_bar import YBar

WALL_OPEN = 120.0  # degrees a side wall may turn


class RackFrame(Assembly):
    """One rack. ``walls`` opens the left and right side wall, in degrees."""

    def __init__(self, rack: Rack = MICRO, walls: tuple[float, float] = (0.0, 0.0), feet: bool = True):
        self.rack = rack
        base = YBar(rack)
        base.name.value = "lower_left"
        self.add_component(base)
        other = self._level("lower", base)
        rail = self._put("rail_front_left", MainRail(rack), base.anchor("rail_front"), "bottom")
        self._put("rail_back_left", MainRail(rack), base.anchor("rail_back"), "top")
        self._put("rail_front_right", MainRail(rack), other.anchor("rail_front"), "top")
        self._put("rail_back_right", MainRail(rack), other.anchor("rail_back"), "bottom")
        self._level("upper", self._put("upper_left", YBar(rack, "right"), rail.anchor("top"), "rail_front"))
        if rack.side_walls:
            self.hinges = [self._wall(side, bar, turn) for side, bar, turn in
                           (("left", base, walls[0]), ("right", other, walls[1]))]  # fmt: skip
            if feet:
                for end in ("front", "back"):
                    self._put(f"feet_{end}", RackFeet(rack), base.anchor(f"stack_{end}"), "left")

    def _put(self, name, part, on, by, flip=True):
        """Fasten ``part`` by its anchor ``by`` onto the placed anchor ``on``."""
        part.name.value = name
        self.add_joint(RigidJoint(on, part.anchor(by), flip=BoolParameter(value=flip)))
        return part

    def _level(self, level, bar):
        """The two X bars, the second Y bar and the plate on the first ``bar``."""
        turned = level == "upper"
        front = self._put(f"{level}_front", XBar(self.rack), bar.anchor("x_bar_front"), "near" if turned else "far")
        self._put(f"{level}_back", XBar(self.rack), bar.anchor("x_bar_back"), "far" if turned else "near")
        other = YBar(self.rack, "left" if turned else "right")
        self._put(f"{level}_right", other, front.anchor("far" if turned else "near"), "x_bar_front")
        self._put(f"{level}_plate", XYPlate(self.rack), bar.anchor("plate_front"),
                  "left_back" if turned else "left_front", flip=False)  # fmt: skip
        return other

    def _wall(self, side, bar, turn):
        wall = SideWall(self.rack, side)
        wall.name.value = f"wall_{side}"
        sign = -1 if side == "left" else 1
        limits = sorted((0.0, sign * math.radians(WALL_OPEN)))
        hinge = RevoluteJoint(
            parent_anchor=bar.anchor("wall_hinge"),
            child_anchor=wall.anchor("hinge"),
            angle=FloatParameter(value=sign * math.radians(turn)),
            flip=BoolParameter(value=True),
            limits=JointLimits(min=FloatParameter(value=limits[0]), max=FloatParameter(value=limits[1])),
        )
        self.add_joint(hinge)
        return hinge


if __name__ == "__main__":
    show(RackFrame())
