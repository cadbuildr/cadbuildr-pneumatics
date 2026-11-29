# cadbuildr-pneumatics

## Summary

Pneumatic components for CADbuildr: ISO 15552 / 6432 / 21287 cylinders with a sliding rod,
compact guided cylinders (Festo DFM, SMC MGP), mountings and rod ends, push-in fittings,
tubing and tube routing, ISO 5599-1 valves, Festo VUVG valve islands (VABM, VTUG, MPA-L),
SMC SY3000 / SY5000 manifolds, FRL units, Festo / SMC part numbers and force / air / buckling
calculators, all with typed interfaces.

## Contents

`import cadbuildr.pneumatics` (library id `pneumatics`). Dimensions come from the ISO standards
and public vendor datasheets cited in `tables.py`; every part that mates carries a typed
interface, so a whole pneumatic axis is assembled with `connect`.

- **Cylinders**: `ISO15552Cylinder` (bores 32–125: profile barrel with sensor
  slots, end caps with the TG mounting threads RT, EE ports, front spigot, KK rod
  thread), `RoundCylinder` (ISO 6432 bores 8–25 with nose thread, mounting nut and
  rear eye; `series="SMC CJ2"` for CJ2 6/10/16), `CompactCylinder` (ISO 21287
  bores 20–100, mounting bores tapped from both ends, female or male rod). The
  piston rod is its own part on a slider joint: `stroke_position` animates it.
  `forces` gives F = p·A on both sides; `__checks__` checks Euler buckling of the
  extended rod with the mounting factor.
- **Mountings and rod ends**: `FootMounting` (MS1), `FlangeMounting` (MF1/MF2),
  `SwivelFlange` (MP2 clevis / MP4 eye), `TrunnionFlange` + `TrunnionSupport`,
  `RodClevis` (ISO 8140), `RodEye` + `SphericalBushing` (ISO 8139), `ClevisPin`.
- **Fittings and tubing**: `PushInFitting` (straight / elbow / tee / bulkhead,
  tube OD 4–12, R / G / NPT 1/8–1/2) built from a body and real collets;
  `TubePort` refuses a tube of the wrong OD. `PneumaticTube` / `TubeBend` (PU, PA
  with minimum bending radius; the bend is checked), `Silencer`,
  `FlowControlValve`.
- **Valves and air preparation**: `SolenoidValveEnvelope` (ISO 5599-1 sizes 1–3,
  5/2 and 5/3, keep-out), `ValveSubBase`, `ValveManifold`, `ValveOnSubBase`;
  `FRLModuleEnvelope`, `ModularSpacer`, `FRLUnit` (SMC AC20–AC40).
- **Valve islands**: `ValveIsland(n_stations, valves=[...], size, port, electrical)` places
  Festo VUVG valves (`VUVGValve`, sizes 10 / 14 / 18) or blanking plates (`VUVGBlankingPlate`,
  VABB) on a `VABMRail` (VABM-L1-..S) for individual M8 / AS-i wiring, or on a VTUG rail
  with a multi-pin / IO-Link `ElectricalInterfaceEnvelope` (VAEM) and a `TerminalEndPlate`.
  Every station's ports 2 / 4 are exposed (`station{i}_2` / `station{i}_4`, `TubePort` with
  push-in ports); `bom_lines()` gives the Festo order codes (`VUVG-L14-M52-MT-Q8-1R8L`,
  `VABM-L1-14S-G14-4`, `VABB-L1-14`). `VTUGEnvelope` and `MPALEnvelope` are keep-outs with
  the catalogue grid and ports. SMC: `SYValveIsland` on `SYManifoldBase` (SS5Y3-41 /
  SS5Y5-41) with `SYValveEnvelope` valves (`SY3140-5LZ`).
- **Tube routing**: `route_tube(asm, port_a, port_b, via=...)` / `TubeRoute(od, material,
  points, radius)`: lines and arcs of one bend radius (segmented tube solids, the kernel has
  no exact line / arc sweep path), seated at the ports' insertion depth; the bend radius is
  checked against the tube's minimum bending radius.
- **Guided cylinders**: `GuidedCylinder(series="Festo DFM" | "SMC MGP", bore, stroke,
  stroke_position)`: housing with bore and guide-rod bearings, yoke with guide rods and piston
  rod on a slider joint.
- **ISO 6432 / ISO 21287 mountings**: `RoundFootMounting` (HBN), `RoundFlangeMounting` (FBN),
  `ClevisFoot` (LBN); `CompactFootMounting` (HNA), `CompactFlangeMounting` (FNC),
  `CompactSwivelFlange` (SNCL).
- **Vendors**: `parse_part_number` / `from_part_number` for Festo `DSBC-…`,
  `DSNU-…`, `ADN-…`, `QS…` and SMC `C96…` / `CP96…`, `CJ2…`, `KQ2…`.
- **Calculators**: `cylinder_force`, `air_consumption`, `buckling_check`,
  `max_stroke_for_load`.
- **Demo**: `PickAndPlaceAxis`, an ISO 15552 axis with a rod-clevis carriage
  carrying an ISO 6432 Z cylinder, fed by a 5/2 valve with fittings.

