"""Valve islands (Festo VUVG / VABM / VTUG / MPA-L, SMC SY), tube routing,
guided cylinders (DFM / MGP) and the ISO 6432 / ISO 21287 mountings:
catalogue port positions, pitches and lengths, volumes, order codes."""

from __future__ import annotations

import math

import numpy as np
import pytest

from cadbuildr.foundation import Assembly
from cadbuildr.foundation.interfaces import IncompatibleInterfaces

from cadbuildr.pneumatics import (
    ClevisFoot,
    ClevisPin,
    CompactCylinder,
    CompactFlangeMounting,
    CompactFootMounting,
    CompactSwivelFlange,
    GuidedCylinder,
    ISO15552Cylinder,
    MPALEnvelope,
    PartNumberError,
    PushInFitting,
    RoundCylinder,
    RoundFlangeMounting,
    RoundFootMounting,
    RouteError,
    StrokeError,
    SYManifoldBase,
    SYValveIsland,
    TubeRoute,
    TubeSizeMismatch,
    UnknownSize,
    VABMRail,
    VTUGEnvelope,
    VUVGBlankingPlate,
    VUVGValve,
    ValveIsland,
    fillet_path,
    parse_vuvg,
    port_pose,
    route_tube,
    sy_valve_code,
    vuvg_code,
)
from cadbuildr.pneumatics._geom import bbox_of
from cadbuildr.pneumatics.tables import DFM, MGP, TUBING, VABM_S, VTUG, VUVG

pytestmark = pytest.mark.filterwarnings("ignore")


def errors(issues):
    return [i for i in issues if i["severity"] == "error"]


def anchor_xyz(part, name):
    return [round(v, 4) for v in part.anchor(name).frame.position]


# --------------------------------------------------------------------------- #
# VUVG order codes
# --------------------------------------------------------------------------- #

# Order codes printed in the Festo 2017/02 catalogue (ordering-data tables).
CATALOGUE_CODES = [
    "VUVG-L10-M52-RT-M5-1R8L",
    "VUVG-L10-B52-T-M5-1R8L",
    "VUVG-L10-P53C-T-M5-1R8L",
    "VUVG-L10-T32C-AT-M5-1R8L",
    "VUVG-L10-T32C-AZT-M5-1P3",
    "VUVG-L10-M52-MZT-M5-1P3",
    "VUVG-L14-M52-MT-Q8-1R8L",
    "VUVG-S14-B52-T-Q6-1T1L",
]


@pytest.mark.parametrize("code", CATALOGUE_CODES)
def test_vuvg_catalogue_codes_round_trip(code):
    f = parse_vuvg(code)
    assert vuvg_code(**f) == code


def test_vuvg_code_builder_and_errors():
    assert vuvg_code(14, "M52", "Q8") == "VUVG-L14-M52-MT-Q8-1R8L"
    assert vuvg_code(18, "5/3 closed centre", "G14") == "VUVG-L18-P53C-T-G14-1R8L"
    assert vuvg_code(10, "B52", "M5", box="P3") == "VUVG-L10-B52-T-M5-1P3"
    with pytest.raises(PartNumberError):
        parse_vuvg("VUVG-L14-M52-RT-Q8-1R8L")  # size 14 M52: reset A or M
    with pytest.raises(PartNumberError):
        vuvg_code(10, "M52", "Q8")  # no Q8 on size 10
    with pytest.raises(PartNumberError):
        parse_vuvg("VUVG-X14-M52")
    with pytest.raises(PartNumberError):
        vuvg_code(14, "M52", "Q8", design="S")  # VTUG valves take box T1
    with pytest.raises(UnknownSize):
        vuvg_code(14, "4/2 valve", "Q8")


