"""Callables with JSON arguments for targets.json: ``rack`` is a size name."""

from rackstack import (
    SIZES,
    HingeModule,
    MagnetModule,
    MainRail,
    RackFeet,
    RackJoiner,
    SideWall,
    StackConnectorBottom,
    XBar,
    XYPlate,
    YBar,
)


def _sized(cls):
    def make(rack, **args):
        return cls(SIZES[rack], **args)

    make.__name__ = cls.__name__
    return make


y_bar, x_bar, main_rail, side_wall, xy_plate, rack_feet, rack_joiner = map(
    _sized, (YBar, XBar, MainRail, SideWall, XYPlate, RackFeet, RackJoiner)
)
stack_connector, hinge_module, magnet_module = map(_sized, (StackConnectorBottom, HingeModule, MagnetModule))
