"""Mountings for ISO 6432 round and ISO 21287 compact cylinders.

* ISO 6432 (Festo DSNU accessories, catalogue 2025/05): foot
  :class:`RoundFootMounting` (HBN), flange :class:`RoundFlangeMounting`
  (FBN), both on the nose thread BE; :class:`ClevisFoot` (LBN) takes the
  rear eye with a :class:`~.mountings.ClevisPin`.
* ISO 21287 (Festo ADN accessories, catalogue 2023/05): foot
  :class:`CompactFootMounting` (HNA), flange :class:`CompactFlangeMounting`
  (FNC), swivel flange :class:`CompactSwivelFlange` (SNCL, single eye) whose
  pin goes into a :class:`ClevisFoot` (LBN).

Every mounting carries ``MountingFace(standard, bore)`` on the face that
meets the cylinder (``cylinder``, +Z toward the cylinder): connect it to the
cylinder's ``front_mount`` (ISO 6432 nose; build the cylinder with
``with_nut=False`` and add a :class:`~.cylinders.NoseNut` in front) or to
``front_mount`` / ``rear_mount`` of an ISO 21287 cylinder.
"""

from __future__ import annotations

import math
from typing import ClassVar

from cadbuildr.foundation.interfaces import PivotHole, PlaneFace, ScrewHole
from cadbuildr.foundation.library import OneOf, part

from ._common import bom, int_key
from ._geom import COLOURS, PneumaticPart, anchor_at, rounded_rect
from .interfaces import MountingFace
from .tables import ADN, DSNU, FBN, FNC_ADN, HBN, HNA, LBN, SNCL_ADN
from .threads import thread_spec

__all__ = [
    "ClevisFoot",
    "CompactFlangeMounting",
    "CompactFootMounting",
    "CompactSwivelFlange",
    "RoundFlangeMounting",
    "RoundFootMounting",
]

# ISO 273 medium clearance holes.
_CLEAR = {"M5": 5.5, "M6": 6.6, "M8": 9.0, "M10": 11.0, "M12": 13.5}


def _face(p, standard, bore):
    a = anchor_at(p, "cylinder", (0, 0, 0), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
    p.add_interface(MountingFace(standard=standard, size=bore), a)


def _nose_hole(bore: int) -> float:
    """Clearance radius for the ISO 6432 nose thread BE (+0.25 mm)."""
    return thread_spec(DSNU[bore]["BE"]).major / 2 + 0.25


@part(
    category="Pneumatics/Mountings",
    name="Foot mounting (ISO 6432, Festo HBN)",
    standard="ISO 6432 (Festo HBN)",
    description="Steel foot for ISO 6432 cylinders: upright clamped on the nose thread under the nut, base plate with two holes at TR, axis height AH.",
    configurations={"Ø8/10": dict(bore=10), "Ø12/16": dict(bore=16), "Ø20/25": dict(bore=25)},
)
class RoundFootMounting(PneumaticPart):
    """HBN foot. Frame: cylinder-side face of the upright on z = 0
    (``cylinder``), the cylinder axis on the origin, the base on y = -AH
    running AU along -Z.

    Festo DSNU catalogue: AB, AH, AO, AT, AU, R1, TR, US; mass 22 / 43 /
    95 g (HBN-..x1). Estimated: upright 2 R1 wide with an R1 round top on
    the axis; nose hole BE + 0.5 mm.

    Args:
        bore: cylinder bore (8, 10, 12, 16, 20, 25).
    """

    MATERIAL: ClassVar[str] = "galvanised steel"

    def __init__(self, bore: OneOf[HBN] = 16):
        bore = int_key(HBN, bore, "ISO 6432 bore")
        m = HBN[bore]
        self._init_tracking()
        AT, AH, AU, US, R1 = m["AT"], m["AH"], m["AU"], m["US"], m["R1"]
        self.box(-US / 2, US / 2, -AH, -AH + AT, -AU, 0.0)
        self.box(-R1, R1, -AH + AT, 0.0, -AT, 0.0)
        self.disc(R1, -AT, 0.0, track=False)
        self._track(math.pi * R1 * R1 / 2 * AT)
        self.disc(_nose_hole(bore), -AT, 0.0, cut=True)
        for i, sx in enumerate((-1, 1)):
            a = anchor_at(self, f"base_hole_{i}", (sx * m["TR"] / 2, -AH + AT, -AU + m["AO"]),
                          z_axis=(0, 1, 0), x_axis=(1, 0, 0))  # fmt: skip
            self.drill(a, m["AB"] / 2, AT)
            self.add_interface(ScrewHole(size=f"M{int(m['AB'] - 0.5)}", depth=AT), a, group="base")
        _face(self, "ISO 6432", bore)
        base = anchor_at(self, "base", (0, -AH, -AU / 2), z_axis=(0, -1, 0), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="foot base"), base)
        self.bore, self.axis_height, self.datasheet_mass_g, self.sku = bore, AH, m["mass"], m["sku"]
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"Foot mounting ISO 6432 Ø{self.bore}", part_number=self.sku,
                   vendors=[{"vendor": "Festo", "sku": self.sku}], category="Pneumatics/Mountings")  # fmt: skip