# --------------------------------------------------------------------------- #
# VUVG valve geometry
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("size", [10, 14, 18])
def test_vuvg_valve_ports_and_envelope(size):
    d = VUVG[size]
    v = VUVGValve(size, "B52", port=list(d["ports"])[0], box="P3")
    lo, hi = bbox_of(v)
    assert hi[0] - lo[0] == pytest.approx(d["L1"])  # overall length L1
    assert hi[1] - lo[1] == pytest.approx(d["B1"])  # width B1
    assert hi[2] - lo[2] == pytest.approx(d["H1"])  # height H1
    # ports 3 / 1 / 5 underneath at the catalogue pitch (L9 / L12)
    xs = [anchor_xyz(v, f"port_{k}")[0] for k in "315"]
    assert np.diff(xs) == pytest.approx([d["p135"]] * 2)
    # ports 2 / 4 on top, L10 apart
    p2, p4 = anchor_xyz(v, "port_2"), anchor_xyz(v, "port_4")
    assert p4[0] - p2[0] == pytest.approx(d["p24"])
    assert p2[2] == pytest.approx(d["H"])


def test_vuvg_push_in_ports_are_tube_ports_and_box_adds_height():
    v = VUVGValve(14, "M52", port="Q8")
    spec = v.interface("port_2").spec
    assert float(spec.od) == 8.0 and float(spec.depth) > 0
    assert v.order_code == "VUVG-L14-M52-MT-Q8-1R8L" and v.coils == 1
    lo, hi = bbox_of(v)
    assert hi[2] > VUVG[14]["H1"]  # M8 connection box on the coil head
    threaded = VUVGValve(14, "M52", port="G18")
    assert threaded.interface("port_4").spec.thread == "G1/8"


def test_blanking_plate_volume():
    d = VUVG[14]
    bp = VUVGBlankingPlate(14)
    t = 0.25 * d["H"]
    expect = d["L7"] * d["B1"] * t - 2 * math.pi * (d["D2"] / 2) ** 2 * t
    assert bp.volume_mm3 == pytest.approx(expect)
    assert bp.part_number == "VABB-L1-14"
    assert VUVGBlankingPlate(10).part_number == "VABB-L1-10-S"


# --------------------------------------------------------------------------- #
# VABM rail
# --------------------------------------------------------------------------- #


# Catalogue 2017/02 L1 tables (VABM-L1-10S / 14S / 18S).
@pytest.mark.parametrize(
    "size,n,L1",
    [(10, 2, 40.5), (10, 10, 124.5), (10, 16, 187.5), (14, 2, 50), (14, 9, 162),
     (14, 16, 274), (18, 2, 61), (18, 7, 156), (18, 16, 327)],
)  # fmt: skip
def test_vabm_rail_length_table(size, n, L1):
    r = VABMRail(size, n)
    assert r.length == pytest.approx(L1)
    lo, hi = bbox_of(r)
    assert hi[0] - lo[0] == pytest.approx(L1)
    assert hi[1] - lo[1] == pytest.approx(VABM_S[size]["W"])
    assert hi[2] - lo[2] == pytest.approx(VABM_S[size]["H"])


@pytest.mark.parametrize("size,first", [(10, 15.0), (14, 17.0)])
def test_vabm_station_pitch_and_end_ports(size, first):
    d = VABM_S[size]
    r = VABMRail(size, 6)
    xs = [anchor_xyz(r, f"seat{i}")[0] for i in range(6)]
    assert xs[0] == pytest.approx(first)  # catalogue L4
    assert np.diff(xs) == pytest.approx([d["pitch"]] * 5)  # grid 10.5 / 16
    for k, y in zip("315", d["port_y"]):
        p = anchor_xyz(r, f"port_{k}")
        assert p[0] == 0 and p[1] == pytest.approx(-d["W"] / 2 + y) and p[2] == pytest.approx(d["port_z"])
        assert anchor_xyz(r, f"port_{k}b")[0] == pytest.approx(r.length)
    assert r.part_number == f"VABM-L1-{size}S-{'G18' if size == 10 else 'G14'}-6"


