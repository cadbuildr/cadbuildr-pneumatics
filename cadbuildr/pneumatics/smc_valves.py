"""SMC SY3000 / SY5000 base-mounted valve manifolds (type 41, bar stock).

Dimensions: SMC "Series SY 5 Port Rubber Seal Solenoid Valve" catalogue,
SS5Y3-41 / SS5Y5-41 drawings and tables
(https://docs.rs-online.com/eebc/0900766b80e372f1.pdf).

* :class:`SYManifoldBase` -- the bar-stock base: catalogue length table L1 =
  a + pitch x n, mounting-hole pitch L2, depth, height, ports A / B on the
  front face at the catalogue heights (one-touch fitting C4 / C6 / C8 with a
  ``TubePort``, or M5 / Rc1/8 thread), P / EA / EB on both end faces, four
  mounting holes, a ``ValveSeat`` per station.
* :class:`SYValveEnvelope` -- keep-out of an SY3140 / SY5240 ... valve.
* :class:`SYValveIsland` -- base + valves / blanking plates, stations' A / B
  exposed, SMC order list (``SS5Y3-41-05-C6`` + ``*SY3140-5LZ`` lines).
"""

from __future__ import annotations

from typing import Any, ClassVar, Dict, List, Optional

from cadbuildr.foundation import Assembly
from cadbuildr.foundation.interfaces import PlaneFace, ScrewHole
from cadbuildr.foundation.library import Num, OneOf, assembly, part

from ._common import bom, int_key
from ._geom import COLOURS, PneumaticPart, anchor_at, named
from .errors import PartNumberError, UnknownSize, unknown
from .interfaces import PortThread, TubePort, ValveFace, ValveSeat
from .tables import KQ2T, SY
from .threads import thread_spec

__all__ = ["SY_FUNCTIONS", "SYManifoldBase", "SYValveEnvelope", "SYValveIsland", "sy_valve_code"]

# SY "How to order valves": type of actuation digit.
SY_FUNCTIONS: Dict[str, Dict[str, Any]] = {
    "5/2 single solenoid": dict(digit="1", coils=1),
    "5/2 double solenoid": dict(digit="2", coils=2),
    "5/3 closed centre": dict(digit="3", coils=2),
    "5/3 exhaust centre": dict(digit="4", coils=2),
    "5/3 pressure centre": dict(digit="5", coils=2),
}
_SY_ALIASES = {"single": "5/2 single solenoid", "double": "5/2 double solenoid",
               "M52": "5/2 single solenoid", "B52": "5/2 double solenoid",
               "P53C": "5/3 closed centre", "P53E": "5/3 exhaust centre",
               "P53U": "5/3 pressure centre"}  # fmt: skip


def _sy_function(f: Any) -> str:
    k = _SY_ALIASES.get(str(f).strip(), str(f).strip())
    if k not in SY_FUNCTIONS:
        raise unknown("SY valve function", f, list(SY_FUNCTIONS))
    return k


def sy_valve_code(series: int, function: str, *, external_pilot: bool = False,
                  voltage: str = "5", entry: str = "L", light: str = "Z") -> str:
    """SY base-mounted valve order code (catalogue "How to order valves"),
    e.g. ``sy_valve_code(3000, "5/2 single solenoid")`` -> ``SY3140-5LZ``:
    ``SY{3|5}{actuation}{R = external pilot}40-{voltage}{entry}{light}``."""
    series = int_key(SY, series, "SY series")
    f = SY_FUNCTIONS[_sy_function(function)]
    if str(voltage) not in ("5", "6", "V", "S", "R", "1", "2", "3", "4"):
        raise PartNumberError(f"SY rated voltage code {voltage!r}")
    if entry not in ("G", "H", "L", "LN", "LO", "M", "MN", "MO", "D", "DO", "WO"):
        raise PartNumberError(f"SY electrical entry {entry!r}")
    if light not in ("", "S", "Z", "R", "U"):
        raise PartNumberError(f"SY light / surge suppressor code {light!r}")
    pilot = "R" if external_pilot else ""
    return f"SY{series // 1000}{f['digit']}{pilot}40-{voltage}{entry}{light}"


