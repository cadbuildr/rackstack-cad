"""How the printed parts meet: one interface type for each kind of joint.

Screws, nuts and pins use the shared types (``ScrewHole``, ``Bore``), magnets
those of ``cadbuildr-fabrication``. The types here cover the joints between two
prints. Each takes the sizes both sides must agree on, so parts of two racks
that do not fit each other do not connect.
"""

from __future__ import annotations

import math

from cadbuildr.foundation.interfaces import Interface, Mate, mate_rule

WALL_OPEN = 120.0  # degrees a side wall may turn


class DovetailTongue(Interface):
    """Side face of a Y bar at its frame screw (+Z out of the face, +X up)."""

    PARAMS = ("neck", "head", "height")
    ROLE = "male"


class DovetailSlot(Interface):
    """End face of an X bar at its frame screw (+Z out of the face, +X up)."""

    PARAMS = ("neck", "head", "height")
    ROLE = "female"


class RailFoot(Interface):
    """End of a main rail, at its outer front corner (+Z out of the end)."""

    PARAMS = ("width", "depth", "sink")
    ROLE = "male"


class RailSeat(Interface):
    """Recess in a Y bar for the end of a main rail (+Z towards the rail)."""

    PARAMS = ("width", "depth", "sink")
    ROLE = "female"


class PlateKey(Interface):
    """Tongue of the base plate at its screw (+Z out of the rack)."""

    PARAMS = ("foot", "height")
    ROLE = "male"


class PlateKeyway(Interface):
    """Keyway in a Y bar at the base plate's screw (+Z out of the rack)."""

    PARAMS = ("foot", "height")
    ROLE = "female"


class StackPlug(Interface):
    """Foot of a stacking plug (+Z along the plug)."""

    PARAMS = ("size", "height")
    ROLE = "male"


class StackSocket(Interface):
    """Mouth of a stacking socket (+Z out of the socket)."""

    PARAMS = ("size", "height")
    ROLE = "female"


class WallEnd(Interface):
    """End of a side wall on its hinge pin's axis (+Z out of the end)."""

    PARAMS = ("pin",)
    ROLE = "male"


class WallHinge(Interface):
    """Where the end of a side wall turns above a Y bar, on the pin's axis
    (+Z towards the wall). ``opens`` is the turning direction, 1 or -1."""

    PARAMS = ("pin", "opens")
    ROLE = "female"


@mate_rule(DovetailTongue, DovetailSlot, equal=["neck", "head", "height"])
def bar_on_bar(tongue, slot, ctx):
    """An X bar slid over a Y bar's dovetail, faces together."""


@mate_rule(RailFoot, RailSeat, equal=["width", "depth", "sink"])
def rail_in_seat(foot, seat, ctx):
    """A main rail standing in its recess."""


@mate_rule(PlateKey, PlateKeyway, flip=False, equal=["foot", "height"])
def plate_in_keyway(key, keyway, ctx):
    """A base plate flush with the bar's outer face."""


@mate_rule(StackPlug, StackSocket, equal=["size", "height"])
def plug_in_socket(plug, socket, ctx):
    """A foot bar or a joiner pushed into the rack."""


@mate_rule(WallEnd, WallHinge, joint="revolute", equal=["pin"])
def wall_on_hinge(end, hinge, ctx):
    """A side wall that turns about its two pins, from shut (0) to open."""
    limits = sorted((0.0, hinge.opens * math.radians(WALL_OPEN)))
    return Mate(limits={"angle": tuple(limits)})