def test_vabm_rail_volume_and_mass():
    from cadbuildr.pneumatics.threads import thread_spec

    d, v = VABM_S[14], VUVG[14]
    n = 4
    r = VABMRail(14, n)
    L, W, H = r.length, d["W"], d["H"]
    s = thread_spec(d["port"])
    depth = round(min(s.port_depth(), 0.3 * L), 2)
    ri, R = s.minor_internal / 2, s.major / 2
    h = R - ri
    sink = math.pi * h / 3 * (R * R + R * ri + ri * ri) - math.pi * ri * ri * h
    port = math.pi * ri * ri * depth + sink
    r_duct = round(0.25 * s.minor_internal, 3)  # the part rounds to 0.001 mm
    duct = math.pi * r_duct**2 * (L - 2 * depth)
    holes = 2 * math.pi * (d["D"] / 2) ** 2 * H
    r_st = round(0.3 * thread_spec(v["base"]).major / 2, 3)
    st = 3 * n * math.pi * r_st**2 * round(H - d["port_z"] - r_duct - 0.5, 3)
    expect = L * W * H - 6 * port - 3 * duct - holes - st
    assert r.volume_mm3 == pytest.approx(expect, rel=1e-6)
    # the solid model is heavier than the profiled rail: within 1.5 x
    assert 1.0 < r.mass_kg * 1000 / r.datasheet_mass_g < 1.5


def test_vabm_positions_checked():
    with pytest.raises(UnknownSize):
        VABMRail(14, 11)
    with pytest.raises(UnknownSize):
        VABMRail(12, 4)


# --------------------------------------------------------------------------- #
# Valve island configurator
# --------------------------------------------------------------------------- #


def _world(asm, iface):
    p, z = port_pose(asm, iface)
    return np.round(p, 4), np.round(z, 4)


def test_island_individual_places_valves_and_exposes_tube_ports():
    isl = ValveIsland(4, ["M52", "B52", None, "P53C"], size=14)
    assert errors(isl.check()) == []
    pitch = VABM_S[14]["pitch"]
    p0, z0 = _world(isl, isl.interface("station0_2"))
    p1, _ = _world(isl, isl.interface("station1_2"))
    assert (p1 - p0)[0] == pytest.approx(pitch)
    assert list(z0) == [0, 0, 1]
    # valve sits on the rail: port 2 / 4 face at rail height + valve body height
    assert p0[2] == pytest.approx(VABM_S[14]["H"] + VUVG[14]["H"] + 0.5 * 8)
    p4, _ = _world(isl, isl.interface("station0_4"))
    assert abs(p4[1] - p0[1]) == pytest.approx(VUVG[14]["p24"])  # valve length across the rail
    assert float(isl.interface("station0_2").spec.od) == 8.0
    with pytest.raises(Exception):
        isl.interface("station2_2")  # blanking plate: no ports
    codes = {l["part_number"]: l["qty"] for l in isl.bom_lines()}
    assert codes == {
        "VABM-L1-14S-G14-4": 1,
        "VUVG-L14-M52-MT-Q8-1R8L": 1,
        "VUVG-L14-B52-T-Q8-1R8L": 1,
        "VUVG-L14-P53C-T-Q8-1R8L": 1,
        "VABB-L1-14": 1,
    }
    assert isl.coils == 5


# Catalogue VTUG I-Port (outlet on top) overall length L1.
@pytest.mark.parametrize(
    "size,n,L1", [(10, 4, 103), (10, 24, 313), (14, 8, 192), (14, 16, 320), (18, 4, 139.5), (18, 12, 291.5)]
)
def test_island_io_link_length_matches_vtug_table(size, n, L1):
    isl = ValveIsland(n, size=size, electrical="IO-Link")
    assert isl.length == pytest.approx(L1)
    assert errors(isl.check()) == []
    env = VTUGEnvelope(size, n)
    assert env.length == pytest.approx(L1)
    assert env.station_x[0] == pytest.approx(VTUG[size]["L5"])
    assert np.diff(env.station_x) == pytest.approx([VTUG[size]["pitch"]] * (n - 1))
    # island stations at the same catalogue positions
    p0, _ = _world(isl, isl.interface("station0_2"))
    pl, _ = _world(isl, isl.interface(f"station{n - 1}_2"))
    assert pl[0] - p0[0] == pytest.approx((n - 1) * VTUG[size]["pitch"])


