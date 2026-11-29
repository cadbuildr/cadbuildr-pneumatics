---
name: cadbuildr-pneumatics
description: Pneumatic components with cadbuildr.pneumatics — ISO 15552 profile cylinders (32-125), ISO 6432 round cylinders (8-25, SMC CJ2), ISO 21287 compact cylinders with a sliding piston rod (stroke_position), foot / flange / swivel / trunnion mountings, ISO 8140 rod clevis and ISO 8139 rod eye, push-in fittings 4-12 mm (straight, elbow, tee, bulkhead; R / G / NPT), PU / PA tubing with bend-radius checks, silencers, flow controls, ISO 5599-1 valve envelopes, sub-bases, manifolds, Festo VUVG valve islands (ValveIsland on VABM / VTUG rails, VUVG order codes, multipin / IO-Link / AS-i envelopes, VTUG and MPA-L envelopes), SMC SY3000 / SY5000 manifolds, tube routing between push-in ports with bend-radius checks, Festo DFM / SMC MGP guided cylinders, ISO 6432 / ISO 21287 foot / flange / clevis mountings, FRL units, Festo / SMC part numbers (DSBC, DSNU, ADN, QS, C96, CJ2, KQ2), force / air consumption / Euler buckling.
---

# cadbuildr-pneumatics

Use it for anything with compressed air: actuators, their mountings, fittings,
tubes, valves and air preparation. Never model a cylinder as a box and a rod as a
cylinder you move by hand, never guess a rod thread or a mounting pattern: the
library has the ISO dimensions and the interfaces. Needs `cadbuildr-foundation`,
`cadbuildr-stdlib`.

```python
from cadbuildr.foundation import Assembly, show
from cadbuildr.pneumatics import ISO15552Cylinder, FootMounting, RodClevis, ClevisPin, PushInFitting, PneumaticTube

asm = Assembly()
cyl = ISO15552Cylinder(bore=50, stroke=200, stroke_position=100)   # rod on a slider joint
asm.ground(cyl)
asm.connect(FootMounting(50).interface("cylinder"), cyl.interface("rear_mount"))
asm.connect(FootMounting(50).interface("cylinder"), cyl.interface("front_mount"))
clevis = RodClevis("M16x1.5")                                       # ISO 8140, KK of bore 50
asm.connect(clevis.interface("rod"), cyl.interface("rod_end"))
fit = PushInFitting("elbow", 8, "G1/4")                             # EE of bore 50 is G1/4
asm.connect(fit.interface("thread"), cyl.interface("port_rear"))
asm.connect(PneumaticTube(8, "PU", 400).interface("end_a"), fit.interface("tube"))
print(cyl.forces)                       # {'extend_n': 1178.1, 'retract_n': 989.6, ...} at 6 bar
print([i for i in asm.check() if i["severity"] == "error"])   # [] (buckling checked too)
show(asm)
```

## Cylinders (frame: +Z along the rod, rear face on z = 0)

| Class | Standard | Bores | Interfaces |
|---|---|---|---|
| `ISO15552Cylinder(bore, stroke, stroke_position)` | ISO 15552 | 32 40 50 63 80 100 125 | `front_mount` `rear_mount` (`CylinderMount`, TG pattern), `rod_end` (`PistonRodEnd` KK), `port_front` `port_rear` (`PortThread` EE) |
| `RoundCylinder(bore, stroke, stroke_position, series=)` | ISO 6432 / `series="SMC CJ2"` | 8-25 / 6 10 16 | `front_mount` (nose), `rear_eye` (`PivotHole`), `rod_end`, ports (M5 / G1/8) |
| `CompactCylinder(bore, stroke, rod_end="female"/"male")` | ISO 21287 | 20-100 | `front_mount` `rear_mount`, `rod_end`, ports; body groups `front_threads` / `rear_threads` (tapped `ScrewHole`) |

- `stroke_position` is the slider offset (0 = retracted); out of range -> `StrokeError`.
- `cyl.forces` (F = p A, annulus on return), `pressure_bar=`, `load_n=`, `mounting=`
  (`fixed-free`, `pinned-pinned`, `fixed-guided`, `fixed-pinned`, `fixed-fixed`),
  `buckling_safety=` drive the `pneumatics.buckling` check (error when the rod buckles).
