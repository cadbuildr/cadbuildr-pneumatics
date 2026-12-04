"""Festo VUVG valve islands: valves, VABM manifold rails, blanking plates,
VTUG / MPA-L terminal envelopes and the :class:`ValveIsland` configurator.

Dimensions: Festo "Solenoid valves VUVG / Valve terminals VTUG" catalogue
2017/02 (https://docs.rs-online.com/9a74/0900766b815c34bf.pdf) and the
MPA-L data sheets listed in :mod:`.tables`.

* :class:`VUVGValve` -- an in-line (``L``) or semi in-line (``S``) VUVG
  valve, size 10 / 14 / 18: aluminium body B1 x L7 x H with the operator
  heads to the overall length L1, ports 3 / 1 / 5 underneath at the
  catalogue pitch (L9 / L12), ports 2 / 4 on top at L10 (threaded, or a
  push-in connector ``Q..`` carrying a :class:`~.interfaces.TubePort`), the
  two through holes D2 for screwing valves together, and the M8 electrical
  connection box (``R8``). Its ``order_code`` follows the catalogue
  grammar, e.g. ``VUVG-L14-M52-MT-Q8-1R8L``.
* :class:`VABMRail` -- the VABM-L1-..S manifold rail for in-line valves:
  width, height, grid, length table L1 = a + grid x n, end ports 1 / 3 / 5
  at the catalogue edge distances and height, ducts, mounting holes and a
  ``ValveSeat`` per position.
* :class:`VUVGBlankingPlate` (VABB) closes an unused position.
* :class:`VTUGRail`, :class:`TerminalEndPlate` and
  :class:`ElectricalInterfaceEnvelope` (VAEM multi-pin / IO-Link, AS-i)
  build the centrally wired VTUG layout; :class:`VTUGEnvelope` and
  :class:`MPALEnvelope` are single keep-outs with the real grid and ports.
* :class:`ValveIsland` places the rail, valves, blanking plates, end plate
  and electrical interface, and exposes every station's ports 2 / 4
  (``station{i}_2`` / ``station{i}_4``: ``TubePort`` with push-in ports);
  ``bom_lines()`` lists the Festo order codes.
"""

from __future__ import annotations

import math
import re
from typing import Any, ClassVar, Dict, List, Optional, Sequence

from cadbuildr.foundation import Assembly
from cadbuildr.foundation.interfaces import PlaneFace, ScrewHole
from cadbuildr.foundation.library import Num, OneOf, assembly, part

from ._common import bom, int_key, pick
from ._geom import COLOURS, PneumaticPart, anchor_at, named
from .errors import PartNumberError, UnknownSize, unknown
from .interfaces import PortThread, TubePort, ValveFace, ValveSeat
from .tables import (
    KQ2T,
    MPAL,
    MPAL_COMMON,
    VABM_POSITIONS,
    VABM_S,
    VAEM,
    VTUG,
    VTUG_POSITIONS,
    VUVG,
)
from .threads import thread_spec

__all__ = [
    "ELECTRICAL",
    "ElectricalInterfaceEnvelope",
    "MPALEnvelope",
    "TerminalEndPlate",
    "VABMRail",
    "VTUGEnvelope",
    "VTUGRail",
    "VUVGBlankingPlate",
    "VUVGValve",
    "VUVG_FUNCTIONS",
    "ValveIsland",
    "parse_vuvg",
    "vuvg_code",
]

# Valve functions (catalogue "Overview of valve functions"): code -> coils,
# description, permitted reset codes per size ("" = none).
VUVG_FUNCTIONS: Dict[str, Dict[str, Any]] = {
    "M52": dict(coils=1, name="5/2 single solenoid"),
    "B52": dict(coils=2, name="5/2 double solenoid"),
    "P53C": dict(coils=2, name="5/3 mid-position closed"),
    "P53U": dict(coils=2, name="5/3 mid-position pressurised"),
    "P53E": dict(coils=2, name="5/3 mid-position exhausted"),
    "T32C": dict(coils=2, name="2x 3/2 normally closed"),
    "T32U": dict(coils=2, name="2x 3/2 normally open"),
    "T32H": dict(coils=2, name="2x 3/2 1 NC + 1 NO"),
}
_ALIASES = {
    "5/2 single solenoid": "M52", "5/2 single": "M52", "5/2 double solenoid": "B52",
    "5/2 double": "B52", "5/3 closed centre": "P53C", "5/3 closed": "P53C",
    "5/3 pressure centre": "P53U", "5/3 pressurised": "P53U",
    "5/3 exhaust centre": "P53E", "5/3 exhausted": "P53E",
}  # fmt: skip
# Reset method for M52 per size (catalogue order codes): pneumatic spring
# A (size 14) / pneumatic-mechanical R (sizes 10, 18), or mechanical M.
_M52_RESET = {10: ("R", "M"), 14: ("A", "M"), 18: ("R", "M")}
_OVERRIDES = {"H": "non-detenting", "S": "covered", "T": "non-detenting / detenting",
              "Y": "detenting"}  # fmt: skip
_BOXES = {"R8": "M8 3-pin plug", "R1": "M8 4-pin plug", "H2": "connection pattern H",
          "H3": "connection pattern H, vertical", "S2": "connection pattern S",
          "S3": "connection pattern S, vertical", "P3": "no connection box",
          "T1": "plug-in (valve terminal)"}  # fmt: skip
_VOLTS = {"1": "24 V DC", "5": "12 V DC", "4": "5 V DC"}

ELECTRICAL = ("individual", "AS-i", "multipin", "multipin flat cable", "IO-Link")


def _function(f: Any) -> str:
    key = _ALIASES.get(str(f).strip(), str(f).strip().upper())
    if key not in VUVG_FUNCTIONS:
        raise unknown("VUVG valve function", f, list(VUVG_FUNCTIONS) + list(_ALIASES))
    return key


def _default_reset(size: int, func: str) -> str:
    if func == "M52":
        return "M"
    if func.startswith("T32"):
        return "A"
    return ""