@part(
    category="Pneumatics/Mountings",
    name="Flange mounting (ISO 6432, Festo FBN)",
    standard="ISO 6432 (Festo FBN)",
    description="Steel flange for ISO 6432 cylinders clamped on the nose thread: UF x UR plate, two holes AB at TF.",
    configurations={"Ø8/10": dict(bore=8), "Ø20/25": dict(bore=20)},
)
class RoundFlangeMounting(PneumaticPart):
    """FBN flange. Frame: cylinder-side face on z = 0 (``cylinder``), plate
    to z = -AT; ``frame`` (``PlaneFace``) on the outer face.

    Festo DSNU catalogue: AB, AT, TF, UF, UR; mass 12 / 26 / 52 g.
    Estimated: plate corner radius UR / 2 (obround ends as drawn), nose hole
    BE + 0.5 mm.

    Args:
        bore: cylinder bore (8 .. 25).
    """

    MATERIAL: ClassVar[str] = "galvanised steel"

    def __init__(self, bore: OneOf[FBN] = 16):
        bore = int_key(FBN, bore, "ISO 6432 bore")
        m = FBN[bore]
        self._init_tracking()
        coords, bulges, area = rounded_rect(m["UF"], m["UR"], m["UR"] / 2 - 0.01)
        self.prism(coords, -m["AT"], 0.0, bulges=bulges, area=area)
        self.disc(_nose_hole(bore), -m["AT"], 0.0, cut=True)
        for i, sx in enumerate((-1, 1)):
            a = anchor_at(self, f"frame_hole_{i}", (sx * m["TF"] / 2, 0, 0), z_axis=(0, 0, 1))
            self.drill(a, m["AB"] / 2, m["AT"])
            self.add_interface(ScrewHole(size=f"M{int(m['AB'] - 0.5)}", depth=m["AT"]), a, group="frame")
        _face(self, "ISO 6432", bore)
        fr = anchor_at(self, "frame", (0, 0, -m["AT"]), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="flange"), fr)
        self.bore, self.thickness, self.datasheet_mass_g, self.sku = bore, m["AT"], m["mass"], m["sku"]
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"Flange mounting ISO 6432 Ø{self.bore}", part_number=self.sku,
                   vendors=[{"vendor": "Festo", "sku": self.sku}], category="Pneumatics/Mountings")  # fmt: skip