def test_island_multipin_and_asi_bom():
    m = ValveIsland(4, size=10, electrical="multipin")
    assert m.length == pytest.approx(103 - 0.6)  # VAEM-M1 is 41.9 long, I-Port 42.5
    codes = [l["part_number"] for l in m.bom_lines()]
    assert "VABM-L1-10G-G18-4-M1" in codes and "VUVG-S10-M52-RT-Q6-1T1L" not in codes
    assert "VUVG-S10-M52-MT-Q6-1T1L" in codes
    a = ValveIsland(4, ["B52"] * 4, size=14, electrical="AS-i")
    lines = a.bom_lines()
    asi = [l for l in lines if l["part_number"] is None][0]
    assert asi["qty"] == 2  # 8 coils / 4 outputs
    io = ValveIsland(10, size=18, electrical="IO-Link")
    assert "VAEM-L1-S-16-PT" in [l["part_number"] for l in io.bom_lines()]


def test_island_accepts_order_codes_and_rejects_mismatches():
    isl = ValveIsland(2, ["VUVG-L14-M52-AT-G18-1R8L", "VUVG-L14-B52-T-Q6-1R8L"], size=14)
    assert isl.interface("station0_2").spec.thread == "G1/8"
    assert float(isl.interface("station1_4").spec.od) == 6.0
    with pytest.raises(PartNumberError):
        ValveIsland(2, ["VUVG-L10-M52-MT-M5-1R8L", "M52"], size=14)
    with pytest.raises(PartNumberError):
        ValveIsland(2, ["VUVG-S14-B52-T-Q6-1T1L", "M52"], size=14)  # S valve on an L rail
    with pytest.raises(ValueError):
        ValveIsland(4, ["M52"] * 3)
    with pytest.raises(UnknownSize):
        ValveIsland(3, size=14, electrical="IO-Link")  # VTUG: 4 .. 24
    with pytest.raises(UnknownSize):
        ValveIsland(4, electrical="Profibus")


def test_mpal_envelope_grid():
    for size, grid in ((10, 10.7), (14, 14.9), (20, 21.2)):
        e = MPALEnvelope(size, 6)
        assert np.diff(e.station_x) == pytest.approx([grid] * 5)
        assert e.length == pytest.approx(43.1 + 6 * grid + 20)
        lo, hi = bbox_of(e)
        assert hi[1] - lo[1] == pytest.approx(107.5)  # end plate VMPAL-EPL-AP
        assert hi[2] == pytest.approx(55.0)
    with pytest.raises(UnknownSize):
        MPALEnvelope(10, 33)
    with pytest.raises(UnknownSize):
        MPALEnvelope(10, 4, qs=12)


# --------------------------------------------------------------------------- #
# SMC SY
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "series,n,L1,L2",
    [(3000, 2, 38.5, 30.5), (3000, 5, 70, 62), (3000, 20, 227.5, 219.5),
     (5000, 2, 52.5, 42), (5000, 10, 180.5, 170), (5000, 20, 340.5, 330)],
)  # fmt: skip
def test_sy_manifold_length_tables(series, n, L1, L2):
    b = SYManifoldBase(series, n)
    assert b.length == pytest.approx(L1)
    assert b.hole_pitch == pytest.approx(L2)
    lo, hi = bbox_of(b)
    assert hi[0] - lo[0] == pytest.approx(L1)


def test_sy_station_ports_and_codes():
    b = SYManifoldBase(3000, 5, port="C6")
    xs = [anchor_xyz(b, f"station{i}_A")[0] for i in range(5)]
    assert xs[0] == pytest.approx(14.0) and np.diff(xs) == pytest.approx([10.5] * 4)
    assert anchor_xyz(b, "station0_A")[2] == pytest.approx(20.7)
    assert anchor_xyz(b, "station0_B")[2] == pytest.approx(6.5)
    assert float(b.interface("station0_A").spec.od) == 6.0
    assert b.part_number == "SS5Y3-41-05-C6"
    assert b.datasheet_mass_g == 30 * 5 + 50
    p, ea, eb = (anchor_xyz(b, f"port_{k}")[1] for k in ("P", "EA", "EB"))
    assert (p - ea, eb - p) == (pytest.approx(15.5), pytest.approx(15.5))
    b5 = SYManifoldBase(5000, 4, port="01")
    assert b5.interface("station0_A").spec.thread == "Rc1/8"
    with pytest.raises(UnknownSize):
        SYManifoldBase(3000, 4, port="C8")
    assert sy_valve_code(3000, "5/2 single solenoid") == "SY3140-5LZ"
    assert sy_valve_code(5000, "5/3 exhaust centre", external_pilot=True) == "SY54R40-5LZ"


