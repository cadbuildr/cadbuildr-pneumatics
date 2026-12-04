"""Tube routing: PU / PA tubing between two push-in ports, as straight
lines joined by arcs of one bend radius, with the minimum-bend-radius check.

The kernel's ``Sweep`` takes splines, helices and composite curves but no
exact 3D line / arc path, so a route is built as **segmented tube
solids**: every straight is a hollow cylinder extruded along its own
anchor, every bend a hollow torus sector (``Lathe`` of the tube annulus
about the bend axis, like :class:`~.fittings.TubeBend`). Consecutive
segments share their end faces, so the solid is continuous and its volume
is exact: annulus area x centreline length.

* :func:`fillet_path` turns a corner polyline into lines and arcs (the
  tangent length r tan(theta / 2) must fit on both neighbouring straights,
  else :class:`~.errors.RouteError`).
* :class:`TubeRoute` is the routed tube (a part, built in the frame its
  points are given in); ``end_a`` / ``end_b`` are ``TubeEnd`` interfaces;
  ``__checks__`` reports ``pneumatics.bend_radius`` when the bend radius is
  below the tube's minimum bending radius (SMC TU / T tables).
* :func:`route_tube` routes between two ``TubePort`` interfaces already
  placed in an assembly: it seats both ends at the ports' insertion depth,
  leaves each port straight for ``lead`` mm, goes through optional ``via``
  points, adds the route and connects its ends to the ports (the tube OD
  is checked by the ``TubeEnd`` / ``TubePort`` mate).
"""

from __future__ import annotations

import math
from typing import Any, ClassVar, Dict, List, Literal, Optional, Sequence, Tuple

import numpy as np

from cadbuildr.foundation import Axis, Circle, Lathe, Line, Point, Sketch, anchor_plane
from cadbuildr.foundation.library import OneOf, part

from ._common import bom
from ._geom import COLOURS, PneumaticPart, anchor_at
from .errors import RouteError
from .fittings import tube_data
from .interfaces import TubeEnd
from .tables import TUBE_ODS

__all__ = ["TubeRoute", "fillet_path", "port_pose", "route_tube"]

Vec = Tuple[float, float, float]


def _v(p) -> np.ndarray:
    return np.asarray([float(c) for c in p], dtype=float)


def _perp(a: np.ndarray) -> np.ndarray:
    t = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    q = np.cross(a, t)
    return q / np.linalg.norm(q)


def fillet_path(points: Sequence[Sequence[float]], radius: float) -> List[Dict[str, Any]]:
    """Lines and arcs through a corner polyline: every inner corner is
    rounded with ``radius``. Returns segments ``{"kind": "line", "p0",
    "p1"}`` and ``{"kind": "arc", "center", "start", "end", "axis",
    "angle"}`` (angle in radians, counter-clockwise about ``axis``).

    Collinear corners are dropped. :class:`~.errors.RouteError` when two
    points coincide, the path reverses (180 degree corner) or the tangent
    lengths of two neighbouring bends do not fit on the straight between
    them."""
    pts = [_v(p) for p in points]
    if len(pts) < 2:
        raise RouteError("a route needs at least two points")
    clean = [pts[0]]
    for p in pts[1:]:
        if np.linalg.norm(p - clean[-1]) < 1e-9:
            raise RouteError(f"route points {clean[-1].tolist()} and {p.tolist()} coincide")
        clean.append(p)
    # drop collinear corners
    keep = [clean[0]]
    for i in range(1, len(clean) - 1):
        a = clean[i] - keep[-1]
        b = clean[i + 1] - clean[i]
        if np.linalg.norm(np.cross(a / np.linalg.norm(a), b / np.linalg.norm(b))) < 1e-9 and np.dot(a, b) > 0:
            continue
        keep.append(clean[i])
    keep.append(clean[-1])
    r = float(radius)
    corners = []
    for i in range(1, len(keep) - 1):
        a = keep[i] - keep[i - 1]
        b = keep[i + 1] - keep[i]
        ua, ub = a / np.linalg.norm(a), b / np.linalg.norm(b)
        cosang = float(np.clip(np.dot(ua, ub), -1.0, 1.0))
        theta = math.acos(cosang)  # deflection angle
        if theta > math.pi - 1e-6:
            raise RouteError(f"the route reverses at {keep[i].tolist()}: add a via point")
        t = r * math.tan(theta / 2)
        corners.append(dict(p=keep[i], ua=ua, ub=ub, theta=theta, t=t))
    # check tangent lengths fit
    for i in range(len(keep) - 1):
        seg = float(np.linalg.norm(keep[i + 1] - keep[i]))
        t0 = corners[i - 1]["t"] if i >= 1 else 0.0
        t1 = corners[i]["t"] if i < len(corners) else 0.0
        if t0 + t1 > seg + 1e-6:
            raise RouteError(
                f"bend radius {r:g} needs {t0 + t1:.1f} mm of straight between "
                f"{keep[i].tolist()} and {keep[i + 1].tolist()} (only {seg:.1f}): "
                "use a smaller radius (not below the minimum bending radius) or move the points apart"
            )
    segs: List[Dict[str, Any]] = []
    cur = keep[0]
    for c in corners:
        s = c["p"] - c["ua"] * c["t"]
        e = c["p"] + c["ub"] * c["t"]
        if np.linalg.norm(s - cur) > 1e-9:
            segs.append(dict(kind="line", p0=cur, p1=s))
        axis = np.cross(c["ua"], c["ub"])
        axis /= np.linalg.norm(axis)
        # centre: from the start point, toward the inside of the bend
        n_in = np.cross(axis, c["ua"])
        center = s + n_in * r
        segs.append(dict(kind="arc", center=center, start=s, end=e, axis=axis, angle=c["theta"]))
        cur = e
    if np.linalg.norm(keep[-1] - cur) > 1e-9:
        segs.append(dict(kind="line", p0=cur, p1=keep[-1]))
    return segs