- Parts: `ProfileBarrel`, `CylinderCap`, `PistonRod`, `RodNut`, `RoundCylinderBody`,
  `NoseNut`, `CompactCylinderBody`. Threads are recorded in `part.threads`
  (designation, major, minor, pitch, length); `modeled_threads=True` adds the helical KK.

## Mountings and rod ends

`FootMounting(bore)` (MS1), `FlangeMounting(bore)` (MF1/MF2), `SwivelFlange(bore, kind="clevis"|"eye")`
(MP2 / MP4, `pivot` = `PivotHole`), `TrunnionFlange(bore)` (`pin_pos` / `pin_neg` = `TrunnionPin`),
`TrunnionSupport(pin_d)` (`bearing` = `TrunnionBearing`, revolute), `RodClevis(thread)` (ISO 8140,
`rod` + `pivot`), `RodEye(thread)` + `SphericalBushing(thread)` (ISO 8139), `ClevisPin(d, grip, inner=)`
(`shoulder` / `inner` = `PivotPin`). Mountings connect by `interface("cylinder")` to
`front_mount` / `rear_mount`; feet hang below the ports with the default clock.

## Fittings, tubing, silencers, flow controls

```python
from cadbuildr.pneumatics import PushInFitting, PneumaticTube, TubeBend, Silencer, FlowControlValve
PushInFitting("straight", 6, "R1/8")    # KQ2H06-01AS; "G1/8", "1/8 NPT" too; part_number set for the BOM
PushInFitting("tee", 8); PushInFitting("bulkhead", 10, panel_thickness=4)
PneumaticTube(6, "PU", 500)             # min_bend_radius 15 (SMC TU0604); "PA" = nylon T0604 (24)
TubeBend(8, "PA", radius=30)            # check(): error, below 48 mm
Silencer("G1/4"); FlowControlValve(6, "R1/8")
```

`TubePort` seats a tube at the insertion depth M and refuses another OD
(`IncompatibleInterfaces ... TubeSizeMismatch`). `FittingThread` into `PortThread`:
size and form must match (`ThreadMismatch`); an R taper in a G port connects with a
`thread_form` warning.

## Valves and FRL

`ValveOnSubBase(size=1, function="5/2 double solenoid")` (`port_1` .. `port_5`, `base`),
`SolenoidValveEnvelope(size, function)` (keep-out, `ValveFace`), `ValveSubBase(size)`,
`ValveManifold(size, stations)` (`seat{i}`, `port{i}_2/4`, common `port_1/3/5`).
Functions: `5/2 single solenoid`, `5/2 double solenoid`, `5/3 closed / exhaust / pressure centre`.
`FRLUnit("AC20", port="1/4", thread_type="Rc"|"G"|"NPT")` (`port_in`, `port_out`, `gauge`).

## Valve islands (Festo VUVG, VTUG, MPA-L; SMC SY)

```python
from cadbuildr.pneumatics import ValveIsland, VUVGValve, vuvg_code, parse_vuvg, VTUGEnvelope, MPALEnvelope
isl = ValveIsland(4, ["M52", "B52", None, "VUVG-L14-P53C-T-Q8-1R8L"], size=14, port="Q8")
isl.interface("station0_2")      # TubePort od 8 on valve 0 (ports 2 / 4 on top of each valve)
isl.interface("port_1")          # supply G1/4 on the rail end (port_3 / port_5 exhausts)
isl.bom_lines()                  # VABM-L1-14S-G14-4, VUVG-L14-..., VABB-L1-14 with quantities
ValveIsland(8, size=10, electrical="IO-Link")   # VTUG: VAEM I-Port + rail + end plate, VUVG-S..-1T1L
vuvg_code(14, "M52", "Q8")       # 'VUVG-L14-M52-MT-Q8-1R8L'; parse_vuvg() validates a code
```

- `electrical`: `individual` (M8 per valve, VABM-L1-..S, 2-16 positions), `AS-i` (same +
  AS-i module envelope), `multipin`, `multipin flat cable`, `IO-Link` (VTUG, 4-24 positions,
  overall length = catalogue L1).
