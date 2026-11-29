"""Compact guided cylinders: Festo DFM and SMC MGP.

A guided cylinder is a housing with the cylinder bore and two guide-rod
bearings, and a moving unit -- the yoke plate with its two guide rods and
the piston rod -- riding a slider joint (``stroke_position``, 0 =
retracted). Frame of the assembly: +Z along the stroke, the housing's rear
face on z = 0, the plate in front of the housing; Y up (the guide rods side
by side along X for the DFM, along Y for the MGP, as in the catalogues).

Dimensions: Festo "Guided drives DFM/DFM-B" catalogue 2021/04
(https://docs.rs-online.com/0bfc/A700000007851031.pdf) and SMC "Compact
Guide Cylinder Series MGP" catalogue
(https://www.ocpneumatics.com/content/pdf/smc/70AMGP.pdf); tables in
:mod:`.tables`.
"""

from __future__ import annotations

from typing import ClassVar

from cadbuildr.foundation import Assembly
from cadbuildr.foundation.interfaces import PlaneFace, SlideCarriage, SlideRail
from cadbuildr.foundation.library import Num, OneOf, assembly, part

from ._common import bom, check_position, int_key
from ._geom import COLOURS, PneumaticPart, anchor_at, named
from .calc import cylinder_force
from .errors import StrokeError, unknown
from .interfaces import PortThread
from .tables import DFM, DFM_STROKES, MGP, MGP_STROKES
from .threads import thread_spec

__all__ = ["GuidedCylinder", "GuidedHousing", "GuidedYoke", "guided_layout"]

SERIES = ("Festo DFM", "SMC MGP")


def _stroke(series: str, stroke) -> float:
    allowed = DFM_STROKES if series == "Festo DFM" else MGP_STROKES
    try:
        s = float(stroke)
    except (TypeError, ValueError):
        raise StrokeError(f"{series}: stroke must be a number, got {stroke!r}") from None
    if s not in allowed:
        raise StrokeError(
            f"{series}: stroke {s:g} mm not a catalogue stroke; choose from {', '.join(map(str, allowed))}"
        )
    return s


def guided_layout(series: str, bore: int, stroke: float) -> dict:
    """Housing and yoke dimensions of a guided cylinder (catalogue values
    plus the Estimated internals listed in :class:`GuidedHousing`)."""
    if series == "Festo DFM":
        d = DFM[bore]
        L20 = float(d["L20"])
        return dict(
            W=d["B2"], Hh=d["H2"], Lb=L20 + stroke, Wp=d["B1"], Hp=d["H1"], tp=d["L4"],
            rod_g=d["D7"], g_dist=d["B12"], g_axis="x", proj=d["L7"][1 if stroke >= 40 else 0],
            port=d["EE"], rod=round(0.5 * bore), rear=round(0.15 * L20, 2), piston=round(0.25 * L20, 2),
            L0=L20,
        )  # fmt: skip
    d = MGP[bore]
    L0 = float(d["B"] - d["FA"])
    return dict(
        W=d["G"], Hh=d["H"], Lb=L0 + stroke, Wp=d["S"], Hp=d["T"], tp=d["FA"],
        rod_g=d["DB"], g_dist=d["U"], g_axis="y", proj=float(d["A"] - d["B"]), port=d["P"], rod=d["DA"],
        rear=round(0.15 * L0, 2), piston=round(0.25 * L0, 2), L0=L0,
    )  # fmt: skip


def _table(series: str):
    if series not in SERIES:
        raise unknown("guided cylinder series", series, SERIES)
    return DFM if series == "Festo DFM" else MGP