@part(
    category="Pneumatics/Mountings",
    name="Clevis foot (Festo LBN)",
    standard="Festo LBN (ISO 6432 rear eye, ISO 21287 / ISO 15552 swivel eye)",
    description="Steel clevis foot: base plate with two holes at RG and two lugs with the pin bore EK at height FL, slot CM.",
    configurations={"pin 6 (Ø12/16)": dict(pin_d=6), "pin 10 (Ø32)": dict(pin_d=10)},
)
class ClevisFoot(PneumaticPart):
    """LBN clevis foot. Frame: base bottom on z = 0, pin axis along X at
    z = FL; ``pivot`` (``PivotHole``) on the +X lug face, ``base``.

    Festo DSNU / ADN catalogues: CM (slot), EK (pin), FL, GL, HB, LE, MR,
    RG, UX; mass 20 .. 300 g. Estimated: base thickness FL - LE, base 2 GL
    long, holes HB at RG along Y on the centre line, lug width 2 MR with an
    MR round end.

    Args:
        pin_d: pin diameter EK (4, 6, 8, 10, 12, 16) = the cylinder's eye bore CD.
    """

    MATERIAL: ClassVar[str] = "galvanised steel"

    def __init__(self, pin_d: OneOf[LBN] = 6):
        pin_d = int_key(LBN, pin_d, "LBN pin diameter")
        m = LBN[pin_d]
        self._init_tracking()
        tb = round(m["FL"] - m["LE"], 3)
        UX, CM, MR, FL, GL = m["UX"], m["CM"], m["MR"], m["FL"], m["GL"]
        self.box(-UX / 2, UX / 2, -GL, GL, 0.0, tb)
        plane = self.yz()
        for x0, x1 in ((CM / 2, UX / 2), (-UX / 2, -CM / 2)):
            self.box(-MR, MR, tb, FL, x0, x1, plane=plane)
            self.disc(MR, x0, x1, cx=0.0, cy=FL, plane=plane, track=False)
            self._track(math.pi * MR * MR / 2 * (x1 - x0))
            self.disc(m["EK"] / 2, x0, x1, cx=0.0, cy=FL, plane=plane, cut=True)
        for i, sy in enumerate((-1, 1)):
            a = anchor_at(self, f"base_hole_{i}", (0, sy * m["RG"] / 2, tb), z_axis=(0, 0, 1))
            self.drill(a, m["HB"] / 2, tb)
            self.add_interface(ScrewHole(size=None, depth=tb), a, group="base")
        a = anchor_at(self, "pivot", (UX / 2, 0, FL), z_axis=(1, 0, 0), x_axis=(0, 0, 1))
        self.add_interface(PivotHole(d=m["EK"]), a)
        base = anchor_at(self, "base", (0, 0, 0), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="clevis foot base"), base)
        self.pin_d, self.pivot_height, self.width, self.slot = pin_d, FL, UX, CM
        self.datasheet_mass_g, self.sku = m["mass"], m["sku"]
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"Clevis foot pin Ø{self.pin_d}", part_number=self.sku,
                   vendors=[{"vendor": "Festo", "sku": self.sku}], category="Pneumatics/Mountings")  # fmt: skip


def _adn_tg_holes(p, bore, z_top, depth, pairs):
    d = ADN[bore]
    g, cl = d["TG"] / 2, _CLEAR[d["RT"]]
    for i, (sx, sy) in enumerate(pairs):
        a = anchor_at(p, f"screw_{i}", (sx * g, sy * g, z_top), z_axis=(0, 0, 1), x_axis=(1, 0, 0))
        p.drill(a, cl / 2, depth)
        p.add_interface(ScrewHole(size=d["RT"], depth=depth), a, group="cylinder_screws")