def test_sy_island_bom():
    isl = SYValveIsland(3000, 4, ["single", "double", None, "single"])
    assert errors(isl.check()) == []
    lines = {l["part_number"]: l["qty"] for l in isl.bom_lines()}
    assert lines == {"SS5Y3-41-04-C6": 1, "*SY3140-5LZ": 2, "*SY3240-5LZ": 1, "*SY3000-26-9A": 1}


# --------------------------------------------------------------------------- #
# Tube routing
# --------------------------------------------------------------------------- #


def test_fillet_path_lengths_and_volume():
    r = 20.0
    pts = [(0, 0, 0), (0, 0, 60), (80, 0, 60)]
    segs = fillet_path(pts, r)
    kinds = [s["kind"] for s in segs]
    assert kinds == ["line", "arc", "line"]
    # 90 degree corner: tangent length r, arc r pi / 2
    expect_len = (60 - r) + (80 - r) + r * math.pi / 2
    t = TubeRoute(6, "PU", pts, radius=r)
    assert t.length == pytest.approx(expect_len)
    ro, ri = 3.0, TUBING[("PU", 6)]["ID"] / 2
    assert t.volume_mm3 == pytest.approx(math.pi * (ro * ro - ri * ri) * expect_len)
    assert errors(t.check()) == []
    # arc ends tangent to the straights
    arc = segs[1]
    assert np.allclose(arc["start"], [0, 0, 40]) and np.allclose(arc["end"], [20, 0, 60])
    assert np.allclose(arc["center"], [20, 0, 40])
    # 45 degree corner tangent length r tan(22.5)
    segs = fillet_path([(0, 0, 0), (0, 0, 100), (100, 0, 200)], 30)
    assert np.linalg.norm(segs[0]["p1"] - np.array([0, 0, 100])) == pytest.approx(30 * math.tan(math.radians(22.5)))


def test_route_bend_radius_check_and_errors():
    t = TubeRoute(8, "PA", [(0, 0, 0), (0, 0, 100), (100, 0, 100)], radius=30)
    errs = errors(t.check())
    assert errs and errs[0]["code"] == "pneumatics.bend_radius"  # PA 8: 48 mm minimum
    assert errors(TubeRoute(8, "PA", [(0, 0, 0), (0, 0, 100), (100, 0, 100)]).check()) == []
    with pytest.raises(RouteError):
        TubeRoute(6, "PU", [(0, 0, 0), (0, 0, 20), (100, 0, 20)], radius=30)  # tangent 30 > 20
    with pytest.raises(RouteError):
        TubeRoute(6, "PU", [(0, 0, 0), (0, 0, 0), (0, 0, 50)])
    with pytest.raises(RouteError):
        TubeRoute(6, "PU", [(0, 0, 0), (0, 0, 50), (0, 0, 10)])


def test_route_tube_between_island_and_cylinder():
    asm = Assembly()
    isl = ValveIsland(2, ["B52", "M52"], size=14, port="Q8")
    asm.ground(isl)
    cyl = ISO15552Cylinder(bore=50, stroke=200)
    asm.add_component(cyl, at=(0, 300, 0))
    fa = PushInFitting("elbow", 8, "G1/4")
    asm.connect(fa.interface("thread"), cyl.interface("port_rear"))
    route = route_tube(asm, isl.interface("station0_2"), fa.interface("tube"))
    assert errors(asm.check()) == []
    # the tube end is seated at the insertion depth inside the valve port
    p, z = port_pose(asm, isl.interface("station0_2"))
    e, ez = port_pose(asm, route.interface("end_a"))
    depth = float(isl.interface("station0_2").spec.depth)
    assert np.allclose(e, p - depth * z, atol=1e-6) and np.allclose(ez, -z, atol=1e-9)
    assert route.radius == TUBING[("PU", 8)]["min_bend"]
    f6 = PushInFitting("straight", 6, "G1/4")
    asm.connect(f6.interface("thread"), cyl.interface("port_front"))
    with pytest.raises(TubeSizeMismatch):
        route_tube(asm, isl.interface("station0_4"), f6.interface("tube"))


