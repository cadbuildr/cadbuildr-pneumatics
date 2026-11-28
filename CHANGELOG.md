# Changelog

## 0.1.0 — 2026-11-28

First release (developed in the CADbuildr monorepo, `py/packages/cadbuildr/pneumatics`).

- Cylinders: ISO 15552 profile cylinders (bores 32–125: profile barrel with
  sensor slots, end caps with the TG mounting threads, EE ports, KK rod
  thread), ISO 6432 round cylinders (8–25, plus SMC CJ2 6/10/16) and ISO 21287
  compact cylinders (20–100, female or male rod thread, mounting holes tapped
  from both ends). The piston rod rides a slider joint whose offset is
  `stroke_position`.
- Mountings: foot (MS1), flange (MF1/MF2), swivel flanges (MP2 clevis, MP4
  eye), trunnion flange and supports; ISO 8140 rod clevis, ISO 8139 rod eye
  with its spherical bushing, clevis pins. All connect through typed
  interfaces (`CylinderMount` / `MountingFace`, `PistonRodEnd` / `RodEndSocket`).
- Push-in fittings for 4–12 mm tube (straight, elbow, tee, bulkhead) with
  R / G / NPT threads and collets; `TubePort` checks the tube OD. PU / PA
  tubing with minimum bending radius and a bend check; silencers; flow controls.
- ISO 5599-1 solenoid valve envelopes (5/2, 5/3), sub-bases and manifolds;
  modular FRL envelopes and units.
- Festo (DSBC, DSNU, ADN, QS) and SMC (C96 / CP96, CJ2, KQ2) part numbers
  parsed into configurations.
- Calculators: force (F = p·A, annulus on return), air consumption per
  cycle, Euler buckling with the mounting factor (also a `__checks__` hook on
  every cylinder).
- Demo: pneumatic pick-and-place axis assembled with `connect` only.