@part(
    category="Pneumatics/Mountings",
    name="Foot mounting (ISO 21287, Festo HNA)",
    standard="ISO 21287 (Festo HNA)",
    description="Steel foot for ISO 21287 compact cylinders, screwed to the lower TG pair: base with two holes at TR, axis height AH.",
    configurations={"Ø20": dict(bore=20), "Ø50": dict(bore=50), "Ø100": dict(bore=100)},
)
class CompactFootMounting(PneumaticPart):
    """HNA foot. Frame: cylinder-side face on z = 0 (``cylinder``), the
    cylinder axis on the origin, base on y = -AH running AU along -Z.

    Festo ADN catalogue: AB, AH, AO, AT, AU, TR, US; mass 84 .. 814 g per
    HNA (a pair of feet with screws; ``datasheet_mass_g`` is half).
    Estimated: the upright reaches 0.9 x the screw clearance above the
    lower TG pair (clear of the piston rod), two ISO 273 clearance holes on
    the lower TG pair.

    Args:
        bore: 20 .. 100.
    """

    MATERIAL: ClassVar[str] = "galvanised steel"

    def __init__(self, bore: OneOf[HNA] = 32):
        bore = int_key(HNA, bore, "ISO 21287 bore")
        m, d = HNA[bore], ADN[bore]
        self._init_tracking()
        AT, AH, AU, US = m["AT"], m["AH"], m["AU"], m["US"]
        y_top = round(-d["TG"] / 2 + 0.9 * _CLEAR[d["RT"]], 3)
        self.box(-US / 2, US / 2, -AH, -AH + AT, -AU, 0.0)
        self.box(-US / 2, US / 2, -AH + AT, y_top, -AT, 0.0)
        _adn_tg_holes(self, bore, 0.0, AT, [(1, -1), (-1, -1)])
        for i, sx in enumerate((-1, 1)):
            a = anchor_at(self, f"base_hole_{i}", (sx * m["TR"] / 2, -AH + AT, -AU + m["AO"]),
                          z_axis=(0, 1, 0), x_axis=(1, 0, 0))  # fmt: skip
            self.drill(a, m["AB"] / 2, AT)
            self.add_interface(ScrewHole(size=None, depth=AT), a, group="base")
        _face(self, "ISO 21287", bore)
        base = anchor_at(self, "base", (0, -AH, -AU / 2), z_axis=(0, -1, 0), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="foot base"), base)
        self.bore, self.axis_height, self.datasheet_mass_g = bore, AH, m["mass"] / 2
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"Foot mounting ISO 21287 Ø{self.bore}", part_number=f"HNA-{self.bore}",
                   vendors=[{"vendor": "Festo", "sku": f"HNA-{self.bore}"}], category="Pneumatics/Mountings")  # fmt: skip


@part(
    category="Pneumatics/Mountings",
    name="Flange mounting (ISO 21287, Festo FNC)",
    standard="ISO 21287 (Festo FNC)",
    description="Steel flange for ISO 21287 compact cylinders on the TG pattern: UF x E plate, four frame holes FB on TF x R.",
    configurations={"Ø20": dict(bore=20), "Ø63": dict(bore=63)},
)
class CompactFlangeMounting(PneumaticPart):
    """FNC flange (ADN). Frame: cylinder-side face on z = 0 (``cylinder``),
    plate to z = -MF, ``frame`` on the outer face.

    Festo ADN catalogue: E, FB, MF, R, TF, UF; mass 141 .. 2041 g.
    Estimated: centre bore = piston rod + 4 mm, corner radius 0.1 E,
    ISO 273 clearance holes on the TG pattern.

    Args:
        bore: 20 .. 100.
    """

    MATERIAL: ClassVar[str] = "galvanised steel"

    def __init__(self, bore: OneOf[FNC_ADN] = 32):
        bore = int_key(FNC_ADN, bore, "ISO 21287 bore")
        m, d = FNC_ADN[bore], ADN[bore]
        self._init_tracking()
        coords, bulges, area = rounded_rect(m["UF"], m["E"], 0.1 * m["E"])
        self.prism(coords, -m["MF"], 0.0, bulges=bulges, area=area)
        self.disc(d["MM"] / 2 + 2.0, -m["MF"], 0.0, cut=True)
        _adn_tg_holes(self, bore, 0.0, m["MF"], [(1, 1), (-1, 1), (-1, -1), (1, -1)])
        for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            a = anchor_at(self, f"frame_hole_{i}", (sx * m["TF"] / 2, sy * m["R"] / 2, 0.0), z_axis=(0, 0, 1))
            self.drill(a, m["FB"] / 2, m["MF"])
            self.add_interface(ScrewHole(size=None, depth=m["MF"]), a, group="frame")
        _face(self, "ISO 21287", bore)
        fr = anchor_at(self, "frame", (0, 0, -m["MF"]), z_axis=(0, 0, -1), x_axis=(1, 0, 0))
        self.add_interface(PlaneFace(name="flange"), fr)
        self.bore, self.thickness, self.datasheet_mass_g = bore, m["MF"], m["mass"]
        self.paint(COLOURS["steel"])

    def __bom__(self):
        return bom(self, designation=f"Flange mounting ISO 21287 Ø{self.bore}", part_number=f"FNC-{self.bore}",
                   vendors=[{"vendor": "Festo", "sku": f"FNC-{self.bore}"}], category="Pneumatics/Mountings")  # fmt: skip


