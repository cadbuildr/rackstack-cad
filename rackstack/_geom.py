"""Sketch and feature helpers shared by the printed parts.

Outlines are corner lists: ``(x, y)`` is sharp, ``(x, y, r)`` is rounded by
``r``, or chamfered by ``-r`` when it is negative. A feature is drawn in a plane
given by a point, a normal and an in-plane X; the names ``"x"``, ``"y"`` and
``"z"`` stand for the planes with outlines in (y, z), (x, z) and (x, y).
A mirrored part mirrors every plane, so both hands come from one description.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import (
    BooleanOperation,
    Circle,
    CompactPolygon,
    Extrusion,
    Loft,
    Part,
    Point,
    Sketch,
    make_anchor,
    plane_from_normal,
)
from cadbuildr.foundation.gen.models import BooleanOp
from cadbuildr.foundation.interfaces import ScrewHole

FAR = 50.0  # how far a cut that opens to the outside runs
PLANES = {
    "x": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    "y": ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0)),
    "z": ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
}


def rect(x0, x1, y0, y1, r=0.0):
    """Rectangle, counter-clockwise from (x0, y0); ``r`` is one radius or four."""
    rs = r if isinstance(r, tuple) else (r,) * 4
    return [(x0, y0, rs[0]), (x1, y0, rs[1]), (x1, y1, rs[2]), (x0, y1, rs[3])]


def vertices(points, flip):
    """Corner list to polyline vertices with bulges (tan of a quarter of the arc)."""
    s = -1.0 if flip else 1.0
    pts = [(p[0], s * p[1], p[2] if len(p) > 2 else 0.0) for p in points]
    out = []
    for i, (x, y, r) in enumerate(pts):
        if not r:
            out.append((x, y))
            continue
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        ua, ub = math.atan2(a[1] - y, a[0] - x), math.atan2(b[1] - y, b[0] - x)
        opening = (ua - ub) % (2 * math.pi)
        half = min(opening, 2 * math.pi - opening) / 2
        t = -r if r < 0 else r / math.tan(half)
        bulge = 0.0 if r < 0 else math.tan((math.pi - 2 * half) / 4) * (1 if opening < math.pi else -1)
        out.append((x + t * math.cos(ua), y + t * math.sin(ua), bulge))
        out.append((x + t * math.cos(ub), y + t * math.sin(ub)))
    n = len(out)  # in a full round two arcs meet in one vertex
    return [q for i, q in enumerate(out) if len(q) > 2 or math.dist(q, out[(i + 1) % n][:2]) > 1e-6]


class Printed(Part):
    """Base of the printed parts. Solids are gathered as one boolean tree and
    added at the end by :meth:`finish`."""

    COLOR = "#2f6f8f"

    def start(self, mirrored: bool = False, turn: float = 0.0):
        """``turn`` leans the whole part back about X, in degrees."""
        self.mirrored = mirrored
        self._lean = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.body = None

    # planes and sketches
    def _place(self, v):
        c, s = self._lean
        return (-v[0] if self.mirrored else v[0], c * v[1] - s * v[2], s * v[1] + c * v[2])

    def _sketch(self, plane, level, at):
        n, x = PLANES[plane] if isinstance(plane, str) else plane
        if plane == "y":
            level = -level
        length = math.hypot(*n)
        point = tuple(p + level * c / length for p, c in zip(at, n))
        return Sketch(plane_from_normal(self, self._place(point), self._place(n), x_dir=self._place(x)))

    def _shape(self, outline, plane, level, at):
        sk = self._sketch(plane, level, at)
        if isinstance(outline, tuple):  # (x, y, radius)
            x, y, r = outline
            return Circle(Point(sk, x, -y if self.mirrored else y), r)
        return CompactPolygon.from_points(sk, vertices(outline, self.mirrored))

    # solids
    def prism(self, plane, outline, a, b, at=(0.0, 0.0, 0.0)):
        """``outline`` extruded from level ``a`` to ``b`` along the plane's axis."""
        a, b = min(a, b), max(a, b)
        shape = self._shape(outline, plane, b if plane == "y" else a, at)
        return Extrusion(shape, start=0.0, end=float(b - a))

    def loft(self, plane, *rings, at=(0.0, 0.0, 0.0)):
        """Straight-sided solid through ``(outline, level)`` rings with equal corner counts."""
        return Loft([self._shape(o, plane, z, at) for o, z in rings], ruled=True)

    def countersink(self, name, grip, at, out, hole_r, screw, shank, head, group="screws"):
        """Screw hole with its head's face at ``at``: ``shank`` deep beyond the cone,
        ``head`` high above the face, along ``out``. The screw passes ``grip``
        of this part; its interface is ``name``."""
        self.site(name, at, out, interface=ScrewHole(size=screw.size, depth=grip), group=group)
        x = (0.0, 1.0, 0.0) if abs(out[0]) > 0.5 else (1.0, 0.0, 0.0)
        r = screw.head_r
        rings = [((0.0, 0.0, hole_r), -screw.head_h - shank), ((0.0, 0.0, hole_r), -screw.head_h), ((0.0, 0.0, r), 0.0)]
        if head:
            rings.append(((0.0, 0.0, r), head))
        return self.loft((out, x), *rings, at=at)

    def nut_slot(self, name, grip, at, axis, toward, screw, back, front, bridged=False, group="nuts"):
        """Pocket for a nut that slides in from ``toward``, and its screw hole:
        ``back`` against ``axis``, ``front`` along it. The screw's head is on the
        ``axis`` side, so the nut bears on that face of the pocket: there sits
        the interface ``name``. ``grip`` is the material from that face to the joint."""
        corner_r, height = self.rack.nut_pocket(screw, bridged)
        hole_r = self.rack.hole_r(screw)
        seat = tuple(p + height / 2 * a for p, a in zip(at, axis))
        self.site(name, seat, tuple(-a for a in axis), toward, ScrewHole(size=screw.size, depth=grip - height / 2), group)
        h, f = corner_r / 2, corner_r * math.sqrt(3) / 2
        plane = (axis, toward)
        pocket = [(-corner_r, 0.0), (-h, -f), (FAR, -f), (FAR, f), (-h, f)]
        return [
            self.prism(plane, pocket, -height / 2, height / 2, at),
            self.prism(plane, (0.0, 0.0, hole_r), -back, front, at),
        ]

    # booleans
    def _apply(self, op, solids):
        if self.body is None:
            self.body, solids = solids[0], solids[1:]
        if solids:
            self.body = BooleanOperation(target=self.body, tools=list(solids), op=op)

    def add(self, *solids):
        self._apply(BooleanOp.UNION, solids)

    def cut(self, *solids):
        self._apply(BooleanOp.SUBTRACT, solids)

    def keep(self, *solids):
        """Keep what the body shares with every solid."""
        for s in solids:
            self._apply(BooleanOp.INTERSECT, (s,))

    # sites
    def site(self, name, at, out, x=None, interface=None, group=None):
        """Mating anchor: +Z points out of the part. ``interface`` says what fits there."""
        anchor = make_anchor(name, self._place(at), z_axis=self._place(out), x_axis=self._place(x) if x else None)
        self.add_anchor(anchor)
        if interface is not None:
            self.add_interface(interface, anchor, group=group)

    def finish(self):
        self.add_operation(self.body)
        self.paint(self.COLOR)