# --------------------------------------------------------------------------- #
# Guided cylinders
# --------------------------------------------------------------------------- #


# Festo DFM catalogue 2021/04 overall length L1 (retracted).
@pytest.mark.parametrize(
    "bore,stroke,L1",
    [(12, 10, 59), (12, 40, 95), (12, 100, 155), (16, 20, 70), (16, 40, 107), (20, 50, 131),
     (25, 20, 93), (25, 100, 183)],
)  # fmt: skip
def test_dfm_overall_length(bore, stroke, L1):
    g = GuidedCylinder("Festo DFM", bore, stroke)
    assert g.overall_length == pytest.approx(L1)
    lo, hi = bbox_of(g.housing)
    assert (hi[0] - lo[0], hi[1] - lo[1]) == (pytest.approx(DFM[bore]["B2"]), pytest.approx(DFM[bore]["H2"]))
    assert errors(g.check()) == []


# SMC MGPM A + stroke (strokes <= 50).
@pytest.mark.parametrize("bore,stroke,A", [(12, 10, 52), (20, 30, 83), (32, 50, 147), (100, 25, 162)])
def test_mgp_overall_length_and_plate(bore, stroke, A):
    g = GuidedCylinder("SMC MGP", bore, stroke)
    assert g.overall_length == pytest.approx(A)
    lo, hi = bbox_of(g.yoke)
    assert hi[1] - lo[1] == pytest.approx(MGP[bore]["T"])  # plate T
    assert g.part_number == f"MGPM{bore}-{stroke}Z"


def test_guided_stroke_position_and_errors():
    g = GuidedCylinder("Festo DFM", 16, 40, stroke_position=25)
    moves = [i for i in g.check() if i["code"] == "moves"]
    assert moves and moves[0]["delta"]["dof"]["offset"] == 25
    tool, _ = port_pose(g, g.interface("tool"))
    assert tool[2] == pytest.approx(DFM[16]["L20"] + 40 + DFM[16]["L4"] + 25)
    assert g.forces["extend_n"] == pytest.approx(math.pi * 8**2 * 0.6, rel=1e-3)
    with pytest.raises(StrokeError):
        GuidedCylinder("Festo DFM", 16, 35)
    with pytest.raises(StrokeError):
        GuidedCylinder("SMC MGP", 16, 75)
    with pytest.raises(StrokeError):
        GuidedCylinder("Festo DFM", 16, 40, stroke_position=41)
    with pytest.raises(UnknownSize):
        GuidedCylinder("Festo DFM", 32, 40)


def test_guided_housing_volume():
    from cadbuildr.pneumatics.guided import GuidedHousing, guided_layout
    from cadbuildr.pneumatics.threads import thread_spec

    h = GuidedHousing("SMC MGP", 20, 30)
    g = guided_layout("SMC MGP", 20, 30)
    W, H, Lb, b = g["W"], g["Hh"], g["Lb"], 20
    z1 = g["rear"] + g["piston"] + 30
    v = W * H * Lb - math.pi * (b / 2) ** 2 * (z1 - g["rear"]) - math.pi * (g["rod"] / 2 + 0.25) ** 2 * (Lb - z1)
    v -= 2 * math.pi * (g["rod_g"] / 2) ** 2 * Lb
    s = thread_spec(g["port"])
    depth = min(s.port_depth(), W / 2 - b / 2 - 0.5)
    ri, R = s.minor_internal / 2, s.major / 2
    hh = R - ri
    v -= 2 * (math.pi * ri * ri * depth + math.pi * hh / 3 * (R * R + R * ri + ri * ri) - math.pi * ri * ri * hh)
    assert h.volume_mm3 == pytest.approx(v, rel=1e-6)


# --------------------------------------------------------------------------- #
# ISO 6432 / ISO 21287 mountings
# --------------------------------------------------------------------------- #


