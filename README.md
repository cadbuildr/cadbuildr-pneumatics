# cadbuildr-pneumatics

## Summary

Pneumatic components for CADbuildr: ISO 15552 / 6432 / 21287 cylinders with a sliding rod,
mountings and rod ends, push-in fittings and tubing, ISO 5599-1 valves, FRL units, Festo / SMC
part numbers and force / air / buckling calculators, all with typed interfaces.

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

```bash
python -m cadbuildr.foundation.library manifest cadbuildr.pneumatics
echo '{"item": "pneumatics:ISO15552Cylinder", "inputs": {"bore": 63, "stroke": 320}}' | python -m cadbuildr.foundation.library eval
```

Agent recipes: [`SKILL.md`](SKILL.md) (mirror:
`threepointo/skills/libraries/cadbuildr_pneumatics.md`). Content plan:
`docs/specs/plan_library-content_00003/packages/pneumatics.md`.

## Tags

cad, python, library, pneumatics, iso-15552, iso-6432, iso-21287, push-in-fittings, festo, smc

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