def vuvg_code(
    size: int = 14,
    function: str = "M52",
    port: Optional[str] = None,
    *,
    design: str = "L",
    reset: Optional[str] = None,
    external_pilot: bool = False,
    override: str = "T",
    voltage: str = "1",
    box: str = "R8",
    led: bool = True,
) -> str:
    """The VUVG order code (catalogue "Order code" pages), e.g.
    ``vuvg_code(14, "M52", "Q8")`` -> ``VUVG-L14-M52-MT-Q8-1R8L``.

    Fields: ``VUVG-{L|S}{size}-{function}-{reset}{Z}{override}-{port}-
    {voltage}{box}{L}``. Raises :class:`~.errors.PartNumberError` for a
    combination the catalogue does not list."""
    size = int_key(VUVG, size, "VUVG size")
    d = VUVG[size]
    func = _function(function)
    port = str(port or _default_port(size))
    if port not in d["ports"]:
        raise PartNumberError(
            f"VUVG size {size}: port {port!r} not offered; choose from {', '.join(d['ports'])}"
        )
    if design not in ("L", "S"):
        raise PartNumberError(f"VUVG design must be 'L' (in-line) or 'S' (semi in-line), got {design!r}")
    if reset is None:
        reset = _default_reset(size, func)
    allowed = _M52_RESET[size] if func == "M52" else (("A", "M") if func.startswith("T32") else ("",))
    if reset not in allowed:
        raise PartNumberError(
            f"VUVG-{design}{size} {func}: reset {reset!r} not offered; choose from {allowed}"
        )
    if override not in _OVERRIDES:
        raise PartNumberError(f"VUVG manual override {override!r}; choose from {', '.join(_OVERRIDES)}")
    if str(voltage) not in _VOLTS:
        raise PartNumberError(f"VUVG voltage code {voltage!r}; choose from {', '.join(_VOLTS)}")
    if box not in _BOXES:
        raise PartNumberError(f"VUVG electrical box {box!r}; choose from {', '.join(_BOXES)}")
    if design == "S" and box != "T1":
        raise PartNumberError("semi in-line VUVG-S valves on a VTUG take the plug-in box T1")
    if design == "L" and box == "T1":
        raise PartNumberError("box T1 is for VUVG-S valves on a valve terminal")
    lamp = "L" if (led and box != "P3") else ""
    pilot = "Z" if external_pilot else ""
    return f"VUVG-{design}{size}-{func}-{reset}{pilot}{override}-{port}-{voltage}{box}{lamp}"


_VUVG_RE = re.compile(
    r"^VUVG-(?P<design>[LS])(?P<size>10|14|18)-(?P<func>M52|B52|P53[CUE]|T32[CUH])-"
    r"(?P<reset>[AMR]?)(?P<pilot>Z?)(?P<ovr>[HSTY])-(?P<port>[A-Z0-9]+)-"
    r"(?P<volt>[145])(?P<box>R8|R1|H2|H3|S2|S3|P3|T1)(?P<led>L?)(?:-.+)?$"
)


def parse_vuvg(code: str) -> Dict[str, Any]:
    """Split a VUVG order code into its fields (the inverse of
    :func:`vuvg_code`); :class:`~.errors.PartNumberError` when it does not
    follow the grammar or names an option the catalogue does not list."""
    m = _VUVG_RE.match(str(code).strip().upper().replace("­", "-"))
    if not m:
        raise PartNumberError(
            f"{code!r} is not a VUVG order code (VUVG-L14-M52-MT-Q8-1R8L style)"
        )
    g = m.groupdict()
    size = int(g["size"])
    out = dict(
        design=g["design"], size=size, function=g["func"], reset=g["reset"],
        external_pilot=g["pilot"] == "Z", override=g["ovr"], port=g["port"],
        voltage=g["volt"], box=g["box"], led=g["led"] == "L",
    )  # fmt: skip
    rebuilt = vuvg_code(**out)  # validates every field
    if rebuilt.split("-")[:6] != str(code).strip().upper().split("-")[:6]:
        raise PartNumberError(f"{code!r}: fields do not round-trip ({rebuilt})")
    return out


def _default_port(size: int) -> str:
    return {10: "Q6", 14: "Q8", 18: "Q10"}[size]


def _insertion_depth(od: float) -> float:
    """Tube insertion depth of a push-in port (Estimated: SMC KQ2 M)."""
    return float(KQ2T[int(od)]["M"]) if int(od) in KQ2T else 1.6 * od + 6.0