def test_iso6432_foot_and_flange():
    f = RoundFootMounting(16)
    lo, hi = bbox_of(f)
    assert lo[1] == pytest.approx(-20)  # axis height AH
    assert hi[0] - lo[0] == pytest.approx(42)  # US
    assert 0.6 < f.mass_kg * 1000 / f.datasheet_mass_g < 1.0
    asm = Assembly()
    cyl = RoundCylinder(16, 50, with_nut=False)
    asm.ground(cyl)
    asm.connect(f.interface("cylinder"), cyl.interface("front_mount"))
    assert errors(asm.check()) == []
    fl = RoundFlangeMounting(25)
    lo, hi = bbox_of(fl)
    assert (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) == (pytest.approx(66), pytest.approx(40), pytest.approx(5))
    with pytest.raises(IncompatibleInterfaces):
        a2 = Assembly()
        c2 = RoundCylinder(25, 50, with_nut=False)
        a2.ground(c2)
        a2.connect(RoundFootMounting(16).interface("cylinder"), c2.interface("front_mount"))


def test_clevis_foot_on_round_cylinder_eye():
    cf = ClevisFoot(6)
    assert cf.pivot_height == 27 and float(cf.interface("pivot").spec.d) == 6
    lo, hi = bbox_of(cf)
    assert hi[2] == pytest.approx(27 + 7)  # FL + MR
    assert hi[0] - lo[0] == pytest.approx(25)  # UX
    # LBN-12/16 pin 6 = DSNU-16 rear eye CD 6
    asm = Assembly()
    asm.ground(cf)
    pin = ClevisPin(6, grip=cf.width, inner=(cf.width - 12) / 2)
    asm.connect(pin.interface("shoulder"), cf.interface("pivot"))
    cyl = RoundCylinder(16, 50)
    asm.connect(cyl.interface("rear_eye"), pin.interface("inner"))
    assert errors(asm.check()) == []


def test_iso21287_foot_flange_swivel():
    cyl = CompactCylinder(32, 25)
    asm = Assembly()
    asm.ground(cyl)
    foot = CompactFootMounting(32)
    asm.connect(foot.interface("cylinder"), cyl.interface("front_mount"))
    sw = CompactSwivelFlange(32)
    asm.connect(sw.interface("cylinder"), cyl.interface("rear_mount"))
    assert errors(asm.check()) == []
    lo, hi = bbox_of(foot)
    assert lo[1] == pytest.approx(-33.5)  # HNA-32 AH
    assert hi[0] - lo[0] == pytest.approx(46)  # US
    assert 0.6 < foot.mass_kg * 1000 / foot.datasheet_mass_g < 1.0
    fl = CompactFlangeMounting(40)
    lo, hi = bbox_of(fl)
    assert (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) == (pytest.approx(90), pytest.approx(54), pytest.approx(10))
    assert 0.8 < fl.mass_kg * 1000 / fl.datasheet_mass_g < 1.25
    assert 0.8 < sw.mass_kg * 1000 / sw.datasheet_mass_g < 1.25
    # SNCL eye 10 pairs with clevis foot LBN-32 (pin 10)
    assert sw.pin_d == ClevisFoot(10).pin_d
    with pytest.raises(IncompatibleInterfaces):
        a2 = Assembly()
        c2 = ISO15552Cylinder(32, 100)
        a2.ground(c2)
        a2.connect(CompactFootMounting(32).interface("cylinder"), c2.interface("front_mount"))


def test_flange_volume_hand_computed():
    from cadbuildr.pneumatics.tables import ADN, FNC_ADN

    m, d = FNC_ADN[50], ADN[50]
    fl = CompactFlangeMounting(50)
    r = 0.1 * m["E"]
    plate = m["UF"] * m["E"] - (4 - math.pi) * r * r
    holes = math.pi * (d["MM"] / 2 + 2) ** 2 + 4 * math.pi * (9.0 / 2) ** 2 + 4 * math.pi * (m["FB"] / 2) ** 2
    assert fl.volume_mm3 == pytest.approx((plate - holes) * m["MF"])