```python
from cadbuildr.foundation import Assembly, show
from cadbuildr.pneumatics import ISO15552Cylinder, FootMounting, RodClevis, PushInFitting

asm = Assembly()
cyl = ISO15552Cylinder(bore=50, stroke=200, stroke_position=100)
asm.ground(cyl)
asm.connect(FootMounting(50).interface("cylinder"), cyl.interface("rear_mount"))
asm.connect(RodClevis("M16x1.5").interface("rod"), cyl.interface("rod_end"))
asm.connect(PushInFitting("elbow", 8, "G1/4").interface("thread"), cyl.interface("port_rear"))
print(cyl.forces, [i for i in asm.check() if i["severity"] == "error"])
show(asm)
```

```python
from cadbuildr.foundation import Assembly
from cadbuildr.pneumatics import ValveIsland, ISO15552Cylinder, PushInFitting, route_tube

asm = Assembly()
island = ValveIsland(4, ["M52", "B52", None, "P53C"], size=14, port="Q8")   # VABM-L1-14S rail
asm.ground(island)
cyl = ISO15552Cylinder(bore=50, stroke=200)
asm.add_component(cyl, at=(0, 300, 0))
fit = PushInFitting("elbow", 8, "G1/4")
asm.connect(fit.interface("thread"), cyl.interface("port_rear"))
route_tube(asm, island.interface("station0_2"), fit.interface("tube"))   # PU 8, R20 bends
print(island.bom_lines())   # VABM-L1-14S-G14-4, VUVG-L14-M52-MT-Q8-1R8L, ..., VABB-L1-14
```

### Catalogue

| Item | Standard / vendor | Sizes | Source |
|---|---|---|---|
| `ISO15552Cylinder`, `RoundCylinder`, `CompactCylinder` | ISO 15552 / 6432 / 21287 | 32-125 / 8-25 / 20-100 | Festo DSBG, DSNU, ADN catalogues |
| `GuidedCylinder` | Festo DFM / SMC MGPM | DFM 12-25, MGP 12-100 | Festo DFM 2021/04, SMC MGP |
| `VUVGValve`, `VABMRail`, `VUVGBlankingPlate`, `ValveIsland` | Festo VUVG / VABM / VABB | 10, 14, 18; 2-16 positions | Festo VUVG / VTUG 2017/02 |
| `VTUGEnvelope`, `VTUGRail`, `ElectricalInterfaceEnvelope` | Festo VTUG, VAEM | 10, 14, 18; 4-24 positions | Festo VUVG / VTUG 2017/02 |
| `MPALEnvelope` | Festo MPA-L | 10, 14, 20; 1-32 positions | VMPAL data sheets |
| `SYValveIsland`, `SYManifoldBase`, `SYValveEnvelope` | SMC SS5Y3-41 / SS5Y5-41 | 2-20 stations | SMC SY catalogue |
| `TubeRoute`, `PneumaticTube`, `TubeBend` | SMC TU / T tubing | OD 4-12 | SMC TU / T |
| `PushInFitting`, `Silencer`, `FlowControlValve` | SMC KQ2 | OD 4-12, 1/8-1/2 | SMC KQ2 |
| Mountings (15552) | ISO 15552 MS1, MF1, MP2, MP4 | 32-125 | Festo DSBG accessories |
| Mountings (6432 / 21287) | HBN, FBN, LBN / HNA, FNC, SNCL | 8-25 / 20-100 | Festo DSNU / ADN accessories |
| `SolenoidValveEnvelope`, `ValveSubBase`, `ValveManifold` | ISO 5599-1 | 1-3 | ISO 5599-1 |
| `FRLUnit` | SMC AC | AC20-AC40 | SMC AC |

```bash
python -m cadbuildr.foundation.library manifest cadbuildr.pneumatics
echo '{"item": "pneumatics:ISO15552Cylinder", "inputs": {"bore": 63, "stroke": 320}}' | python -m cadbuildr.foundation.library eval
```

Agent recipes: [`SKILL.md`](SKILL.md) (mirror:
`threepointo/skills/libraries/cadbuildr_pneumatics.md`). Content plan:
`docs/specs/plan_library-content_00003/packages/pneumatics.md`.

## Tags

cad, python, library, pneumatics, iso-15552, iso-6432, iso-21287, push-in-fittings, festo, smc,
valve-island, vuvg, vtug, mpa-l, sy3000, guided-cylinder, tube-routing

## Status

yellow

## Guidelines

- Every dimension comes from a cited table in `tables.py`; gaps are listed as `Estimated:`.
- Place parts with `ground` / `connect` through interfaces; the rod moves only by its slider.
- Keep-outs that are not modelled mechanisms are named `...Envelope`.
- Threads are cosmetic with correct major / minor diameters, recorded in `part.threads`.
- Fail loudly with named errors (`UnknownSize`, `StrokeError`, `ThreadMismatch`, ...).
- No vendor CAD files or drawings; dimensions only, cited.

## Dependencies

PyPI: `cadbuildr-foundation` (configurables, interfaces, joints, checks) and
`cadbuildr-stdlib` (pipe-thread table, ISO thread profile).

### Upstream

- (none)

### Downstream

- (none)