@part(
    category="Pneumatics/Mountings",
    name="Swivel flange eye (ISO 21287, Festo SNCL)",
    standard="ISO 21287 (Festo SNCL)",
    description="Rear swivel flange for ISO 21287 compact cylinders: E square plate on the TG pattern with a single eye CD at FL; pairs with a clevis foot LBN.",
    configurations={"Ø20": dict(bore=20), "Ø40": dict(bore=40)},
)
class CompactSwivelFlange(PneumaticPart):
    """SNCL swivel flange (ADN). Frame: cylinder-side face on z = 0
    (``cylinder``), pivot axis along X at z = -FL, ``pivot`` (``PivotHole``)
    on the +X eye face.

    Festo ADN catalogue: CD, E, EW, FL, L, MR; mass 38 .. 606 g.
    Estimated: plate thickness max(FL - L, 0.4 FL), corner radius 0.06 E,
    ISO 273 clearance holes on the TG pattern.

    Args:
        bore: 20 .. 100.
    """

    MATERIAL: ClassVar[str] = "aluminium"

    def __init__(self, bore: OneOf[SNCL_ADN] = 32):
        bore = int_key(SNCL_ADN, bore, "ISO 21287 bore")
        m = SNCL_ADN[bore]
        self._init_tracking()
        E, FL, L, R, EW = m["E"], m["FL"], m["L"], m["MR"], m["EW"]
        t = round(max(FL - L, 0.4 * FL), 2)
        coords, bulges, area = rounded_rect(E, E, 0.06 * E)
        self.prism(coords, -t, 0.0, bulges=bulges, area=area)
        _adn_tg_holes(self, bore, 0.0, t, [(1, 1), (-1, 1), (-1, -1), (1, -1)])
        plane = self.yz()
        self.box(-R, R, -FL, -t, -EW / 2, EW / 2, plane=plane)
        self.disc(R, -EW / 2, EW / 2, cx=0.0, cy=-FL, plane=plane, track=False)
        self._track(math.pi * R * R / 2 * EW)
        self.disc(m["CD"] / 2, -EW / 2, EW / 2, cx=0.0, cy=-FL, plane=plane, cut=True)
        a = anchor_at(self, "pivot", (EW / 2, 0, -FL), z_axis=(1, 0, 0), x_axis=(0, 0, -1))
        self.add_interface(PivotHole(d=m["CD"]), a)
        _face(self, "ISO 21287", bore)
        self.bore, self.pin_d, self.pivot_distance, self.width = bore, m["CD"], FL, EW
        self.datasheet_mass_g = m["mass"]
        self.paint(COLOURS["aluminium"])

    def __bom__(self):
        return bom(self, designation=f"Swivel flange ISO 21287 Ø{self.bore}", part_number=f"SNCL-{self.bore}",
                   vendors=[{"vendor": "Festo", "sku": f"SNCL-{self.bore}"}], category="Pneumatics/Mountings")  # fmt: skip