def _push_in_port(p: PneumaticPart, name: str, x: float, y: float, z: float, od: float,
                  collar_d: float, collar_h: float, depth: float, label: str):
    """A push-in connector boss on the face z (+Z out) with a tube bore and
    a ``TubePort`` on its top face."""
    p.disc(collar_d / 2, z, z + collar_h, cx=x, cy=y)
    p.disc(od / 2, z + collar_h - depth, z + collar_h, cx=x, cy=y, cut=True)
    a = anchor_at(p, name, (x, y, z + collar_h), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
    p.add_interface(TubePort(od=od, depth=depth), a)
    return a


# --------------------------------------------------------------------------- #
# Valve
# --------------------------------------------------------------------------- #


@part(
    category="Pneumatics/Valve islands",
    name="Festo VUVG solenoid valve",
    standard="Festo VUVG (catalogue 2017/02)",
    description="VUVG in-line / semi in-line valve, size 10 / 14 / 18: body with ports 3 / 1 / 5 underneath and 2 / 4 on top (thread or push-in), operator heads, M8 connection box; order code per catalogue.",
    configurations={
        "L14 5/2 single Q8": dict(size=14, function="M52", port="Q8"),
        "L10 5/2 double M5": dict(size=10, function="B52", port="M5"),
        "L18 5/3 closed G1/4": dict(size=18, function="P53C", port="G14"),
        "S14 on VTUG": dict(size=14, function="B52", port="Q6", design="S", box="T1"),
    },
)
class VUVGValve(PneumaticPart):
    """VUVG valve. Frame: mounting face (underneath) on z = 0, the valve
    length along X (coil 14 / port 4 on +X), width B1 along Y.
    ``face`` (``ValveFace`` "VUVG", size; +Z of the anchor down) sits on a
    rail ``seat{i}``; ``port_2`` / ``port_4`` on top (``TubePort`` for a
    push-in ``Q..`` port, else ``PortThread``); ``port_1`` / ``port_3`` /
    ``port_5`` underneath (``PortThread``, base thread).

    Festo catalogue 2017/02, VUVG-L/S-10/14/18 dimensions: B1, H1 (size 18:
    H2 body, H1 overall), L1, L7 (size 18: L6), ports 3 / 1 / 5 pitch L9
    (L12), ports 2 / 4 distance L10, through holes D2 at L4 (L7), H2 (H3)
    below the top; product weight 55 / 89 / 164 g (B52). Estimated: the
    operator heads as blocks of the body width over (L1 - L7) / 2; port
    depth 0.35 H underneath; push-in connector boss diameter min(od + 4,
    B1 - 0.4) and height 0.5 od, insertion depth as SMC KQ2 (M); connection
    box 0.3 H1 high on the coil head(s) with an M8 boss 6 long.

    Args:
        size: 10, 14 or 18.
        function: M52, B52, P53C / U / E, T32C / U / H (or "5/2 single solenoid" ...).
        port: ports 2 / 4: size 10 M5 / M7 / Q4 / Q6 (Q4H / Q6H), size 14
            G18 / Q4 / Q6 / Q8, size 18 G14 / Q6 / Q8 / Q10.
        design: L (in-line, on a VABM-..S rail) or S (semi in-line, VTUG).
        reset: A / M / R (default per function).
        external_pilot: pilot air at 12/14 (Z).
        override: H / S / T / Y.
        box: electrical connection box (R8, R1, H2, H3, S2, S3, P3; T1 for S).
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(
        self,
        size: OneOf[VUVG] = 14,
        function: OneOf[VUVG_FUNCTIONS] = "M52",
        port: Optional[str] = None,
        design: str = "L",
        reset: Optional[str] = None,
        external_pilot: bool = False,
        override: str = "T",
        box: Optional[str] = None,
    ):
        size = int_key(VUVG, size, "VUVG size")
        d = VUVG[size]
        func = _function(function)
        port = str(port or _default_port(size))
        box = box or ("T1" if design == "S" else "R8")
        code = vuvg_code(size, func, port, design=design, reset=reset,
                         external_pilot=external_pilot, override=override, box=box)  # fmt: skip
        self._init_tracking()
        B1, H, H1, L1, L7 = d["B1"], d["H"], d["H1"], d["L1"], d["L7"]
        # Body and the two operator heads (coil 14 on +X, 12 / reset on -X).
        self.box(-L7 / 2, L7 / 2, -B1 / 2, B1 / 2, 0.0, H)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * L7 / 2, sx * L1 / 2))
            self.box(x0, x1, -B1 / 2, B1 / 2, 0.0, H1)
        # Through holes D2 (valves screwed together), across the width.
        for sx in (-1, 1):
            self.disc(d["D2"] / 2, -B1 / 2, B1 / 2, cx=sx * d["Lh"] / 2,
                      cy=H - d["Hh"], plane=self.xz(), cut=True)  # fmt: skip
        # Ports 3 / 1 / 5 underneath.
        base = d["base"]
        bspec = thread_spec(base)
        for name, x in (("port_3", -d["p135"]), ("port_1", 0.0), ("port_5", d["p135"])):
            a = anchor_at(self, name, (x, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
            self.threaded_port(a, base, depth=min(bspec.port_depth(), 0.35 * H))
            self.add_interface(PortThread(thread=base, name=name[-1]), a)
        # Ports 2 / 4 on top.
        spec = d["ports"][port]
        self.tube_od: Optional[float] = None
        for name, x in (("port_2", -d["p24"] / 2), ("port_4", d["p24"] / 2)):
            if isinstance(spec, str):
                a = anchor_at(self, name, (x, 0, H), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
                ts = thread_spec(spec)
                self.threaded_port(a, spec, depth=min(ts.port_depth(), 0.4 * H))
                self.add_interface(PortThread(thread=spec, name=name[-1]), a)
            else:
                od = float(spec)
                collar_d = min(od + 4.0, B1 - 0.4)
                ch = 0.5 * od
                depth = min(_insertion_depth(od), 0.45 * H + ch)
                _push_in_port(self, name, x, 0.0, H, od, collar_d, ch, depth, name[-1])
                self.tube_od = od
        # Electrical connection box(es) on the coil head(s), M8 plug outward.
        f = VUVG_FUNCTIONS[func]
        self.has_box = box not in ("P3", "T1")
        if self.has_box:
            hb = round(0.3 * H1, 2)
            sides = (1,) if f["coils"] == 1 else (-1, 1)
            for sx in sides:
                x0, x1 = sorted((sx * L7 / 2, sx * L1 / 2))
                self.box(x0, x1, -B1 / 2, B1 / 2, H1, H1 + hb)
                xs = sx * L1 / 2
                self.disc(4.0, 0.0, 6.0 * sx, cx=0.0, cy=H1 + hb / 2, plane=_yz_at(self, xs),
                          track=False)  # fmt: skip
                self._track(math.pi * 16.0 * 6.0)
        face = anchor_at(self, "face", (0, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(ValveFace(standard="VUVG", size=size), face)
        self.size, self.function, self.port, self.design = size, func, port, design
        self.coils, self.box_code, self.order_code = f["coils"], box, code
        self.length, self.width, self.height = L1, B1, H1
        self.datasheet_mass_g = d["mass_g"] if func == "B52" else None
        self.paint(COLOURS["anodised"])

    def __bom__(self):
        return bom(
            self,
            designation=f"Solenoid valve VUVG {VUVG_FUNCTIONS[self.function]['name']}, size {self.size}",
            part_number=self.order_code,
            vendors=[{"vendor": "Festo", "sku": self.order_code}],
            category="Pneumatics/Valve islands",
            mass_kg=None,
        )


def _yz_at(p: PneumaticPart, x: float):
    """A YZ sketch plane through x (normal +X): u = Y, v = Z."""
    a = anchor_at(p, f"_yz_{len(p.threads)}_{x:g}".replace(".", "_").replace("-", "m"),
                  (x, 0, 0), z_axis=(1, 0, 0), x_axis=(0, 1, 0))  # fmt: skip
    from cadbuildr.foundation import anchor_plane

    return anchor_plane(a)


# --------------------------------------------------------------------------- #
# Manifold rail, blanking plate
# --------------------------------------------------------------------------- #


def vabm_length(size: int, positions: int) -> float:
    """VABM-L1-..S rail length L1 (catalogue table: a + grid x n)."""
    d = VABM_S[size]
    return round(d["a"] + d["pitch"] * positions, 2)


def _positions(n: Any, allowed: Sequence[int], what: str) -> int:
    try:
        k = int(n)
    except (TypeError, ValueError):
        raise unknown(what, n, allowed) from None
    if k != n or k not in allowed:
        raise unknown(what, n, allowed)
    return k


@part(
    category="Pneumatics/Valve islands",
    name="Festo VABM manifold rail (VUVG in-line)",
    standard="Festo VABM-L1-..S (catalogue 2017/02)",
    description="Manifold rail for VUVG in-line valves: end ports 1 / 3 / 5 at both ends with internal ducts, two mounting holes, one valve seat per position at the catalogue grid.",
    configurations={
        "Size 14 x 4": dict(size=14, positions=4),
        "Size 10 x 8": dict(size=10, positions=8),
        "Size 18 x 2": dict(size=18, positions=2),
    },
)
class VABMRail(PneumaticPart):
    """VABM-L1-{size}S rail. Frame: bottom on z = 0, the rail along +X from
    x = 0 to L1, centred on Y (rear edge y = -W / 2); ``seat{i}``
    (``ValveSeat`` "VUVG", +Z up, the valve length along Y) at x0 + i x
    grid; end ports ``port_1`` / ``port_3`` / ``port_5`` on the -X end and
    ``port_1b`` / ``port_3b`` / ``port_5b`` on the +X end.

    Catalogue 2017/02 VABM-L1-10S / 14S / 18S: L1 / L2 table (L1 = a +
    grid n), grid 10.5 / 16 / 19, B2 .. B6 (rail width, end-port distances
    from the rear edge), H2 (rail height), H3 (end-port axis), L3 (hole from
    the end), D (hole Ø4.5); weight 63 + 15 (n - 2) g (size 10), 118 + 41
    (n - 2) g (size 14). Estimated: which end-port distance is 1 / 3 / 5
    (order 3, 1, 5 from the rear edge); ducts 0.5 x the port minor diameter;
    one station passage per valve port (0.3 x base-thread major), stopped
    0.5 mm above the duct (the real cross-drillings are not modelled);
    mounting holes centred between ports 1 and 5.

    Args:
        size: valve size 10, 14 or 18.
        positions: valve positions (2 .. 10, 12, 14, 16).
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(
        self,
        size: OneOf[VABM_S] = 14,
        positions: OneOf[list(VABM_POSITIONS)] = 4,
    ):
        size = int_key(VABM_S, size, "VABM rail size")
        n = _positions(positions, VABM_POSITIONS, "VABM-L1-..S valve positions")
        d, v = VABM_S[size], VUVG[size]
        self._init_tracking()
        L, W, H, p = vabm_length(size, n), d["W"], d["H"], d["pitch"]
        self.box(0.0, L, -W / 2, W / 2, 0.0, H)
        spec = thread_spec(d["port"])
        depth = round(min(spec.port_depth(), 0.3 * L), 2)
        r_duct = round(0.25 * spec.minor_internal, 3)
        ys = [-W / 2 + y for y in d["port_y"]]
        names = ("3", "1", "5")
        for y, k in zip(ys, names):
            for x, nz, suffix in ((0.0, -1, ""), (L, 1, "b")):
                a = anchor_at(self, f"port_{k}{suffix}", (x, y, d["port_z"]),
                              z_axis=(nz, 0, 0), x_axis=(0, 0, 1))  # fmt: skip
                self.threaded_port(a, d["port"], depth=depth)
                self.add_interface(PortThread(thread=d["port"], name=k), a)
            # duct between the two port bottoms
            self.disc(r_duct, depth, L - depth, cx=y, cy=d["port_z"], plane=self.yz(), cut=True)
        # mounting holes (through), between ports 1 and 5
        ym = -W / 2 + (d["port_y"][1] + d["port_y"][2]) / 2
        for i, x in enumerate((d["L3"], L - d["L3"])):
            a = anchor_at(self, f"mount_{i}", (x, ym, H), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
            self.drill(a, d["D"] / 2, H)
            self.add_interface(ScrewHole(size="M4", depth=H), a, group="mount")
        # valve positions
        x0 = (L - (n - 1) * p) / 2
        r_st = round(0.3 * thread_spec(v["base"]).major / 2, 3)
        st_depth = round(H - d["port_z"] - r_duct - 0.5, 3)
        for i in range(n):
            x = x0 + i * p
            for k, yv in (("3", -v["p135"]), ("1", 0.0), ("5", v["p135"])):
                a = anchor_at(self, f"seat{i}_{k}", (x, yv, H), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
                self.drill(a, r_st, st_depth)
            seat = anchor_at(self, f"seat{i}", (x, 0, H), z_axis=(0, 0, 1), x_axis=(0, 1, 0))
            self.add_interface(ValveSeat(standard="VUVG", size=size), seat)
        base = anchor_at(self, "base", (L / 2, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="rail bottom"), base)
        self.size, self.positions, self.length, self.width, self.height = size, n, L, W, H
        self.pitch, self.first_station_x, self.port_thread = p, x0, d["port"]
        self.datasheet_mass_g = (d["m0"] + d["dm"] * (n - 2)) if d["m0"] else None
        self.part_number = f"VABM-L1-{size}S-{_thread_code(d['port'])}-{n}"
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return bom(
            self,
            designation=f"Manifold rail VUVG size {self.size}, {self.positions} positions",
            part_number=self.part_number,
            vendors=[{"vendor": "Festo", "sku": self.part_number}],
            category="Pneumatics/Valve islands",
        )


def _thread_code(t: str) -> str:
    return {"G1/8": "G18", "G1/4": "G14", "G3/8": "G38"}[t]


@part(
    category="Pneumatics/Valve islands",
    name="Festo VABB blanking plate",
    standard="Festo VABB-L1 (catalogue 2017/02)",
    description="Blanking plate closing an unused VUVG valve position on a manifold rail.",
    configurations={"Size 14": dict(size=14), "Size 10": dict(size=10)},
)
class VUVGBlankingPlate(PneumaticPart):
    """Blanking plate. Frame as :class:`VUVGValve` (``face`` underneath).

    Catalogue 2017/02: VABB-L1-10-S / VABB-L1-14 / VABB-L1-18 cover one
    valve position. Estimated: footprint B1 x L7 of the valve body,
    thickness 0.25 H, two screw holes D2 at L4.

    Args:
        size: 10, 14 or 18.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(self, size: OneOf[VUVG] = 14):
        size = int_key(VUVG, size, "VUVG size")
        d = VUVG[size]
        self._init_tracking()
        t = round(0.25 * d["H"], 2)
        self.box(-d["L7"] / 2, d["L7"] / 2, -d["B1"] / 2, d["B1"] / 2, 0.0, t)
        for i, sx in enumerate((-1, 1)):
            a = anchor_at(self, f"screw_{i}", (sx * d["Lh"] / 2, 0, t), z_axis=(0, 0, 1))
            self.drill(a, d["D2"] / 2, t)
        face = anchor_at(self, "face", (0, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(ValveFace(standard="VUVG", size=size), face)
        self.size, self.thickness = size, t
        self.part_number = "VABB-L1-10-S" if size == 10 else f"VABB-L1-{size}"
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return bom(
            self,
            designation=f"Blanking plate VUVG size {self.size}",
            part_number=self.part_number,
            vendors=[{"vendor": "Festo", "sku": self.part_number}],
            category="Pneumatics/Valve islands",
        )


# --------------------------------------------------------------------------- #
# VTUG layout: rail, end plate, electrical interface
# --------------------------------------------------------------------------- #

# Estimated VTUG rail height (the drawing's H2 - H5).
_VTUG_RAIL_H = {10: 23.0, 14: 33.8, 18: 42.5}
# Estimated AS-i module envelope (generic 4-output AS-i module, M8): L, B, H.
_ASI = dict(L=45.0, B=60.0, H=40.0, outputs=4)


def vtug_length(size: int, positions: int, electrical: str = "IO-Link") -> float:
    """Overall VTUG length (I-Port on top: catalogue L1 = L0 + (n - 1)
    grid; a multi-pin VAEM is 0.6 mm shorter than the I-Port one)."""
    d = VTUG[size]
    L = d["L0"] + (positions - 1) * d["pitch"]
    return round(L - (VAEM["IO-Link"]["L1"] - VAEM[electrical]["L1"]), 2)


def _vtug_end_plate(size: int) -> float:
    """Estimated end-plate thickness: the catalogue margin behind the last
    position (L1 - L5 - L3) less half a grid."""
    d = VTUG[size]
    return round(d["L0"] - d["L5"] - d["pitch"] / 2, 2)


@part(
    category="Pneumatics/Valve islands",
    name="Festo VTUG manifold rail",
    standard="Festo VABM-L1-..G (catalogue 2017/02)",
    description="VTUG manifold rail for semi in-line VUVG-S valves: valve seats at the catalogue grid, ducts 1 / 3 / 5 through to the end plate.",
    configurations={"Size 14 x 8": dict(size=14, positions=8)},
)
class VTUGRail(PneumaticPart):
    """VTUG rail between the electrical interface and the end plate. Frame:
    bottom z = 0, -X face on x = 0, along +X; centred on Y (depth B2);
    ``seat{i}`` at the catalogue position L5 - L(VAEM) + i grid.

    Catalogue 2017/02 VTUG with I-Port: grid, L5, B2, ports 1 / 3 / 5
    distances (B6, B5, B4). Estimated: rail height (H2 - H5 of the
    drawing), ducts 0.5 x minor of the port thread at mid-height, station
    passages as on :class:`VABMRail`.

    Args:
        size: 10, 14, 18.
        positions: 4 .. 10, 12, 16, 20, 24.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(self, size: OneOf[VTUG] = 14, positions: OneOf[list(VTUG_POSITIONS)] = 8):
        size = int_key(VTUG, size, "VTUG size")
        n = _positions(positions, VTUG_POSITIONS, "VTUG valve positions")
        d, v = VTUG[size], VUVG[size]
        self._init_tracking()
        lv = VAEM["IO-Link"]["L1"]
        L = round(vtug_length(size, n) - lv - _vtug_end_plate(size), 3)
        W, H, p = d["B2"], _VTUG_RAIL_H[size], d["pitch"]
        self.box(0.0, L, -W / 2, W / 2, 0.0, H)
        spec = thread_spec(d["port"])
        r_duct = round(0.25 * spec.minor_internal, 3)
        for y in d["port_y"]:
            self.disc(r_duct, 0.0, L, cx=-W / 2 + y, cy=H / 2, plane=self.yz(), cut=True)
        x0 = d["L5"] - lv
        r_st = round(0.3 * thread_spec(v["base"]).major / 2, 3)
        st_depth = round(H / 2 - r_duct - 0.5, 3)
        for i in range(n):
            x = x0 + i * p
            for k, yv in (("3", -v["p135"]), ("1", 0.0), ("5", v["p135"])):
                a = anchor_at(self, f"seat{i}_{k}", (x, yv, H), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
                self.drill(a, r_st, st_depth)
            seat = anchor_at(self, f"seat{i}", (x, 0, H), z_axis=(0, 0, 1), x_axis=(0, 1, 0))
            self.add_interface(ValveSeat(standard="VUVG", size=size), seat)
        self.size, self.positions, self.length, self.width, self.height = size, n, L, W, H
        self.pitch, self.first_station_x = p, x0
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return {"designation": f"VTUG rail size {self.size}", "explode": False}


@part(
    category="Pneumatics/Valve islands",
    name="Valve terminal end plate",
    standard="Festo VTUG (catalogue 2017/02)",
    description="Right end plate of a VTUG valve terminal carrying the supply port 1 and exhaust ports 3 / 5.",
    configurations={"Size 14": dict(size=14)},
)
class TerminalEndPlate(PneumaticPart):
    """End plate. Frame: inner face on x = 0 (``inner``), outer face on
    x = t with ``port_1`` / ``port_3`` / ``port_5`` (G thread of the size,
    catalogue port distances from the rear edge); bottom z = 0.

    Estimated: thickness from the catalogue margin (L1 - L5 - L3 - grid /
    2), height = rail height + 0.6 x valve height, ports at mid rail height.

    Args:
        size: 10, 14, 18.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(self, size: OneOf[VTUG] = 14):
        size = int_key(VTUG, size, "VTUG size")
        d = VTUG[size]
        self._init_tracking()
        t, W = _vtug_end_plate(size), d["B2"]
        hr = _VTUG_RAIL_H[size]
        H = round(hr + 0.6 * VUVG[size]["H"], 2)
        self.box(0.0, t, -W / 2, W / 2, 0.0, H)
        spec = thread_spec(d["port"])
        for y, k in zip(d["port_y"], ("3", "1", "5")):
            a = anchor_at(self, f"port_{k}", (t, -W / 2 + y, hr / 2), z_axis=(1, 0, 0), x_axis=(0, 0, 1))
            self.threaded_port(a, d["port"], depth=min(spec.port_depth(), 0.9 * t))
            self.add_interface(PortThread(thread=d["port"], name=k), a)
        inner = anchor_at(self, "inner", (0, 0, 0), z_axis=(-1, 0, 0), x_axis=(0, 1, 0))
        self.add_interface(PlaneFace(name="end plate inner"), inner)
        self.size, self.thickness, self.height = size, t, H
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return {"designation": f"VTUG end plate size {self.size} (with the rail)", "explode": False}


@part(
    category="Pneumatics/Valve islands",
    name="Valve terminal electrical interface envelope",
    standard="Festo VAEM-L1-S (catalogue 2017/02); AS-i Estimated",
    description="Keep-out of the electrical interface of a valve island: VAEM multi-pin Sub-D / flat cable, I-Port / IO-Link, or an AS-i output module.",
    configurations={
        "IO-Link size 14": dict(kind="IO-Link", size=14),
        "Multi-pin size 10": dict(kind="multipin", size=10),
        "AS-i": dict(kind="AS-i", size=14),
    },
)
class ElectricalInterfaceEnvelope(PneumaticPart):
    """Keep-out. Frame: bottom on z = 0, the +X face (towards the rail) on
    x = 0, extending to -L; centred on Y.

    VAEM-L1-S-M1 (Sub-D): B1 90.5, L1 41.9, H1 18.9; -M3 (flat cable)
    H1 32.7; -PT (I-Port / IO-Link): B1 91, L1 42.5, H1 25 (above the rail).
    Estimated: total height = VTUG rail height + H1; the AS-i module (the
    VTUG has no AS-i node: AS-i islands wire individual M8 valves to AS-i
    output modules) as a generic 4-output module 45 x 60 x 40.

    Args:
        kind: multipin, multipin flat cable, IO-Link, AS-i.
        size: valve size (sets the rail height under a VAEM).
    """

    MATERIAL: ClassVar[str] = "PBT"

    def __init__(self, kind: OneOf[["multipin", "multipin flat cable", "IO-Link", "AS-i"]] = "IO-Link",
                 size: OneOf[VTUG] = 14):  # fmt: skip
        size = int_key(VTUG, size, "VTUG size")
        if kind not in ("multipin", "multipin flat cable", "IO-Link", "AS-i"):
            raise unknown("electrical interface", kind, ELECTRICAL[1:])
        self._init_tracking()
        if kind == "AS-i":
            L, B, H = _ASI["L"], _ASI["B"], _ASI["H"]
        else:
            e = VAEM[kind]
            L, B, H = e["L1"], e["B1"], round(_VTUG_RAIL_H[size] + e["H1"], 2)
        self.box(-L, 0.0, -B / 2, B / 2, 0.0, H)
        side = anchor_at(self, "rail_side", (0, 0, 0), z_axis=(1, 0, 0), x_axis=(0, 1, 0))
        self.add_interface(PlaneFace(name="interface face"), side)
        self.kind, self.size, self.length, self.depth, self.height = kind, size, L, B, H
        self.paint(COLOURS["envelope"])

    def __bom__(self):
        return {"designation": f"Electrical interface {self.kind} (envelope)", "explode": False}


# --------------------------------------------------------------------------- #
# Terminal envelopes: VTUG, MPA-L
# --------------------------------------------------------------------------- #


@part(
    category="Pneumatics/Valve islands",
    name="Festo VTUG valve terminal envelope",
    standard="Festo VTUG (catalogue 2017/02)",
    description="Keep-out of a VTUG valve terminal with I-Port / multi-pin interface: catalogue length, depth and height, ports 2 / 4 of every position at the grid, supply ports 1 / 3 / 5 on the end plate.",
    configurations={
        "Size 10 x 8 IO-Link": dict(size=10, positions=8),
        "Size 14 x 4 multipin": dict(size=14, positions=4, electrical="multipin"),
    },
)
class VTUGEnvelope(PneumaticPart):
    """VTUG keep-out. Frame: bottom z = 0, -X end (electrical interface) on
    x = 0, along +X; centred on Y. ``station{i}_2`` / ``station{i}_4`` on
    the valve tops at x = L5 + i grid, y = -/+ L10 / 2; ``port_1`` /
    ``port_3`` / ``port_5`` on the +X end.

    Catalogue 2017/02: L1 = L0 + (n - 1) grid (I-Port on top; table L1 -
    L3), L5, B1 overall depth, H1 overall height, ports 1 / 3 / 5 thread and
    distances, ports 2 / 4 thread; VUVG L10. Estimated: one block L1 x B1 x
    H1 (the real outline steps down at the valves' operator heads), port 2 /
    4 height = rail height + valve height, ports 1 / 3 / 5 at mid rail
    height.

    Args:
        size: 10, 14, 18.
        positions: 4 .. 10, 12, 16, 20, 24.
        electrical: IO-Link, multipin or multipin flat cable.
        port24: ``PortThread`` (default, the catalogue thread) or a push-in
            OD (``"Q8"``) for ``TubePort`` ports 2 / 4.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(
        self,
        size: OneOf[VTUG] = 14,
        positions: OneOf[list(VTUG_POSITIONS)] = 8,
        electrical: OneOf[["IO-Link", "multipin", "multipin flat cable"]] = "IO-Link",
        port24: Optional[str] = None,
    ):
        size = int_key(VTUG, size, "VTUG size")
        n = _positions(positions, VTUG_POSITIONS, "VTUG valve positions")
        pick(VAEM, electrical, "VTUG electrical interface")
        d, v = VTUG[size], VUVG[size]
        self._init_tracking()
        L = vtug_length(size, n, electrical)
        B, H = d["B1"], d["H1"]
        self.box(0.0, L, -B / 2, B / 2, 0.0, H)
        z24 = round(_VTUG_RAIL_H[size] + v["H"], 2)
        shift = VAEM[electrical]["L1"] - VAEM["IO-Link"]["L1"]
        self.station_x = [round(d["L5"] + shift + i * d["pitch"], 3) for i in range(n)]
        od = None
        if port24 is not None:
            spec = v["ports"].get(str(port24))
            if not isinstance(spec, (int, float)):
                raise unknown(f"VTUG size {size} push-in port", port24,
                              [k for k, s in v["ports"].items() if not isinstance(s, str)])  # fmt: skip
            od = float(spec)
        for i, x in enumerate(self.station_x):
            for k, y in (("2", -v["p24"] / 2), ("4", v["p24"] / 2)):
                a = anchor_at(self, f"station{i}_{k}", (x, y, z24), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
                if od:
                    self.add_interface(TubePort(od=od, depth=_insertion_depth(od)), a)
                else:
                    self.add_interface(PortThread(thread=d["port24"], name=k), a)
        for y, k in zip(d["port_y"], ("3", "1", "5")):
            a = anchor_at(self, f"port_{k}", (L, -d["B2"] / 2 + y, _VTUG_RAIL_H[size] / 2),
                          z_axis=(1, 0, 0), x_axis=(0, 0, 1))  # fmt: skip
            self.add_interface(PortThread(thread=d["port"], name=k), a)
        base = anchor_at(self, "base", (L / 2, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="terminal bottom"), base)
        self.size, self.positions, self.length, self.depth, self.height = size, n, L, B, H
        self.electrical = electrical
        self.paint(COLOURS["envelope"])

    def __bom__(self):
        return bom(
            self,
            designation=f"VTUG valve terminal size {self.size}, {self.positions} positions, {self.electrical}",
            category="Pneumatics/Valve islands",
            mass_kg=None,
        )


@part(
    category="Pneumatics/Valve islands",
    name="Festo MPA-L valve terminal envelope",
    standard="Festo MPA-L (VMPAL data sheets)",
    description="Keep-out of an MPA-L valve terminal: left end plate, sub-bases at the data-sheet grid with push-in ports 2 / 4 per position, right end plate.",
    configurations={
        "Size 10 x 8": dict(size=10, positions=8),
        "Size 14 x 4 QS8": dict(size=14, positions=4, qs=8),
    },
)
class MPALEnvelope(PneumaticPart):
    """MPA-L keep-out. Frame: bottom z = 0, -X end (electrical end plate) on
    x = 0, along +X, sub-bases centred on Y (length L across); ports
    ``station{i}_2`` / ``station{i}_4`` (``TubePort``, QS) on the front face
    (-Y) at the sub-base centres; ``port_1`` / ``port_3`` / ``port_5`` on the
    left end plate's front face.

    Data sheets: VMPAL-AP-10 / -14 / -20 sub-base grid 10.7 / 14.9 / 21.2,
    length 107.3; VMPAL-EPL-AP end plate 43.1 x 107.5 x 50.2; valve height
    55; QS sizes per width; max. 32 positions. Estimated: right end plate
    20 wide; port 2 at 0.55 H, port 4 at 0.3 H on the front face; supply /
    exhaust ports at 0.25 H.

    Args:
        size: valve width 10, 14 or 20.
        positions: 1 .. 32.
        qs: push-in size of ports 2 / 4.
    """

    MATERIAL: ClassVar[str] = "PA"

    def __init__(
        self,
        size: OneOf[MPAL] = 10,
        positions: Num(min=1, max=32, step=1, integer=True) = 8,
        qs: Optional[int] = None,
    ):
        size = int_key(MPAL, size, "MPA-L width")
        d, c = MPAL[size], MPAL_COMMON
        n = int(positions)
        if n != positions or not 1 <= n <= c["max_positions"]:
            raise UnknownSize(f"MPA-L positions {positions!r} outside 1 .. {c['max_positions']}")
        qs = d["qs"][-1] if qs is None else int(qs)
        if qs not in d["qs"]:
            raise unknown(f"MPA-L {size} QS size", qs, d["qs"])
        self._init_tracking("PA12")
        g, L, H = d["grid"], d["L"], c["H"]
        x_sub = c["EPL_W"]
        right = 20.0
        total = round(x_sub + n * g + right, 3)
        self.box(0.0, x_sub, -c["EPL_L"] / 2, c["EPL_L"] / 2, 0.0, c["EPL_H"])
        self.box(x_sub, x_sub + n * g, -L / 2, L / 2, 0.0, H)
        self.box(x_sub + n * g, total, -L / 2, L / 2, 0.0, c["EPL_H"])
        self.station_x = [round(x_sub + (i + 0.5) * g, 3) for i in range(n)]
        for i, x in enumerate(self.station_x):
            for k, z in (("2", 0.55 * H), ("4", 0.3 * H)):
                a = anchor_at(self, f"station{i}_{k}", (x, -L / 2, z), z_axis=(0, -1, 0), x_axis=(1, 0, 0))
                self.add_interface(TubePort(od=float(qs), depth=_insertion_depth(qs)), a)
        for j, k in enumerate(("1", "3", "5")):
            a = anchor_at(self, f"port_{k}", ((j + 1) * x_sub / 4, -c["EPL_L"] / 2, 0.25 * H),
                          z_axis=(0, -1, 0), x_axis=(1, 0, 0))  # fmt: skip
            self.add_interface(TubePort(od=float(d["qs"][-1]), depth=_insertion_depth(d["qs"][-1])), a)
        self.size, self.positions, self.length, self.grid, self.qs = size, n, total, g, qs
        self.paint(COLOURS["envelope"])

    def __bom__(self):
        return bom(
            self,
            designation=f"MPA-L valve terminal width {self.size}, {self.positions} positions",
            category="Pneumatics/Valve islands",
            mass_kg=None,
        )


# --------------------------------------------------------------------------- #
# Configurator
# --------------------------------------------------------------------------- #


def _valve_spec(v: Any, size: int, port: str, design: str) -> Optional[Dict[str, Any]]:
    """One ``valves`` entry -> VUVGValve kwargs (None = blanking plate)."""
    if v is None or str(v).strip().lower() in ("blank", "none", "-", ""):
        return None
    if isinstance(v, dict):
        kw = dict(v)
        kw.setdefault("size", size)
        kw.setdefault("port", port)
        kw.setdefault("design", design)
        return kw
    s = str(v).strip()
    if s.upper().startswith("VUVG-"):
        f = parse_vuvg(s)
        if f["size"] != size:
            raise PartNumberError(f"{s}: size {f['size']} on a size {size} island")
        if f["design"] != design:
            raise PartNumberError(
                f"{s}: a VUVG-{f['design']} valve on a {'VTUG' if design == 'S' else 'VABM-..S'} rail "
                f"takes VUVG-{design} valves"
            )
        return dict(size=size, function=f["function"], port=f["port"], design=design,
                    reset=f["reset"], external_pilot=f["external_pilot"],
                    override=f["override"], box=f["box"])  # fmt: skip
    return dict(size=size, function=s, port=port, design=design)


@assembly(
    category="Pneumatics/Valve islands",
    name="Valve island (Festo VUVG)",
    standard="Festo VUVG / VABM / VTUG (catalogue 2017/02)",
    description="VUVG valve island: manifold rail, valves or blanking plates per station, end plate and electrical interface (individual M8, AS-i, multi-pin, IO-Link); per-station ports 2 / 4 exposed as TubePorts; Festo order-code BOM.",
    configurations={
        "4 x size 14, individual": dict(n_stations=4, size=14, valves=["M52", "B52", None, "P53C"]),
        "8 x size 10, IO-Link": dict(n_stations=8, size=10, electrical="IO-Link"),
        "4 x size 18, multipin": dict(n_stations=4, size=18, electrical="multipin"),
        "4 x size 14, AS-i": dict(n_stations=4, size=14, electrical="AS-i"),
    },
    example={"n_stations": 4, "size": 14, "valves": ["M52", "B52", None, "P53C"]},
)
class ValveIsland(Assembly):
    """Festo VUVG valve island. Frame: rail bottom on z = 0, stations along
    +X; ``station{i}_2`` / ``station{i}_4`` (``TubePort`` for push-in
    ports, else ``PortThread``) per valve, ``port_1`` / ``port_3`` /
    ``port_5`` (supply / exhausts), ``base``.

    * ``electrical="individual"`` or ``"AS-i"``: in-line VUVG-L valves with
      M8 boxes (R8) on a VABM-L1-{size}S rail (2 .. 16 positions); AS-i adds
      an AS-i output-module envelope at the -X end.
    * ``"multipin"`` / ``"multipin flat cable"`` / ``"IO-Link"``: a VTUG --
      VAEM interface envelope on the -X end, VTUG rail with VUVG-S valves
      (plug-in T1), end plate with ports 1 / 3 / 5 on the +X end; overall
      length per the catalogue (4 .. 24 positions).

    Args:
        n_stations: number of valve positions.
        valves: one entry per station: a function (``"M52"``, ``"B52"``,
            ``"5/3 closed centre"``...), a full VUVG order code, a dict of
            :class:`VUVGValve` arguments, or ``None`` for a blanking plate
            (default: all ``"M52"``).
        size: valve size 10, 14, 18.
        port: ports 2 / 4 code for every valve (default Q6 / Q8 / Q10).
        electrical: individual, AS-i, multipin, multipin flat cable, IO-Link.
    """

    def __init__(
        self,
        n_stations: Num(min=2, max=24, step=1, integer=True) = 4,
        valves: Optional[List[Any]] = None,
        size: OneOf[VUVG] = 14,
        port: Optional[str] = None,
        electrical: OneOf[list(ELECTRICAL)] = "individual",
    ):
        size = int_key(VUVG, size, "VUVG size")
        if electrical not in ELECTRICAL:
            raise unknown("valve island electrical connection", electrical, ELECTRICAL)
        n = int(n_stations)
        port = str(port or _default_port(size))
        valves = ["M52"] * n if valves is None else list(valves)
        if len(valves) != n:
            raise ValueError(f"ValveIsland: {len(valves)} valves for {n} stations; give one entry per station (None = blanking plate)")
        terminal = electrical in ("multipin", "multipin flat cable", "IO-Link")
        design = "S" if terminal else "L"
        specs = [_valve_spec(v, size, port, design) for v in valves]
        if terminal:
            rail = named(VTUGRail(size=size, positions=n), "rail")
            lv = VAEM[electrical]["L1"]
            self.ground(rail, at=(lv, 0, 0))
            emod = named(ElectricalInterfaceEnvelope(kind=electrical, size=size), "electrical")
            self.add_component(emod, at=(lv, 0, 0))
            end = named(TerminalEndPlate(size=size), "end_plate")
            self.add_component(end, at=(lv + rail.length, 0, 0))
            for k in "135":
                self.expose(end.interface(f"port_{k}"), as_=f"port_{k}")
            self.length = round(lv + rail.length + end.thickness, 3)
            self.electrical_module, self.end_plate = emod, end
        else:
            rail = named(VABMRail(size=size, positions=n), "rail")
            self.ground(rail)
            for k in "135":
                self.expose(rail.interface(f"port_{k}"), as_=f"port_{k}")
            self.length = rail.length
            self.electrical_module = None
            if electrical == "AS-i":
                emod = named(ElectricalInterfaceEnvelope(kind="AS-i", size=size), "asi_module")
                self.add_component(emod, at=(-2.0, 0, 0))
                self.electrical_module = emod
        self.rail = rail
        self.valves: List[Optional[VUVGValve]] = []
        self.blanking_plates: List[VUVGBlankingPlate] = []
        for i, kw in enumerate(specs):
            if kw is None:
                bp = named(VUVGBlankingPlate(size=size), f"blank{i}")
                self.connect(bp.interface("face"), rail.interface(f"seat{i}"))
                self.blanking_plates.append(bp)
                self.valves.append(None)
                continue
            if kw.get("box") is None:
                kw["box"] = "T1" if terminal else "R8"
            valve = named(VUVGValve(**kw), f"valve{i}")
            self.connect(valve.interface("face"), rail.interface(f"seat{i}"))
            for k in "24":
                self.expose(valve.interface(f"port_{k}"), as_=f"station{i}_{k}")
            self.valves.append(valve)
        self.size, self.n_stations, self.electrical = size, n, electrical
        self.port = port
        self.pitch = rail.pitch
        self.coils = sum(v.coils for v in self.valves if v is not None)

    # -- BOM ------------------------------------------------------------- #
    def bom_lines(self) -> List[Dict[str, Any]]:
        """Festo order list: rail (VABM), interface, valves and blanking
        plates with their order codes, grouped by code."""
        lines: Dict[str, Dict[str, Any]] = {}

        def add(code: Optional[str], desc: str, qty: int = 1):
            key = code or desc
            if key in lines:
                lines[key]["qty"] += qty
            else:
                lines[key] = dict(part_number=code, description=desc, qty=qty, vendor="Festo" if code else None)

        s, n = self.size, self.n_stations
        if self.electrical in ("multipin", "multipin flat cable", "IO-Link"):
            port = _thread_code(VTUG[s]["port"])
            ecode = VAEM[self.electrical]["code"]
            add(f"VABM-L1-{s}G-{port}-{n}-{ecode}", f"VTUG manifold rail, {n} positions, {self.electrical}")
            if self.electrical == "IO-Link":
                cap = next(k for k in (8, 16, 24) if k >= n)
                add(f"VAEM-L1-S-{cap}-PT", "Electrical interface I-Port / IO-Link")
            else:
                add(VAEM[self.electrical]["type"] + "-…", f"Electrical interface {self.electrical}")
        else:
            add(self.rail.part_number, f"Manifold rail, {n} positions")
            if self.electrical == "AS-i":
                mods = math.ceil(self.coils / _ASI["outputs"])
                add(None, "AS-i output module, 4 outputs, M8 (generic, envelope only)", mods)
        for v in self.valves:
            if v is not None:
                add(v.order_code, f"VUVG {VUVG_FUNCTIONS[v.function]['name']}")
        for bp in self.blanking_plates:
            add(bp.part_number, "Blanking plate")
        return list(lines.values())

    def __bom__(self):
        return {
            "designation": f"Valve island VUVG size {self.size} x {self.n_stations} ({self.electrical})",
            "explode": True,
            "order_list": self.bom_lines(),
        }