- `valves` entries: function (`M52`, `B52`, `P53C/U/E`, `T32C/U/H`, or "5/2 single
  solenoid"...), a full order code, a dict of `VUVGValve` kwargs, `None` = blanking plate.
- Ports per size: 10 `M5`/`M7`/`Q4`/`Q6`, 14 `G18`/`Q4`/`Q6`/`Q8`, 18 `G14`/`Q6`/`Q8`/`Q10`.
- `VTUGEnvelope(size, positions)`, `MPALEnvelope(size, positions, qs)`: keep-outs with
  `station{i}_2/4` ports at the catalogue grid (10.5 / 16 / 19; MPA-L 10.7 / 14.9 / 21.2).
- SMC: `SYValveIsland(3000|5000, n_stations, valves=["single", "double", None], port="C6")`,
  `station{i}_A/B`, `port_P/EA/EB`; `bom_lines()` -> `SS5Y3-41-04-C6`, `*SY3140-5LZ`.

## Tube routing

```python
from cadbuildr.pneumatics import route_tube, TubeRoute
route_tube(asm, island.interface("station0_2"), fitting.interface("tube"), via=[(0, 150, 150)])
TubeRoute(6, "PU", [(0, 0, 0), (0, 0, 60), (80, 0, 60)], radius=20)   # lines + arcs
```

Ends are seated at the ports' insertion depth and connected (OD checked). Radius defaults to
the tube's minimum bending radius; a smaller one gives a `pneumatics.bend_radius` error in
`check()`; bends that do not fit raise `RouteError`. Built as segmented solids (no sweep).

## Guided cylinders and small-cylinder mountings

`GuidedCylinder("Festo DFM" | "SMC MGP", bore, stroke, stroke_position)` (DFM 12-25 strokes
10-100, MGPM 12-100 strokes 10-50): `tool` (yoke face), `port_rear/front`, `base`;
`overall_length` = catalogue L1 / A + stroke; `part_number` `DFM-16-40-P-A-GF` / `MGPM16-30Z`.
ISO 6432: `RoundFootMounting(bore)` (HBN), `RoundFlangeMounting(bore)` (FBN) on
`front_mount` (cylinder `with_nut=False`), `ClevisFoot(pin_d)` (LBN) + `ClevisPin` on
`rear_eye`. ISO 21287: `CompactFootMounting`, `CompactFlangeMounting`,
`CompactSwivelFlange` (+ `ClevisFoot`) on `front_mount` / `rear_mount`.

## Vendor part numbers

```python
from cadbuildr.pneumatics import parse_part_number, from_part_number
parse_part_number("DSBC-32-100-PPVA-N3")   # {'item': 'ISO15552Cylinder', 'inputs': {'bore': 32, 'stroke': 100}, ...}
from_part_number("KQ2L06-01AS")            # PushInFitting elbow 6 mm R1/8, BOM part number kept
# Festo DSBC / DSNU / ADN / QS QSL QST QSS; SMC C96 / CP96, CJ2, KQ2H / L / T / E
```

## Calculators

```python
from cadbuildr.pneumatics import cylinder_force, air_consumption, buckling_check, max_stroke_for_load
cylinder_force(50, 20, 6)                         # extend 1178 N, retract 990 N
air_consumption(32, 12, 100, 6, cycles_per_min=20)  # NL per cycle / per minute
buckling_check(12, 1525, 1500, "fixed-free")      # {'ok': False, 'euler_n': ..., 'allowable_n': ...}
```

## Demo

`PickAndPlaceAxis(x_position=, z_position=, payload_kg=)`: ISO 15552 Ø32 on two feet, rod
clevis + pin + carriage, ISO 6432 Ø16 vertical cylinder, 5/2 valve on a sub-base with
fittings and silencers; checks payload lift and lists the (unrouted) tube runs.

## Not modelled

Valve spools / coils (envelopes; VUVG bodies are solid with real ports), internal
manifold passages (simplified), exact swept tube paths (segmented solids), cushioning screws, M5 push-in fittings, the ISO 5599-1 seat layout
(bolt / orifice positions estimated).