def sy_length(series: int, stations: int) -> float:
    d = SY[series]
    return round(d["a"] + d["pitch"] * stations, 2)


@part(
    category="Pneumatics/Valve islands",
    name="SMC SY manifold base (type 41)",
    standard="SMC SS5Y3-41 / SS5Y5-41",
    description="Bar-stock base-mounted manifold for SY3000 / SY5000 valves: stations at the catalogue pitch, A / B ports on the front (one-touch or thread), P / EA / EB on both ends.",
    configurations={
        "SY3000 x 5 C6": dict(series=3000, stations=5, port="C6"),
        "SY5000 x 4 C8": dict(series=5000, stations=4, port="C8"),
        "SY3000 x 2 M5": dict(series=3000, stations=2, port="M5"),
    },
)
class SYManifoldBase(PneumaticPart):
    """Manifold base. Frame: bottom z = 0, the base along +X from 0 to L1,
    front face (A / B ports) on y = -D / 2; ``seat{i}`` (``ValveSeat``
    "SY", series) at x0 + i pitch; ``station{i}_A`` / ``station{i}_B``,
    ``port_P`` / ``port_EA`` / ``port_EB`` (-X end), ``port_Pb`` / ... (+X end).

    SMC SS5Y3-41 / SS5Y5-41: pitch 10.5 / 16, L1 / L2 tables, first
    station 14 / 18.5 from the end, height 28.5 / 33, depth 53.7 / 66.8, A /
    B axis heights 20.7 / 6.5 and 23.5 / 7.5, P at 30.5 / 37.8 from the edge
    with EA / EB +- 15.5 / 20, P / EA / EB 1/8 / 1/4, 4 x Ø4.5 mounting
    holes, weight W = 30 n + 50 / 61 n + 101 g. Estimated: A / B in line
    with the valve centre; end ports at mid height; mounting holes between
    the end ports; insertion depth of the one-touch fittings as KQ2 (M);
    internal passages to the valves are not modelled (solid bar).

    Args:
        series: 3000 or 5000.
        stations: 2 .. 20.
        port: A / B port: SY3000 M5 / C4 / C6, SY5000 01 (Rc1/8) / C6 / C8.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(
        self,
        series: OneOf[SY] = 3000,
        stations: Num(min=2, max=20, step=1, integer=True) = 5,
        port: Optional[str] = None,
    ):
        series = int_key(SY, series, "SY series")
        d = SY[series]
        n = int(stations)
        if n != stations or not 2 <= n <= 20:
            raise UnknownSize(f"SY manifold stations {stations!r} outside 2 .. 20")
        port = str(port or ("C6" if series == 3000 else "C8"))
        if port not in d["ab"]:
            raise unknown(f"SY{series} A / B port", port, list(d["ab"]))
        self._init_tracking()
        L, D, H, p = sy_length(series, n), d["D"], d["H"], d["pitch"]
        self.box(0.0, L, -D / 2, D / 2, 0.0, H)
        # end ports P / EA / EB
        spec = thread_spec(d["port"])
        yP = -D / 2 + d["yP"]
        ends = {"EA": yP - d["dP"], "P": yP, "EB": yP + d["dP"]}
        depth = round(min(spec.port_depth(), 0.25 * L, d["x0"] - 2.0), 2)
        for k, y in ends.items():
            for x, nx, sfx in ((0.0, -1, ""), (L, 1, "b")):
                a = anchor_at(self, f"port_{k}{sfx}", (x, y, H / 2), z_axis=(nx, 0, 0), x_axis=(0, 0, 1))
                self.threaded_port(a, d["port"], depth=depth)
                self.add_interface(PortThread(thread=d["port"], name=k), a)
        # mounting holes between the end ports
        xh = (L - (L - d["dl"])) / 2
        ym = [(ends["EA"] + ends["P"]) / 2, (ends["P"] + ends["EB"]) / 2]
        for i, (x, y) in enumerate([(xh, ym[0]), (xh, ym[1]), (L - xh, ym[0]), (L - xh, ym[1])]):
            a = anchor_at(self, f"mount_{i}", (x, y, H), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
            self.drill(a, 2.25, H)
            self.add_interface(ScrewHole(size="M4", depth=H), a, group="mount")
        # stations
        x0 = d["x0"]
        spec_ab = d["ab"][port]
        for i in range(n):
            x = x0 + i * p
            for k, z in (("A", d["zA"]), ("B", d["zB"])):
                a = anchor_at(self, f"station{i}_{k}", (x, -D / 2, z), z_axis=(0, -1, 0), x_axis=(1, 0, 0))
                if isinstance(spec_ab, str):
                    ts = thread_spec(spec_ab)
                    self.threaded_port(a, spec_ab, depth=min(ts.port_depth(), 0.3 * D))
                    self.add_interface(PortThread(thread=spec_ab, name=k), a)
                else:
                    od = float(spec_ab)
                    m = float(KQ2T[int(od)]["M"])
                    self.drill(a, od / 2, m)
                    self.add_interface(TubePort(od=od, depth=m), a)
            seat = anchor_at(self, f"seat{i}", (x, 0, H), z_axis=(0, 0, 1), x_axis=(0, 1, 0))
            self.add_interface(ValveSeat(standard="SY", size=series), seat)
        base = anchor_at(self, "base", (L / 2, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="manifold bottom"), base)
        self.series, self.stations, self.port, self.length = series, n, port, L
        self.depth, self.height, self.pitch, self.first_station_x = D, H, p, x0
        self.hole_pitch = round(L - d["dl"], 2)
        self.datasheet_mass_g = d["w1"] * n + d["w0"]
        self.part_number = f"SS5Y{series // 1000}-41-{n:02d}-{port}"
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return bom(
            self,
            designation=f"SY{self.series} manifold base type 41, {self.stations} stations",
            part_number=self.part_number,
            vendors=[{"vendor": "SMC", "sku": self.part_number}],
            category="Pneumatics/Valve islands",
        )


@part(
    category="Pneumatics/Valve islands",
    name="SMC SY valve envelope",
    standard="SMC SY3000 / SY5000 (base mounted)",
    description="Keep-out of an SY base-mounted solenoid valve (grommet / L plug): catalogue length and height above the base.",
    configurations={
        "SY3000 single": dict(series=3000, function="5/2 single solenoid"),
        "SY5000 double": dict(series=5000, function="5/2 double solenoid"),
    },
)
class SYValveEnvelope(PneumaticPart):
    """Valve keep-out. Frame: mounting face on z = 0 (``face``), the valve
    length along X. SMC SS5Y3-41 / SS5Y5-41 drawings: length 97.3 / 119.8
    (double solenoid), height above the base 57.5 - 28.5 / 63.4 - 33.
    Estimated: width pitch - 0.5; a single-solenoid valve is 0.8 x the
    double length (one coil).

    Args:
        series: 3000 or 5000.
        function: 5/2 single / double solenoid, 5/3 closed / exhaust / pressure centre.
        blank: a blanking plate assembly instead of a valve.
    """

    MATERIAL: ClassVar[str] = "die-cast aluminium"

    def __init__(self, series: OneOf[SY] = 3000, function: OneOf[SY_FUNCTIONS] = "5/2 single solenoid",
                 blank: bool = False):  # fmt: skip
        series = int_key(SY, series, "SY series")
        d = SY[series]
        func = _sy_function(function)
        self._init_tracking()
        w = d["pitch"] - 0.5
        coils = SY_FUNCTIONS[func]["coils"]
        if blank:
            L, H = 0.5 * d["D"], 0.25 * d["valve_H"]
        else:
            L = d["valve_L"] if coils == 2 else round(0.8 * d["valve_L"], 2)
            H = d["valve_H"]
        self.box(-L / 2, L / 2, -w / 2, w / 2, 0.0, H)
        face = anchor_at(self, "face", (0, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(ValveFace(standard="SY", size=series), face)
        self.series, self.function, self.coils, self.blank = series, func, coils, blank
        self.order_code = (
            f"SY{series // 1000}000-26-9A" if blank else sy_valve_code(series, func)
        )
        self.paint(COLOURS["envelope"])

    def __bom__(self):
        return {"designation": f"SY{self.series} {'blanking plate' if self.blank else self.function}",
                "part_number": self.order_code}  # fmt: skip


@assembly(
    category="Pneumatics/Valve islands",
    name="SMC SY valve manifold",
    standard="SMC SS5Y3-41 / SS5Y5-41",
    description="SY3000 / SY5000 valves (or blanking plates) on a type 41 manifold base; per-station A / B exposed; SMC order list.",
    configurations={
        "SY3000 x 5": dict(series=3000, n_stations=5, valves=["single", "double", None, "5/3 closed centre", "single"]),
        "SY5000 x 4 C8": dict(series=5000, n_stations=4, port="C8"),
    },
    example={"series": 3000, "n_stations": 4},
)
class SYValveIsland(Assembly):
    """SMC SY base-mounted manifold assembly; ``station{i}_A`` /
    ``station{i}_B`` (``TubePort`` for C ports), ``port_P`` /
    ``port_EA`` / ``port_EB``; ``bom_lines()`` = the SMC manifold order
    (base, then ``*``-prefixed valves and blanking plates).

    Args:
        series: 3000 or 5000.
        n_stations: 2 .. 20.
        valves: per station a function (``"single"``, ``"double"``,
            ``"5/3 closed centre"`` ...) or ``None`` for a blanking plate.
        port: A / B port code.
    """

    def __init__(
        self,
        series: OneOf[SY] = 3000,
        n_stations: Num(min=2, max=20, step=1, integer=True) = 4,
        valves: Optional[List[Any]] = None,
        port: Optional[str] = None,
    ):
        n = int(n_stations)
        valves = ["5/2 single solenoid"] * n if valves is None else list(valves)
        if len(valves) != n:
            raise ValueError(f"SYValveIsland: {len(valves)} valves for {n} stations")
        base = named(SYManifoldBase(series=series, stations=n, port=port), "base")
        self.ground(base)
        self.items: List[SYValveEnvelope] = []
        for i, v in enumerate(valves):
            blank = v is None
            env = named(SYValveEnvelope(series=base.series, function="single" if blank else v, blank=blank),
                        f"{'blank' if blank else 'valve'}{i}")  # fmt: skip
            self.connect(env.interface("face"), base.interface(f"seat{i}"))
            self.items.append(env)
            for k in "AB":
                self.expose(base.interface(f"station{i}_{k}"), as_=f"station{i}_{k}")
        for k in ("P", "EA", "EB"):
            self.expose(base.interface(f"port_{k}"), as_=f"port_{k}")
        self.base, self.series, self.n_stations, self.port = base, base.series, n, base.port
        self.length = base.length

    def bom_lines(self) -> List[Dict[str, Any]]:
        out = [dict(part_number=self.base.part_number, description="Manifold base", qty=1, vendor="SMC")]
        counts: Dict[str, int] = {}
        for it in self.items:
            counts[it.order_code] = counts.get(it.order_code, 0) + 1
        for code, q in counts.items():
            out.append(dict(part_number="*" + code, description="mounted on the manifold", qty=q, vendor="SMC"))
        return out

    def __bom__(self):
        return {"designation": f"SY{self.series} manifold x {self.n_stations}", "explode": True,
                "order_list": self.bom_lines()}  # fmt: skip