@part(
    category="Pneumatics/Tubing",
    name="Routed tube",
    description="PU / PA tube routed through points with lines and arcs of one bend radius (segmented tube solids); checks the minimum bending radius.",
    configurations={
        "PU 6, Z route R20": dict(od=6, material="PU", points=[(0, 0, 0), (0, 0, 60), (80, 0, 60), (80, 0, 120)], radius=20),
        "PA 8, L route R50": dict(od=8, material="PA", points=[(0, 0, 0), (0, 0, 100), (120, 0, 100)], radius=50),
    },
)
class TubeRoute(PneumaticPart):
    """A routed tube. Frame: the frame the ``points`` are given in. ``end_a``
    at the first point (+Z out of the tube, against the first segment),
    ``end_b`` at the last point (+Z along the last segment); both
    ``TubeEnd``.

    Geometry: hollow cylinders on the straights, hollow torus sectors on the
    bends (``Lathe`` of the annulus OD / ID about the bend axis); volume =
    pi (OD^2 - ID^2) / 4 x centreline length. Tube OD / ID and the minimum
    bending radius: SMC TU (PU) / T (PA 12) tables (:mod:`.tables`).

    Args:
        od: tube outside diameter (4 .. 12).
        material: PU or PA.
        points: corner points (at least two), mm.
        radius: centreline bend radius (default: the tube's minimum bending
            radius).
    """

    MATERIAL: ClassVar[str] = "PU"

    def __init__(
        self,
        od: OneOf[list(TUBE_ODS)] = 6,
        material: Literal["PU", "PA"] = "PU",
        points: Optional[Sequence[Sequence[float]]] = None,
        radius: Optional[float] = None,
    ):
        mat, od, t = tube_data(material, od)
        self._init_tracking("PU" if mat == "PU" else "PA12")
        if points is None:
            points = [(0, 0, 0), (0, 0, 100)]
        r = float(t["min_bend"] if radius is None else radius)
        if r <= od / 2:
            raise RouteError(f"TubeRoute: bend radius {r:g} <= tube radius {od / 2:g}")
        segs = fillet_path(points, r)
        ro, ri = od / 2, t["ID"] / 2
        area = math.pi * (ro * ro - ri * ri)
        length = 0.0
        self._k = 0
        for s in segs:
            if s["kind"] == "line":
                L = float(np.linalg.norm(s["p1"] - s["p0"]))
                z = (s["p1"] - s["p0"]) / L
                a = self._anchor(s["p0"], z, _perp(z))
                plane = anchor_plane(a)
                self.disc(ro, 0.0, L, plane=plane)
                self.disc(ri, 0.0, L, plane=plane, cut=True)
                length += L
            else:
                self._arc(s, ro, ri, r)
                length += r * s["angle"]
        p0, p1 = _v(points[0]), _v(points[-1])
        z0 = segs[0]["p1"] - segs[0]["p0"] if segs[0]["kind"] == "line" else np.cross(segs[0]["axis"], segs[0]["start"] - segs[0]["center"])
        z0 = z0 / np.linalg.norm(z0)
        last = segs[-1]
        z1 = last["p1"] - last["p0"] if last["kind"] == "line" else np.cross(last["axis"], last["end"] - last["center"])
        z1 = z1 / np.linalg.norm(z1)
        ea = anchor_at(self, "end_a", tuple(p0), z_axis=tuple(-z0), x_axis=tuple(_perp(z0)))
        eb = anchor_at(self, "end_b", tuple(p1), z_axis=tuple(z1), x_axis=tuple(_perp(z1)))
        for anc in (ea, eb):
            self.add_interface(TubeEnd(od=od, material=mat), anc)
        self.od, self.id, self.tube_material, self.radius = od, t["ID"], mat, r
        self.min_bend_radius, self.model = t["min_bend"], t["model"]
        self.length = length
        self.segments = segs
        self.bends = sum(1 for s in segs if s["kind"] == "arc")
        self.annulus_area = area
        self.paint(COLOURS["PU"] if mat == "PU" else COLOURS["PA12"])

    def _anchor(self, origin, z, x):
        self._k += 1
        return anchor_at(self, f"seg{self._k}", tuple(float(c) for c in origin),
                         z_axis=tuple(float(c) for c in z), x_axis=tuple(float(c) for c in x))  # fmt: skip

    def _arc(self, s, ro, ri, r):
        """Torus sector: sketch plane through the bend axis (u toward the
        start point, v along the axis), the annulus at (r, 0) revolved about
        v by the bend angle."""
        u = (s["start"] - s["center"]) / r
        w = s["axis"]
        # plane normal n with x = u and y = w: n = u x w (so that n x u = w)
        n = np.cross(u, w)
        a = self._anchor(s["center"], n, u)
        ang = math.degrees(s["angle"])
        for rad, cut in ((ro, False), (ri, True)):
            sk = Sketch(anchor_plane(a))
            shape = Circle(Point(sk, r, 0.0), float(rad))
            axis = Axis(Line(sk.origin, Point(sk, 0, 1)))
            self.add_operation(Lathe(shape, axis, cut=cut, angle=ang))
            v = 2 * math.pi * r * math.pi * rad * rad * ang / 360.0
            self._track(-v if cut else v)

    def __checks__(self):
        if self.radius < self.min_bend_radius - 1e-9:
            return [
                {
                    "severity": "error",
                    "code": "pneumatics.bend_radius",
                    "message": f"{self.model} routed with R{self.radius:g} bends < minimum bending radius {self.min_bend_radius:g} mm",
                    "delta": {"radius": self.radius, "min_bend_radius": self.min_bend_radius},
                    "fix": f"route with radius >= {self.min_bend_radius:g} mm, use PU tubing or elbow fittings",
                }
            ]
        return []

    def __bom__(self):
        return bom(
            self,
            designation=f"{self.tube_material} tube {self.od}x{self.id:g} routed ({self.bends} bends, R{self.radius:g})",
            part_number=self.model,
            unit="m",
            quantity=round(self.length / 1000.0, 3),
            procurement="stock",
            vendors=[{"vendor": "SMC", "sku": self.model, "per": "m"}],
            category="Pneumatics/Tubing",
        )


