"""cadbuildr-pneumatics: pneumatic cylinders, mountings, fittings, valves and FRLs.

* :mod:`.cylinders`: ISO 15552 profile cylinders (bores 32-125), ISO 6432
  round mini cylinders (8-25, and SMC CJ2), ISO 21287 compact cylinders;
  the piston rod rides a slider joint whose offset is ``stroke_position``.
* :mod:`.mountings`: foot (MS1), flange (MF1/MF2), swivel flanges (MP2
  clevis / MP4 eye), trunnion flange + supports, ISO 8140 rod clevis,
  ISO 8139 rod eye with its spherical bushing, clevis pins.
* :mod:`.fittings`: push-in fittings (straight, elbow, tee, bulkhead) for
  4-12 mm tube with R / G / NPT threads and real collets; PU / PA tubing
  with bend-radius checks; silencers; flow controls.
* :mod:`.valves`: ISO 5599-1 solenoid valve envelopes, sub-bases, manifolds.
* :mod:`.frl`: modular filter / regulator / lubricator envelopes and units.
* :mod:`.vendors`: Festo / SMC part numbers -> configurations.
* :mod:`.calc`: force (F = p A, annulus on return), air consumption, Euler
  buckling (also a ``__checks__`` on every cylinder).
* :mod:`.islands`: Festo VUVG valves, VABM manifold rails, VABB blanking
  plates, VTUG / MPA-L terminal envelopes, the ``ValveIsland`` configurator
  with Festo order codes (``VUVG-L14-M52-MT-Q8-1R8L``).
* :mod:`.smc_valves`: SMC SY3000 / SY5000 type 41 manifolds and valves.
* :mod:`.routing`: tube routing between push-in ports (lines + arcs, bend
  radius checked).
* :mod:`.guided`: compact guided cylinders Festo DFM / SMC MGP.
* :mod:`.small_mountings`: ISO 6432 (HBN, FBN, LBN) and ISO 21287 (HNA,
  FNC, SNCL) mountings.
* :mod:`.demos`: a pick-and-place axis assembled only with ``connect``.

Everything that mates carries a typed interface (:mod:`.interfaces`):
``PortThread`` / ``FittingThread``, ``TubePort`` / ``TubeEnd`` (OD
checked), ``CylinderMount`` / ``MountingFace``, ``PistonRodEnd`` /
``RodEndSocket``, ``ValveFace`` / ``ValveSeat``, ``ModuleIn`` /
``ModuleOut``, ``TrunnionPin`` / ``TrunnionBearing``.
"""

from . import interfaces  # noqa: F401  (registers the mate rules)
from .calc import (
    BUCKLING_CASES,
    air_consumption,
    buckling_check,
    buckling_load,
    cylinder_force,
    max_stroke_for_load,
)
from .cylinders import (
    CompactCylinder,
    CompactCylinderBody,
    CylinderCap,
    ISO15552Cylinder,
    NoseNut,
    PistonRod,
    ProfileBarrel,
    RodNut,
    RoundCylinder,
    RoundCylinderBody,
    iso15552_layout,
)
from .demos import BasePlate, CarriagePlate, PickAndPlaceAxis
from .errors import (
    BucklingError,
    PartNumberError,
    PneumaticsError,
    RouteError,
    StrokeError,
    ThreadMismatch,
    TubeSizeMismatch,
    UnknownSize,
)
from .fittings import (
    BulkheadNut,
    FlowControlValve,
    PneumaticTube,
    PushInCollet,
    PushInFitting,
    PushInFittingBody,
    Silencer,
    TubeBend,
    fitting_thread,
)
from .frl import FRLModuleEnvelope, FRLUnit, ModularSpacer
from .guided import GuidedCylinder, GuidedHousing, GuidedYoke, guided_layout
from .islands import (
    ELECTRICAL,
    ElectricalInterfaceEnvelope,
    MPALEnvelope,
    TerminalEndPlate,
    VABMRail,
    VTUGEnvelope,
    VTUGRail,
    VUVGBlankingPlate,
    VUVGValve,
    VUVG_FUNCTIONS,
    ValveIsland,
    parse_vuvg,
    vuvg_code,
)
from .interfaces import (
    CylinderMount,
    FittingThread,
    ModuleIn,
    ModuleOut,
    MountingFace,
    PistonRodEnd,
    PortThread,
    RodEndSocket,
    TrunnionBearing,
    TrunnionPin,
    TubeEnd,
    TubePort,
    ValveFace,
    ValveSeat,
)
from .mountings import (
    ClevisPin,
    FlangeMounting,
    FootMounting,
    RodClevis,
    RodEye,
    SphericalBushing,
    SwivelFlange,
    TrunnionFlange,
    TrunnionSupport,
)
from .routing import TubeRoute, fillet_path, port_pose, route_tube
from .small_mountings import (
    ClevisFoot,
    CompactFlangeMounting,
    CompactFootMounting,
    CompactSwivelFlange,
    RoundFlangeMounting,
    RoundFootMounting,
)
from .smc_valves import SY_FUNCTIONS, SYManifoldBase, SYValveEnvelope, SYValveIsland, sy_valve_code
from .threads import CosmeticThread, ThreadSpec, check_thread_pair, thread_spec
from .valves import SolenoidValveEnvelope, ValveManifold, ValveOnSubBase, ValveSubBase
from .vendors import CATALOGUES, from_part_number, parse_part_number

LIBRARY_ID = "pneumatics"
LIBRARY_NAME = "Pneumatics"
LIBRARY_TAB = "Pneumatics"

