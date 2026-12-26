"""Details that a Y bar and an X bar share."""

from __future__ import annotations


def dovetail(part, x, y, neck, head, extra, height, foot, reach=2.0, back=2.0, widen=1.2, plane=None):
    """An upright dovetail that points along +X from ``x``.

    ``neck`` and ``head`` are its widths, ``extra`` the straight part of the head.
    The lowest layers shrink or grow by ``foot`` = (height, scale) against
    elephant's foot; the top 5 mm widen by ``widen`` to lead the parts together.
    """
    low, scale = foot
    top = height - 5.0

    def section(sx=1.0, sw=1.0):
        a, b = neck / 2 * sw, head / 2 * sw
        half = [(-back * sx, a), (0.0, a), (reach * sx, b), ((reach + extra) * sx, b)]
        return [(u, -v) for u, v in half] + [(u, v) for u, v in reversed(half)]

    plane = plane or ((0, 0, 1), (1, 0, 0))
    at = (x, y, 0.0)
    rings = (section(scale, scale), 0.0), (section(), low), (section(), top), (section(sw=widen), height)
    return part.loft(plane, *rings, at=at)


def snap_ridge(part, plane, centre, a, b, r=0.5):
    """Round ridge, or its groove, that clicks two bars together."""
    return part.prism(plane, (*centre, r), a - r / 2, b + r / 2)