def port_pose(asm: Any, interface: Any) -> Tuple[np.ndarray, np.ndarray]:
    """World position and +Z axis of an interface (an ``Interface`` node
    returned by ``component.interface(name)``) in the assembly ``asm``."""
    from cadbuildr.foundation.compute_functions import tf_in_component

    t, q = tf_in_component(interface.anchor.frame, asm)
    w, x, y, z = q
    zax = np.array([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)])
    return np.asarray(t, dtype=float), zax / np.linalg.norm(zax)


def route_tube(
    asm: Any,
    port_a: Any,
    port_b: Any,
    *,
    material: str = "PU",
    radius: Optional[float] = None,
    lead: Optional[float] = None,
    via: Sequence[Sequence[float]] = (),
    name: Optional[str] = None,
    connect: bool = True,
) -> TubeRoute:
    """Route a tube between two placed ``TubePort`` interfaces of ``asm``.

    The tube OD is the ports' OD (they must agree:
    :class:`~.errors.TubeSizeMismatch`). Each end is seated at the port's
    insertion depth and leaves the port straight for ``lead`` mm (default
    radius + OD) before bending; ``via`` points are passed through in
    order. The route is added to ``asm`` and, with ``connect``, its ends are
    connected to the ports (the loop is checked)."""
    from .errors import TubeSizeMismatch

    sa, sb = port_a.spec, port_b.spec
    od_a, od_b = float(sa.od), float(sb.od)
    if od_a != od_b:
        raise TubeSizeMismatch(
            f"route_tube: ports take {od_a:g} and {od_b:g} mm tube; use a reducer or one tube size"
        )
    _, od, t = tube_data(material, int(od_a))
    r = float(t["min_bend"] if radius is None else radius)
    lead = float(r + od if lead is None else lead)
    pa, za = port_pose(asm, port_a)
    pb, zb = port_pose(asm, port_b)
    da, db = float(sa.depth or 0.0), float(sb.depth or 0.0)
    pts = [pa - da * za, pa + lead * za]
    pts += [_v(p) for p in via]
    pts += [pb + lead * zb, pb - db * zb]
    route = TubeRoute(od=od, material=material, points=[tuple(p) for p in pts], radius=r)
    if name:
        route.name.value = name
    asm.add_component(route)
    if connect:
        asm.connect(route.interface("end_a"), port_a)
        asm.connect(route.interface("end_b"), port_b)
    return route