TOOLBAR = {
    "tab": LIBRARY_TAB,
    "sections": [
        {
            "id": "cylinders",
            "label": "Cylinders",
            "items": ["ISO15552Cylinder", "RoundCylinder", "CompactCylinder"],
        },
        {
            "id": "cylinder_parts",
            "label": "Cylinder parts",
            "items": [
                "ProfileBarrel",
                "CylinderCap",
                "PistonRod",
                "RodNut",
                "RoundCylinderBody",
                "NoseNut",
                "CompactCylinderBody",
            ],
        },
        {
            "id": "mountings",
            "label": "Mountings",
            "items": [
                "FootMounting",
                "FlangeMounting",
                "SwivelFlange",
                "TrunnionFlange",
                "TrunnionSupport",
                "RoundFootMounting",
                "RoundFlangeMounting",
                "ClevisFoot",
                "CompactFootMounting",
                "CompactFlangeMounting",
                "CompactSwivelFlange",
            ],
        },
        {
            "id": "rod_ends",
            "label": "Rod ends",
            "items": ["RodClevis", "RodEye", "SphericalBushing", "ClevisPin"],
        },
        {
            "id": "fittings",
            "label": "Fittings & tubing",
            "items": [
                "PushInFitting",
                "PushInFittingBody",
                "PushInCollet",
                "BulkheadNut",
                "PneumaticTube",
                "TubeBend",
                "TubeRoute",
                "Silencer",
                "FlowControlValve",
            ],
        },
        {
            "id": "valves",
            "label": "Valves",
            "items": [
                "ValveOnSubBase",
                "SolenoidValveEnvelope",
                "ValveSubBase",
                "ValveManifold",
            ],
        },
        {
            "id": "valve_islands",
            "label": "Valve islands",
            "items": [
                "ValveIsland",
                "VUVGValve",
                "VABMRail",
                "VUVGBlankingPlate",
                "VTUGRail",
                "TerminalEndPlate",
                "ElectricalInterfaceEnvelope",
                "VTUGEnvelope",
                "MPALEnvelope",
                "SYValveIsland",
                "SYManifoldBase",
                "SYValveEnvelope",
            ],
        },
        {
            "id": "guided",
            "label": "Guided cylinders",
            "items": ["GuidedCylinder", "GuidedHousing", "GuidedYoke"],
        },
        {
            "id": "air_prep",
            "label": "Air preparation",
            "items": ["FRLUnit", "FRLModuleEnvelope", "ModularSpacer"],
        },
        {
            "id": "demos",
            "label": "Demos",
            "items": ["PickAndPlaceAxis", "BasePlate", "CarriagePlate"],
        },
    ],
}

__all__ = [
    "BUCKLING_CASES",
    "BasePlate",
    "BucklingError",
    "BulkheadNut",
    "CATALOGUES",
    "CarriagePlate",
    "ClevisFoot",
    "ClevisPin",
    "CompactCylinder",
    "CompactCylinderBody",
    "CompactFlangeMounting",
    "CompactFootMounting",
    "CompactSwivelFlange",
    "CosmeticThread",
    "CylinderCap",
    "CylinderMount",
    "ELECTRICAL",
    "ElectricalInterfaceEnvelope",
    "FRLModuleEnvelope",
    "FRLUnit",
    "FittingThread",
    "FlangeMounting",
    "FlowControlValve",
    "FootMounting",
    "GuidedCylinder",
    "GuidedHousing",
    "GuidedYoke",
    "ISO15552Cylinder",
    "MPALEnvelope",
    "ModularSpacer",
    "ModuleIn",
    "ModuleOut",
    "MountingFace",
    "NoseNut",
    "PartNumberError",
    "PickAndPlaceAxis",
    "PistonRod",
    "PistonRodEnd",
    "PneumaticTube",
    "PneumaticsError",
    "PortThread",
    "ProfileBarrel",
    "PushInCollet",
    "PushInFitting",
    "PushInFittingBody",
    "RodClevis",
    "RodEndSocket",
    "RodEye",
    "RodNut",
    "RoundCylinder",
    "RoundCylinderBody",
    "RoundFlangeMounting",
    "RoundFootMounting",
    "RouteError",
    "SYManifoldBase",
    "SYValveEnvelope",
    "SYValveIsland",
    "SY_FUNCTIONS",
    "Silencer",
    "SolenoidValveEnvelope",
    "SphericalBushing",
    "StrokeError",
    "SwivelFlange",
    "TerminalEndPlate",
    "ThreadMismatch",
    "ThreadSpec",
    "TrunnionBearing",
    "TrunnionFlange",
    "TrunnionPin",
    "TrunnionSupport",
    "TubeBend",
    "TubeEnd",
    "TubePort",
    "TubeRoute",
    "TubeSizeMismatch",
    "UnknownSize",
    "VABMRail",
    "VTUGEnvelope",
    "VTUGRail",
    "VUVGBlankingPlate",
    "VUVGValve",
    "VUVG_FUNCTIONS",
    "ValveFace",
    "ValveIsland",
    "ValveManifold",
    "ValveOnSubBase",
    "ValveSeat",
    "ValveSubBase",
    "air_consumption",
    "buckling_check",
    "buckling_load",
    "check_thread_pair",
    "cylinder_force",
    "fillet_path",
    "fitting_thread",
    "from_part_number",
    "guided_layout",
    "iso15552_layout",
    "max_stroke_for_load",
    "parse_part_number",
    "parse_vuvg",
    "port_pose",
    "route_tube",
    "sy_valve_code",
    "thread_spec",
    "vuvg_code",
]