@part(
    category="Pneumatics/Guided cylinders",
    name="Guided cylinder housing",
    standard="Festo DFM / SMC MGP",
    description="Housing of a compact guided cylinder: block with the cylinder bore, the two guide-rod bores and the two ports.",
    configurations={
        "DFM-16 x 40": dict(series="Festo DFM", bore=16, stroke=40),
        "MGPM20 x 25": dict(series="SMC MGP", bore=20, stroke=25),
    },
)
class GuidedHousing(PneumaticPart):
    """Housing. Frame: rear face z = 0, front face z = Lb (zero-stroke
    length + stroke), section W (X) x H (Y) centred on the axis; ``slide``
    (``SlideRail``) on the front face; ``port_rear`` / ``port_front`` on +X;
    ``base`` (-Y face).

    Festo DFM: housing B2 x H2, length L2 = L2(0) + stroke, guide rods D7
    (GF) at B12, EE. SMC MGPM: body G x H, length B - FA + stroke, guide rods
    DB at U, port P, guide rods projecting A - B behind the body. Estimated: rear wall 0.15 x the zero-stroke length,
    piston 0.25 x it (the bore runs rear wall .. piston + stroke), piston
    rod Ø 0.5 bore (DFM; MGP: DA), port centres 0.6 x rear wall / front
    wall from the ends, guide-rod bores through.

    Args:
        series: "Festo DFM" or "SMC MGP".
        bore: DFM 12 / 16 / 20 / 25, MGP 12 .. 100.
        stroke: a catalogue stroke.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(self, series: OneOf[list(SERIES)] = "Festo DFM", bore: int = 16,
                 stroke: Num(min=10, max=100, step=5) = 40):  # fmt: skip
        tab = _table(series)
        bore = int_key(tab, bore, f"{series} bore")
        stroke = _stroke(series, stroke)
        g = guided_layout(series, bore, stroke)
        self._init_tracking()
        W, H, Lb = g["W"], g["Hh"], g["Lb"]
        self.box(-W / 2, W / 2, -H / 2, H / 2, 0.0, Lb)
        z0, z1 = g["rear"], g["rear"] + g["piston"] + stroke
        self.disc(bore / 2, z0, z1, cut=True)
        self.disc(g["rod"] / 2 + 0.25, z1, Lb, cut=True)
        for s in (-1, 1):
            cx, cy = (s * g["g_dist"] / 2, 0.0) if g["g_axis"] == "x" else (0.0, s * g["g_dist"] / 2)
            self.disc(g["rod_g"] / 2, 0.0, Lb, cx=cx, cy=cy, cut=True)
        # Ports: DFM on top (+Y; the guide rods are beside the bore along X),
        # MGP on the side (+X; its guide rods are above / below along Y).
        spec = thread_spec(g["port"])
        front_wall = Lb - z1
        dfm = g["g_axis"] == "x"
        face, nrm = ((0, H / 2), (0, 1, 0)) if dfm else ((W / 2, 0), (1, 0, 0))
        wall = (H / 2 if dfm else W / 2) - bore / 2 - 0.5
        for name, z in (("port_rear", 0.6 * z0), ("port_front", Lb - 0.5 * front_wall)):
            z = min(max(z, spec.major / 2 + 0.5), Lb - spec.major / 2 - 0.5)
            a = anchor_at(self, name, (face[0], face[1], z), z_axis=nrm, x_axis=(0, 0, 1))
            self.threaded_port(a, g["port"], depth=round(min(spec.port_depth(), wall), 3))
            self.add_interface(PortThread(thread=g["port"], name=name), a)
        slide = anchor_at(self, "slide", (0, 0, Lb), z_axis=(0, 0, 1), x_axis=(0, 1, 0))
        self.add_interface(SlideRail(profile=f"{series}-{bore}"), slide)
        base = anchor_at(self, "base", (0, -H / 2, Lb / 2), z_axis=(0, -1, 0), x_axis=(0, 0, 1))
        self.add_interface(PlaneFace(name="housing bottom"), base)
        self.series, self.bore, self.stroke, self.length = series, bore, stroke, Lb
        self.width, self.height_y, self.layout = W, H, g
        self.paint(COLOURS["anodised"])

    def __bom__(self):
        return bom(self, designation=f"{self.series} housing Ø{self.bore}", procurement="make",
                   category="Pneumatics/Guided cylinders")  # fmt: skip


@part(
    category="Pneumatics/Guided cylinders",
    name="Guided cylinder yoke",
    standard="Festo DFM / SMC MGP",
    description="Moving unit of a compact guided cylinder: yoke plate, two guide rods, piston rod and piston.",
    configurations={"DFM-16 x 40": dict(series="Festo DFM", bore=16, stroke=40)},
)
class GuidedYoke(PneumaticPart):
    """Moving unit. Frame: plate back face on z = 0 (``slide``,
    ``SlideCarriage``), the plate to z = plate thickness, the guide rods and
    piston rod toward -Z; ``tool`` (``PlaneFace``) on the front face.

    DFM: plate B1 x H1 x L4, guide rods D7 at B12 projecting L7 behind the
    housing; MGP: plate S x T x FA, guide rods DB at U (flush at the rear
    for strokes <= 50 up to ø25, A - B behind it from ø32). Estimated: as :class:`GuidedHousing`; piston width
    0.25 x the zero-stroke length.

    Args:
        series, bore, stroke: as :class:`GuidedHousing`.
    """

    MATERIAL: ClassVar[str] = "steel"

    def __init__(self, series: OneOf[list(SERIES)] = "Festo DFM", bore: int = 16,
                 stroke: Num(min=10, max=100, step=5) = 40):  # fmt: skip
        tab = _table(series)
        bore = int_key(tab, bore, f"{series} bore")
        stroke = _stroke(series, stroke)
        g = guided_layout(series, bore, stroke)
        self._init_tracking()
        tp, Lb = g["tp"], g["Lb"]
        self.box(-g["Wp"] / 2, g["Wp"] / 2, -g["Hp"] / 2, g["Hp"] / 2, 0.0, tp)
        for s in (-1, 1):
            cx, cy = (s * g["g_dist"] / 2, 0.0) if g["g_axis"] == "x" else (0.0, s * g["g_dist"] / 2)
            self.disc(g["rod_g"] / 2, -(Lb + g["proj"]), 0.0, cx=cx, cy=cy)
        z_piston = -(Lb - g["rear"])  # piston rear face (retracted)
        self.disc(g["rod"] / 2, z_piston + g["piston"], 0.0)
        self.disc(bore / 2 - 0.1, z_piston, z_piston + g["piston"])
        slide = anchor_at(self, "slide", (0, 0, 0), z_axis=(0, 0, 1), x_axis=(0, 1, 0))
        self.add_interface(SlideCarriage(profile=None), slide)
        tool = anchor_at(self, "tool", (0, 0, tp), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="yoke plate"), tool)
        self.series, self.bore, self.stroke, self.thickness = series, bore, stroke, tp
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"{self.series} yoke Ø{self.bore}", procurement="make",
                   category="Pneumatics/Guided cylinders")  # fmt: skip


@assembly(
    category="Pneumatics/Guided cylinders",
    name="Compact guided cylinder (Festo DFM / SMC MGP)",
    standard="Festo DFM / SMC MGPM",
    description="Compact guided cylinder: housing with bore and guide-rod bearings, yoke plate with two guide rods and the piston rod on a slider joint driven by stroke_position.",
    configurations={
        "DFM-12 x 20": dict(series="Festo DFM", bore=12, stroke=20),
        "DFM-25 x 50 extended": dict(series="Festo DFM", bore=25, stroke=50, stroke_position=50),
        "MGPM16 x 30": dict(series="SMC MGP", bore=16, stroke=30),
        "MGPM63 x 50": dict(series="SMC MGP", bore=63, stroke=50),
    },
    example={"series": "Festo DFM", "bore": 16, "stroke": 40, "stroke_position": 20},
)
class GuidedCylinder(Assembly):
    """Guided cylinder (frame: module doc). Exposed: ``tool`` (yoke front
    face), ``port_rear`` / ``port_front``, ``base``.

    ``overall_length`` = catalogue L1 (DFM: L2 + L4 + L7) / A + stroke
    (MGPM, strokes <= 50) at the retracted position; ``part_number`` =
    ``DFM-16-40-P-A-GF`` / ``MGPM16-30Z`` style; ``forces`` = F = p A.

    Args:
        series: "Festo DFM" or "SMC MGP".
        bore: DFM 12 .. 25, MGP 12 .. 100.
        stroke: a catalogue stroke (DFM 10 .. 100, MGP 10 .. 50).
        stroke_position: 0 .. stroke.
        pressure_bar: for ``forces``.
    """

    def __init__(
        self,
        series: OneOf[list(SERIES)] = "Festo DFM",
        bore: int = 16,
        stroke: Num(min=10, max=100, step=5) = 40,
        stroke_position: Num(min=0, max=100, step=1) = 0,
        pressure_bar: Num(min=0, max=10, step=0.5, unit="bar") = 6,
    ):
        tab = _table(series)
        bore = int_key(tab, bore, f"{series} bore")
        stroke = _stroke(series, stroke)
        pos = check_position(stroke_position, stroke, "GuidedCylinder")
        housing = named(GuidedHousing(series=series, bore=bore, stroke=stroke), "housing")
        yoke = named(GuidedYoke(series=series, bore=bore, stroke=stroke), "yoke")
        self.ground(housing)
        self.slide = self.connect(yoke.interface("slide"), housing.interface("slide"),
                                  offset=pos, limits=(0.0, stroke))  # fmt: skip
        self.expose(yoke.interface("tool"), as_="tool")
        for k in ("port_rear", "port_front", "base"):
            self.expose(housing.interface(k), as_=k)
        g = housing.layout
        self.series, self.bore, self.stroke, self.stroke_position = series, bore, stroke, pos
        self.housing, self.yoke = housing, yoke
        self.overall_length = round(g["Lb"] + g["tp"] + g["proj"], 3)
        self.pressure_bar = float(pressure_bar)
        self.forces = cylinder_force(bore, g["rod"], self.pressure_bar)
        s = int(stroke)
        self.part_number = f"DFM-{bore}-{s}-P-A-GF" if series == "Festo DFM" else f"MGPM{bore}-{s}Z"

    def __bom__(self):
        return {
            "designation": f"{self.series} guided cylinder Ø{self.bore} x {self.stroke:g}",
            "part_number": self.part_number,
            "vendors": [{"vendor": self.series.split()[0], "sku": self.part_number}],
            "explode": False,
        }
