"""Dimension tables, each with its source. Lengths in mm, masses in g.

Sources (public datasheets; dimensions only):

* ISO 15552 profile cylinders: Festo "Standards-based cylinders DSBG, to
  ISO 15552" catalogue 2025/05, Datasheet - Dimensions (columns A, B, BG, E,
  EE, G, L2, L3, L7, L8, MM, PL, RT, TG, VA, VD, WH, ZJ, ZM, beta1..3, KK),
  https://docs.rs-online.com/c20a/A700000014064941.pdf ; cross-checked
  against Tameson "Cylinders ISO 15552" sheet
  https://storage.tameson.com/asset/Products/Manuals/EN/cylinders-15552.pdf
  (KK, MM, B, AM, WH, ZJ, EE, TG, SW, RT agree). The ISO 15552 interface
  dimensions are the same for every vendor; ``E`` and ``L2`` / ``L3`` / ``L7``
  are DSBG values. Masses: Festo DSBC data sheets (DSBC-50 part 1463766,
  https://docs.rs-online.com/8476/A700000014456162.pdf ; DSBC-125-400
  part 8165678, https://docs.rs-online.com/f1c1/A700000013130595.pdf).
* ISO 15552 mountings: same DSBG catalogue, Accessories: foot HNC, flange
  FNC, trunnion flange ZNCF, trunnion support LNZG, swivel flanges SNC
  (clevis, ISO MP2) and SNCL (eye, ISO MP4), with masses.
* ISO 8140 rod clevis (AP2): ISO 8140:2018 Table 1 (KK, AV, CK, CE, CL, CM,
  LE, ER), https://cdn.standards.iteh.ai/samples/72169/e9bfd016ccf5477aab6f78096769e174/ISO-8140-2018.pdf
* ISO 8139 rod end spherical eye: ISO 8139:1991 Table 1 (KK, CN, EN, CE, ER,
  LE, AX, tilt 4 deg), https://cdn.standards.iteh.ai/samples/15221/8f3918ee944a4a84b92c506b08852f34/ISO-8139-1991.pdf
* ISO 6432 round cylinders: Festo "Round cylinders DSNU" catalogue 2025/05,
  Datasheet - Dimensions DSNU-8 ... 25 (AM, B, BE, BF, CD, D, D4, E, EE, EW,
  G, KK, KV, KW, MM, L, L2, PL, VD, WF, XC, ZJ, beta1),
  https://docs.rs-online.com/c894/A700000014065005.pdf
* ISO 21287 compact cylinders: Festo "Compact cylinders ADN, to ISO 21287"
  catalogue 2023/05, Dimensions - Basic version and Variants (BG, E, EE, MM,
  PL, RT, TG, ZA, ZB, KF, AF, KK, A),
  https://cdn.shopify.com/s/files/1/0049/4855/7914/files/ADN_EN.pdf
* SMC CJ2 round cylinders: SMC "Air Cylinder CJ2 Series" catalogue,
  Dimensions - Basic (B), https://static.smc.eu/pdf/cj2.pdf
* Push-in fittings: SMC "10-KQ2 Metric Size One-touch Fittings" catalogue
  (dimensions as KQ2), male connector KQ2H (sealant), male elbow KQ2L
  (sealant), union tee KQ2T, bulkhead union KQ2E,
  https://ca01.smcworld.com/catalog/Clean-en/mpv/cat02-23-ft-kq2_en/data/cat02-23-ft-kq2_en.pdf
* Tubing: SMC TU polyurethane (min. bending radius, 20 degC) and SMC T
  nylon catalogue https://static.smc.eu/pdf/T_EU.pdf (T series figures as
  reported for T0604 / T0806 / T1075 / T1209: 24 / 48 / 60 / 75 mm).
* ISO 5599-1 valve interface: ISO 5599-1:1989 Table 1 (sizes 1-3: L1, LT,
  W, X, Y, T, orifice area),
  https://cdn.standards.iteh.ai/samples/11670/ab79e5d886d3468682115717cbedbc43/ISO-5599-1-1989.pdf
* FRL: SMC "Modular F.R.L. Units AC10 to AC60" catalogue, Dimensions
  (A, B, C, F, G, J, P1, P2, masses),
  https://docs.rs-online.com/8c24/A700000013416186.pdf
* Festo VUVG valves, VABM manifold rails, VABB blanking plates, VTUG valve
  terminals and VAEM electrical interfaces: Festo "Solenoid valves VUVG /
  Valve terminals VTUG" catalogue 2017/02 (VUVG-L-10/14/18 dimensions B1,
  H1, L1, L7 / L6, L8 .. L12, D2; VABM-L1-..S rail B2 .. B6, H2, H3, L1 /
  L2 tables and weights; VTUG I-Port L1 / L3 / L5 tables, B1, H1, grid;
  VAEM-L1-S-M1 / -M3 / -PT B1, L1, H1; order codes VUVG / VABM),
  https://docs.rs-online.com/9a74/0900766b815c34bf.pdf
* Festo MPA-L: grid / width / length of the sub-bases from the Festo data
  sheets VMPAL-AP-10 (554311: 10.7 / 107.3 mm), VMPAL-AP-14-... (560979:
  14.9 / 107.3 mm), VMPAL-AP-20 (560974: 21.2 / 107.3 mm),
  https://ftp.festo.com/public/PNEUMATIC/SOFTWARE_SERVICE/DataSheet/EN_GB/554312.pdf ;
  end plate VMPAL-EPL-AP data sheet (8087171: 43.1 x 107.5 x 50.2 mm),
  https://docs.rs-online.com/c82e/A700000014440397.pdf ; widths, QS port
  sizes and max. 32 positions: Festo "Valve terminals" overview,
  https://docs.rs-online.com/2a44/A700000014068365.pdf
* SMC SY3000 / SY5000 base-mounted bar-stock manifolds type 41: SMC
  "Series SY 5 Port Rubber Seal Solenoid Valve" catalogue, SS5Y3-41 /
  SS5Y5-41 dimensions (pitch, L1 / L2 table, base height and depth, A / B
  port heights, P / EA / EB spacing, valve length, weight formula, order
  codes), https://docs.rs-online.com/eebc/0900766b80e372f1.pdf
* SMC MGP compact guide cylinders: SMC "Compact Guide Cylinder Series MGP"
  catalogue, MGPM / MGPL common dimensions ø12 .. ø100,
  https://www.ocpneumatics.com/content/pdf/smc/70AMGP.pdf
* Festo DFM guided drives: Festo "Guided drives DFM/DFM-B" catalogue
  2021/04, Data sheet - Dimensions Ø12 .. 25,
  https://docs.rs-online.com/0bfc/A700000007851031.pdf
* ISO 6432 mountings: Festo DSNU catalogue 2025/05 (above), Accessories:
  foot HBN, flange FBN, clevis foot LBN.
* ISO 21287 mountings: Festo ADN catalogue 2023/05 (above), Accessories:
  foot HNA, flange FNC, swivel flange SNCL.
"""

from __future__ import annotations

from typing import Any, Dict

__all__ = [
    "ADN",
    "AC_FRL",
    "CJ2",
    "DSNU",
    "FNC",
    "HNC",
    "ISO15552",
    "ISO5599",
    "ISO8139",
    "ISO8140",
    "KQ2H",
    "KQ2L",
    "KQ2T",
    "KQ2E",
    "LNZG",
    "SNC",
    "SNCL",
    "TUBING",
    "ZNCF",
    "VUVG",
    "VABM_S",
    "VTUG",
    "VAEM",
    "MPAL",
    "SY",
    "MGP",
    "DFM",
    "HBN",
    "FBN",
    "LBN",
    "HNA",
    "FNC_ADN",
    "SNCL_ADN",
]

# --------------------------------------------------------------------------- #
# ISO 15552 (Festo DSBG catalogue datasheet; ISO interface dimensions)
# --------------------------------------------------------------------------- #
# A = rod thread length (AM), B = front spigot (d11), BG = min thread depth of
# RT, E = end-cap square, EE = port, G = port boss length, L8 = body length at
# zero stroke, MM = rod, PL = port centre from end face, RT = mounting thread,
# TG = mounting pattern, VA = spigot height, VD = rod shoulder to spigot face,
# WH = front face to rod end, ZJ = rear face to rod end, ZM = through-rod
# overall, SW = rod flats (beta1), NUT = rod nut A/F (beta2), KK = rod thread.
ISO15552: Dict[int, Dict[str, Any]] = {
    32: dict(A=22, B=30, BG=16, E=45, EE="G1/8", G=28, L8=94, MM=12, PL=19.5,
             RT="M6", TG=32.5, VA=4, VD=10, WH=25, ZJ=119.1, ZM=146.1, SW=10,
             NUT=17, KK="M10x1.25"),
    40: dict(A=24, B=35, BG=16, E=54, EE="G1/4", G=33, L8=105, MM=16, PL=22.5,
             RT="M6", TG=38, VA=4, VD=10.5, WH=28.7, ZJ=133.9, ZM=164.8, SW=13,
             NUT=19, KK="M12x1.25"),
    50: dict(A=32, B=40, BG=16, E=64, EE="G1/4", G=33, L8=106, MM=20, PL=22.5,
             RT="M8", TG=46.5, VA=4, VD=11.5, WH=35.6, ZJ=141.8, ZM=179.8, SW=17,
             NUT=24, KK="M16x1.5"),
    63: dict(A=32, B=45, BG=16, E=75, EE="G3/8", G=40.5, L8=121, MM=20, PL=27.5,
             RT="M8", TG=56.5, VA=4, VD=15, WH=35.9, ZJ=157.1, ZM=195.4, SW=17,
             NUT=24, KK="M16x1.5"),
    80: dict(A=40, B=45, BG=17, E=93, EE="G3/8", G=43, L8=128, MM=25, PL=30,
             RT="M10", TG=72, VA=4, VD=15.7, WH=45.4, ZJ=173.6, ZM=221, SW=22,
             NUT=30, KK="M20x1.5"),
    100: dict(A=40, B=55, BG=17, E=110, EE="G1/2", G=48, L8=138, MM=25, PL=31.5,
              RT="M10", TG=89, VA=4, VD=19.2, WH=49.3, ZJ=187.5, ZM=238.8, SW=22,
              NUT=30, KK="M20x1.5"),
    125: dict(A=54, B=60, BG=20, E=136, EE="G1/2", G=44.7, L8=160, MM=32, PL=22.5,
              RT="M12", TG=110, VA=6, VD=20.5, WH=64.1, ZJ=225, ZM=290, SW=27,
              NUT=41, KK="M27x2"),
}  # fmt: skip

# Festo DSBC data sheets: (basic weight 0 mm stroke, + per 10 mm, moving
# mass 0 mm stroke, + per 10 mm), g.
DSBC_MASS: Dict[int, tuple] = {
    50: (1190, 56, 365, 25),
    125: (6768, 247, 2245, 63),
}

# Foot mounting HNC (ISO 15552 MS1): AB hole, AH axis height, AO hole edge
# distance, AT thickness, AU foot length from cap face, SA overall (both
# feet, +stroke), TR hole spacing across, US width, XA, XS; mass g.
HNC: Dict[int, Dict[str, Any]] = {
    32: dict(AB=7, AH=32, AO=6.5, AT=4, AU=24, SA=142, TR=32, US=45, XA=143.1, XS=46, mass=144),
    40: dict(AB=10, AH=36, AO=9, AT=4, AU=28, SA=161, TR=36, US=54, XA=161.9, XS=52.7, mass=193),
    50: dict(AB=10, AH=45, AO=9.5, AT=5, AU=32, SA=170, TR=45, US=64, XA=173.8, XS=62.6, mass=353),
    63: dict(AB=10, AH=50, AO=12.5, AT=5, AU=32, SA=185, TR=50, US=75, XA=189.1, XS=62.9, mass=436),
    80: dict(AB=12, AH=63, AO=15, AT=6, AU=41, SA=210, TR=63, US=93, XA=214.6, XS=80.4, mass=829),
    100: dict(AB=14.5, AH=71, AO=17.5, AT=6, AU=41, SA=220, TR=75, US=110, XA=228.5, XS=84.3, mass=1009),
    125: dict(AB=16.5, AH=90, AO=22, AT=8, AU=45, SA=250, TR=90, US=131, XA=270, XS=102, mass=1902),
}  # fmt: skip

# Flange mounting FNC (ISO MF1 / MF2): E height, FB hole (H13), MF
# thickness, R hole spacing (vertical), TF hole spacing (horizontal), UF
# length, W, ZF; mass g.
FNC: Dict[int, Dict[str, Any]] = {
    32: dict(E=45, FB=7, MF=10, R=32, TF=64, UF=80, W=16, ZF=129.1, mass=221),
    40: dict(E=54, FB=9, MF=10, R=36, TF=72, UF=90, W=18.7, ZF=143.9, mass=291),
    50: dict(E=65, FB=9, MF=12, R=45, TF=90, UF=110, W=23.6, ZF=153.8, mass=536),
    63: dict(E=75, FB=9, MF=12, R=50, TF=100, UF=120, W=23.9, ZF=169.1, mass=679),
    80: dict(E=93, FB=12, MF=16, R=63, TF=126, UF=150, W=29.4, ZF=189.6, mass=1495),
    100: dict(E=110, FB=14, MF=16, R=75, TF=150, UF=175, W=33.3, ZF=203.5, mass=2041),
    125: dict(E=132, FB=16, MF=20, R=90, TF=180, UF=210, W=45, ZF=245, mass=3775),
}  # fmt: skip

# Swivel flange SNC (ISO MP2, double clevis): CG slot (H14), CP overall
# width (h14), E, EK pin (H9), FL cap face to pin, L pin to end, SR end
# radius; mass g (die-cast aluminium).
SNC: Dict[int, Dict[str, Any]] = {
    32: dict(CG=14, CP=34, E=45, EK=10, FL=22, L=13, SR=10, mass=93),
    40: dict(CG=16, CP=40, E=54, EK=12, FL=25, L=16, SR=12, mass=140),
    50: dict(CG=21, CP=45, E=64, EK=16, FL=27, L=16, SR=12, mass=234),
    63: dict(CG=21, CP=51, E=75, EK=16, FL=32, L=21, SR=16, mass=331),
    80: dict(CG=25, CP=65, E=93, EK=20, FL=36, L=22, SR=16, mass=618),
    100: dict(CG=25, CP=75, E=110, EK=20, FL=41, L=27, SR=20, mass=865),
    125: dict(CG=37, CP=97, E=131, EK=30, FL=50, L=30, SR=25, mass=1728),
}  # fmt: skip

# Swivel flange SNCL (ISO MP4, single eye): CD bore (H9), EW eye width
# (h12), FL, L, MR end radius; mass g.
SNCL: Dict[int, Dict[str, Any]] = {
    32: dict(CD=10, E=45, EW=26, FL=22, L=13, MR=10, mass=71),
    40: dict(CD=12, E=54, EW=28, FL=25, L=16, MR=12, mass=95),
    50: dict(CD=12, E=64, EW=32, FL=27, L=16, MR=12, mass=158),
    63: dict(CD=16, E=75, EW=40, FL=32, L=21, MR=16, mass=225),
    80: dict(CD=16, E=93, EW=50, FL=36, L=22, MR=16, mass=436),
    100: dict(CD=20, E=110, EW=60, FL=41, L=27, MR=20, mass=606),
    125: dict(CD=25, E=131, EW=70, FL=50, L=30, MR=25, mass=1135),
}  # fmt: skip

# Trunnion flange ZNCF (ISO MT4 style flange trunnion): C2 across pins, TD
# pin (e9), TK flange thickness, TL pin length, TM between pin shoulders,
# US height; mass g (stainless casting).
ZNCF: Dict[int, Dict[str, Any]] = {
    32: dict(C2=71, C3=86, TD=12, TK=16, TL=12, TM=50, US=45, mass=150),
    40: dict(C2=87, C3=105, TD=16, TK=20, TL=16, TM=63, US=54, mass=285),
    50: dict(C2=99, C3=117, TD=16, TK=24, TL=16, TM=75, US=64, mass=473),
    63: dict(C2=116, C3=136, TD=20, TK=24, TL=20, TM=90, US=75, mass=687),
    80: dict(C2=136, C3=156, TD=20, TK=28, TL=20, TM=110, US=93, mass=1296),
    100: dict(C2=164, C3=189, TD=25, TK=38, TL=25, TM=132, US=110, mass=2254),
    125: dict(C2=192, C3=217, TD=25, TK=50, TL=25, TM=160, US=131, mass=3484),
}  # fmt: skip

# Trunnion support LNZG (pair): CR bore (D11), DA counterbore (H13), FK bore
# axis height above the bearing face, FN length, FS, H1 base height, HB
# hole (H13), KE counterbore depth, NH, TH hole spacing, UL overall width;
# keyed by trunnion pin d; mass g (one support).
LNZG: Dict[int, Dict[str, Any]] = {
    12: dict(CR=12, DA=11, FK=15, FN=30, FS=10.5, H1=15, HB=6.6, KE=6.8, NH=18, TH=32, UL=46, mass=83),
    16: dict(CR=16, DA=15, FK=18, FN=36, FS=12, H1=18, HB=9, KE=9, NH=21, TH=36, UL=55, mass=129),
    20: dict(CR=20, DA=18, FK=20, FN=40, FS=13, H1=20, HB=11, KE=11, NH=23, TH=42, UL=65, mass=178),
    25: dict(CR=25, DA=20, FK=25, FN=50, FS=16, H1=24.5, HB=14, KE=13, NH=28.5, TH=50, UL=75, mass=306),
}  # fmt: skip

# --------------------------------------------------------------------------- #
# Rod-end attachments
# --------------------------------------------------------------------------- #
# ISO 8140:2018 rod clevis: AV min thread engagement, CK pin (H9), CE thread
# face to pin centre, CL outer width, CM slot (+0.15 .. +0.6), LE min slot
# depth from pin, ER max end radius.
ISO8140: Dict[str, Dict[str, float]] = {
    "M4": dict(AV=8, CK=4, CE=16, CL=8, CM=4, LE=8, ER=6.5),
    "M6": dict(AV=12, CK=6, CE=24, CL=12, CM=6, LE=12, ER=9.5),
    "M8": dict(AV=16, CK=8, CE=32, CL=16, CM=8, LE=16, ER=13),
    "M10x1.25": dict(AV=20, CK=10, CE=40, CL=20, CM=10, LE=20, ER=16),
    "M12x1.25": dict(AV=22, CK=12, CE=48, CL=24, CM=12, LE=24, ER=19),
    "M16x1.5": dict(AV=28, CK=16, CE=64, CL=32, CM=16, LE=32, ER=25),
    "M20x1.5": dict(AV=33, CK=20, CE=80, CL=40, CM=20, LE=40, ER=32),
    "M27x2": dict(AV=51, CK=30, CE=110, CL=55, CM=30, LE=54, ER=45),
}  # fmt: skip

# ISO 8139:1991 rod end spherical eye: CN bore (H9), EN width (h12), CE
# thread face to eye centre, ER max eye radius, LE min, AX min thread depth.
ISO8139: Dict[str, Dict[str, float]] = {
    "M4": dict(CN=5, EN=8, CE=27, ER=10, LE=9, AX=10),
    "M6": dict(CN=6, EN=9, CE=30, ER=11, LE=10, AX=12),
    "M8": dict(CN=8, EN=12, CE=36, ER=13, LE=12, AX=16),
    "M10x1.25": dict(CN=10, EN=14, CE=43, ER=15, LE=14, AX=20),
    "M12x1.25": dict(CN=12, EN=16, CE=50, ER=17, LE=16, AX=22),
    "M16x1.5": dict(CN=16, EN=21, CE=64, ER=22, LE=21, AX=28),
    "M20x1.5": dict(CN=20, EN=25, CE=77, ER=26, LE=25, AX=33),
    "M27x2": dict(CN=30, EN=37, CE=110, ER=36, LE=35, AX=51),
}  # fmt: skip
ISO8139_TILT_DEG = 4.0

# --------------------------------------------------------------------------- #
# ISO 6432 round cylinders (Festo DSNU-8 ... 25 datasheet)
# --------------------------------------------------------------------------- #
# AM rod thread length, B nose spigot (h8), BE nose thread, BF nose thread
# length, CD rear eye bore (H9), D end-cap diameter, D4 barrel OD, EE port,
# EW rear eye width, KK rod thread, KV mounting-nut A/F, KW nut height, MM
# rod, L rear eye length behind the cap, L2 cap-to-cap length, PL port
# centre from end face, WF nose face to rod end, XC eye centre to rod end,
# ZJ rear face to rod end, SW rod flats (beta1, None = round).
DSNU: Dict[int, Dict[str, Any]] = {
    8: dict(AM=12, B=12, BE="M12x1.25", BF=12, CD=4, D=16, D4=9.3, EE="M5", EW=8,
            KK="M4", KV=19, KW=6, MM=4, L=6, L2=46, PL=6, WF=16, XC=64, ZJ=62, SW=None),
    10: dict(AM=12, B=12, BE="M12x1.25", BF=12, CD=4, D=16, D4=11.3, EE="M5", EW=8,
             KK="M4", KV=19, KW=6, MM=4, L=6, L2=46, PL=6, WF=16, XC=64, ZJ=62, SW=None),
    12: dict(AM=16, B=16, BE="M16x1.5", BF=17, CD=6, D=20, D4=13.3, EE="M5", EW=12,
             KK="M6", KV=24, KW=8, MM=6, L=9, L2=50, PL=6, WF=22, XC=75, ZJ=72, SW=5),
    16: dict(AM=16, B=16, BE="M16x1.5", BF=17, CD=6, D=20, D4=17.3, EE="M5", EW=12,
             KK="M6", KV=24, KW=8, MM=6, L=9, L2=56, PL=6, WF=22, XC=82, ZJ=78, SW=5),
    20: dict(AM=20, B=22, BE="M22x1.5", BF=20, CD=8, D=30, D4=21.3, EE="G1/8", EW=16,
             KK="M8", KV=32, KW=11, MM=8, L=12, L2=68, PL=8.2, WF=24, XC=95, ZJ=92, SW=7),
    25: dict(AM=22, B=22, BE="M22x1.5", BF=22, CD=8, D=30, D4=26.5, EE="G1/8", EW=16,
             KK="M10x1.25", KV=32, KW=11, MM=10, L=12, L2=69.5, PL=8.2, WF=28, XC=104,
             ZJ=97.5, SW=9),
}  # fmt: skip

# --------------------------------------------------------------------------- #
# ISO 21287 compact cylinders (Festo ADN basic version, female rod thread)
# --------------------------------------------------------------------------- #
# E body square (+0.3), ZA body length at zero stroke, WH rod protrusion
# (ZB - ZA), MM rod, RT mounting thread at TG (through, tapped both ends),
# BG min thread depth, EE port, PL port centre from end face, KF female rod
# thread, AF min depth; KK / A male rod thread variant and its length.
ADN: Dict[int, Dict[str, Any]] = {
    20: dict(E=35.5, ZA=37, WH=5.5, MM=10, RT="M5", TG=22, BG=19.5, EE="M5", PL=6,
             KF="M6", AF=14, KK="M8", A=16),
    25: dict(E=39.5, ZA=39, WH=5.5, MM=10, RT="M5", TG=26, BG=19.5, EE="M5", PL=6,
             KF="M6", AF=14, KK="M8", A=16),
    32: dict(E=47, ZA=44, WH=6, MM=12, RT="M6", TG=32.5, BG=26, EE="G1/8", PL=6,
             KF="M8", AF=16, KK="M10x1.25", A=19),
    40: dict(E=54.5, ZA=45, WH=6.1, MM=12, RT="M6", TG=38, BG=26, EE="G1/8", PL=6,
             KF="M8", AF=16, KK="M10x1.25", A=19),
    50: dict(E=65.5, ZA=45, WH=7.7, MM=16, RT="M8", TG=46.5, BG=27, EE="G1/8", PL=8.2,
             KF="M10", AF=20, KK="M12x1.25", A=22),
    63: dict(E=75.5, ZA=49, WH=7.5, MM=16, RT="M8", TG=56.5, BG=27, EE="G1/8", PL=8.2,
             KF="M10", AF=20, KK="M12x1.25", A=22),
    80: dict(E=95.5, ZA=54, WH=8.9, MM=20, RT="M10", TG=72, BG=17, EE="G1/8", PL=10.5,
             KF="M12", AF=20, KK="M16x1.5", A=28),
    100: dict(E=113.5, ZA=67, WH=9, MM=20, RT="M10", TG=89, BG=21.5, EE="G1/8", PL=10.5,
              KF="M12", AF=20, KK="M16x1.5", A=28),
}  # fmt: skip

# SMC CJ2 basic (B): A rod end to nose face, B rod-nut A/F (=body flats),
# C barrel OD, D rod, F nose thread length, H rod end to body, MM rod
# thread, ND nose spigot (h8), NN nose thread, S body length, Z overall.
CJ2: Dict[int, Dict[str, Any]] = {
    6: dict(A=15, B=12, C=14, D=3, F=8, H=28, MM="M3", ND=6, NN="M6", S=51.5, Z=79.5),
    10: dict(A=15, B=12, C=14, D=4, F=8, H=28, MM="M4", ND=8, NN="M8x1", S=46, Z=74),
    16: dict(A=15, B=18.3, C=20, D=5, F=8, H=28, MM="M5", ND=10, NN="M10x1", S=47, Z=75),
}  # fmt: skip

# --------------------------------------------------------------------------- #
# Push-in fittings (SMC KQ2 tables, sealant R thread)
# --------------------------------------------------------------------------- #
# KQ2H male connector: (tube OD, R size) -> H hex A/F, D body, L overall,
# A height above the port face installed, M tube insertion depth, min port.
KQ2H: Dict[tuple, Dict[str, float]] = {
    (4, "1/8"): dict(H=10, D=7.7, L=14.3, A=11.2, M=13.3, port=3),
    (4, "1/4"): dict(H=14, D=7.7, L=16.7, A=12, M=13.3, port=3),
    (6, "1/8"): dict(H=10, D=9.7, L=18.4, A=15.3, M=13.3, port=4.5),
    (6, "1/4"): dict(H=14, D=9.7, L=16.7, A=12, M=13.3, port=4.5),
    (6, "3/8"): dict(H=17, D=9.7, L=18.1, A=13, M=13.3, port=4.5),
    (8, "1/8"): dict(H=14, D=13, L=22.5, A=19.4, M=14.2, port=6),
    (8, "1/4"): dict(H=14, D=13, L=22, A=17.3, M=14.2, port=6),
    (8, "3/8"): dict(H=17, D=13, L=18.1, A=13, M=14.2, port=6),
    (10, "1/8"): dict(H=17, D=15.6, L=23.8, A=20.7, M=15.6, port=6),
    (10, "1/4"): dict(H=17, D=15.6, L=27.3, A=22.6, M=15.6, port=7.5),
    (10, "3/8"): dict(H=17, D=15.6, L=23.5, A=18.4, M=15.6, port=7.5),
    (10, "1/2"): dict(H=22, D=15.6, L=22.3, A=15.9, M=15.6, port=7.5),
    (12, "1/4"): dict(H=19, D=18.2, L=28.7, A=24, M=17, port=9),
    (12, "3/8"): dict(H=19, D=18.2, L=25.9, A=20.8, M=17, port=9),
    (12, "1/2"): dict(H=22, D=18.2, L=22.3, A=15.9, M=17, port=9),
}  # fmt: skip

# KQ2L male elbow: H, D1 tube-side body, D2 thread-side body, L1 thread
# axis to tube-port face, L2 port face to tube axis, A installed height, M.
KQ2L: Dict[tuple, Dict[str, float]] = {
    (4, "1/8"): dict(H=10, D1=8.2, D2=10, L1=14.8, L2=16.2, A=17.2, M=13.3, port=3),
    (4, "1/4"): dict(H=14, D1=8.2, D2=10, L1=14.8, L2=21.7, A=21.1, M=13.3, port=3),
    (6, "1/8"): dict(H=10, D1=10.4, D2=10, L1=15.5, L2=17.3, A=19.4, M=13.3, port=4.5),
    (6, "1/4"): dict(H=14, D1=10.4, D2=10, L1=15.5, L2=22.8, A=23.3, M=13.3, port=4.5),
    (6, "3/8"): dict(H=17, D1=10.4, D2=10, L1=15.5, L2=24.1, A=24.2, M=13.3, port=4.5),
    (8, "1/8"): dict(H=10, D1=13.2, D2=10, L1=16.4, L2=18.7, A=22.2, M=14.2, port=4.5),
    (8, "1/4"): dict(H=14, D1=13.2, D2=12, L1=17.2, L2=25.4, A=27.3, M=14.2, port=6),
    (8, "3/8"): dict(H=17, D1=13.2, D2=12, L1=17.2, L2=25.5, A=27.0, M=14.2, port=6),
    (10, "1/8"): dict(H=12, D1=15.9, D2=12, L1=18.6, L2=23.6, A=28.4, M=15.6, port=6),
    (10, "1/4"): dict(H=17, D1=15.9, D2=17, L1=19.3, L2=28.7, A=31.9, M=15.6, port=7.5),
    (10, "3/8"): dict(H=17, D1=15.9, D2=17, L1=19.3, L2=29.6, A=32.4, M=15.6, port=7.5),
    (10, "1/2"): dict(H=22, D1=15.9, D2=17, L1=19.3, L2=33.6, A=35.1, M=15.6, port=7.5),
    (12, "1/4"): dict(H=17, D1=18.5, D2=17, L1=21.5, L2=30.0, A=34.5, M=17, port=9),
    (12, "3/8"): dict(H=17, D1=18.5, D2=17, L1=21.5, L2=30.9, A=35.0, M=17, port=9),
    (12, "1/2"): dict(H=22, D1=18.5, D2=17, L1=21.5, L2=34.9, A=37.7, M=17, port=9),
}  # fmt: skip

# KQ2T union tee: D body, L1 centre to run-port face, L2 centre to branch
# port face, M insertion depth, Q, O / N mounting hole, port.
KQ2T: Dict[int, Dict[str, float]] = {
    4: dict(D=8.2, L1=15.3, L2=19.4, M=13.3, Q=5.7, O=6, N=3.2, port=3),
    6: dict(D=10.4, L1=16.3, L2=21.5, M=13.3, Q=6.8, O=6, N=3.2, port=4.5),
    8: dict(D=13.2, L1=18.2, L2=24.8, M=14.2, Q=8.4, O=8, N=4.2, port=6),
    10: dict(D=15.9, L1=20.6, L2=28.6, M=15.6, Q=9.6, O=8, N=4.2, port=7.5),
    12: dict(D=18.5, L1=23, L2=32.3, M=17, Q=10.7, O=8, N=4.2, port=9),
}  # fmt: skip

# KQ2E bulkhead union: T body thread, H nut A/F, L overall, mounting hole,
# M, max panel thickness, port.
KQ2E: Dict[int, Dict[str, Any]] = {
    4: dict(T="M12x1", H=14, L=27.3, hole=13, M=13.3, panel=11, port=3),
    6: dict(T="M14x1", H=17, L=27.3, hole=15, M=13.3, panel=11, port=4.5),
    8: dict(T="M16x1", H=19, L=29.1, hole=17, M=14.2, panel=11, port=6),
    10: dict(T="M20x1", H=24, L=31.9, hole=21, M=15.6, panel=11, port=7.5),
    12: dict(T="M22x1", H=27, L=34.7, hole=23, M=17, panel=11, port=9),
}  # fmt: skip

# --------------------------------------------------------------------------- #
# Tubing
# --------------------------------------------------------------------------- #
# (material, OD) -> ID, min bending radius (mm), vendor model.
TUBING: Dict[tuple, Dict[str, Any]] = {
    ("PU", 4): dict(ID=2.5, min_bend=10, model="TU0425"),
    ("PU", 6): dict(ID=4.0, min_bend=15, model="TU0604"),
    ("PU", 8): dict(ID=5.0, min_bend=20, model="TU0805"),
    ("PU", 10): dict(ID=6.5, min_bend=27, model="TU1065"),
    ("PU", 12): dict(ID=8.0, min_bend=35, model="TU1208"),
    ("PA", 4): dict(ID=2.5, min_bend=13, model="T0425"),
    ("PA", 6): dict(ID=4.0, min_bend=24, model="T0604"),
    ("PA", 8): dict(ID=6.0, min_bend=48, model="T0806"),
    ("PA", 10): dict(ID=7.5, min_bend=60, model="T1075"),
    ("PA", 12): dict(ID=9.0, min_bend=75, model="T1209"),
}  # fmt: skip
TUBE_ODS = (4, 6, 8, 10, 12)

# --------------------------------------------------------------------------- #
# ISO 5599-1 valve interface sizes 1-3 (1989 Table 1)
# --------------------------------------------------------------------------- #
# L1 min half-length, LT interface length, W min width, X, Y min station
# pitch, T bolt, orifice area mm2; port = sub-base side port thread.
ISO5599: Dict[int, Dict[str, Any]] = {
    1: dict(L1=32.5, LT=65, W=38, X=16.5, Y=43, T="M5", area=79, port="G1/4"),
    2: dict(L1=40.5, LT=81, W=50, X=22, Y=56, T="M6", area=143, port="G3/8"),
    3: dict(L1=53, LT=106, W=64, X=29, Y=71, T="M8", area=269, port="G1/2"),
}  # fmt: skip

# --------------------------------------------------------------------------- #
# Modular FRL (SMC AC series)
# --------------------------------------------------------------------------- #
# P1 ports, P2 gauge port, A overall (F.R.L.), B below port axis, C above
# port axis, F module width, G maintenance clearance, J gauge axis offset,
# mass kg (F.R.L. unit).
AC_FRL: Dict[str, Dict[str, Any]] = {
    "AC20": dict(P1=("1/8", "1/4"), P2="1/8", A=126, B=123, C=36, F=41.5, G=60, J=28.5, mass=0.73),
    "AC30": dict(P1=("1/4", "3/8"), P2="1/8", A=167, B=153, C=38, F=55, G=80, J=29.5, mass=1.00),
    "AC40": dict(P1=("1/4", "3/8", "1/2"), P2="1/4", A=220, B=187, C=40, F=72.5, G=110, J=34, mass=1.74),
}  # fmt: skip


# SMC CJ2 expressed in the round-cylinder (DSNU) columns. From the CJ2 table:
# B -> nose spigot ND, BE -> NN, BF -> F, D / D4 -> C (rolled stainless
# tube, caps of the same OD), MM -> D, KK -> MM, L2 -> S + F, WF -> H - F,
# ZJ -> Z, EE M5. Estimated: rod thread length AM = min(A, WF - 3), port
# centre PL = 5 (GB), mounting nut A/F KV = B and height KW = NN / 2; no
# rear eye on the basic (B) style.
def _cj2_round(b: int) -> Dict[str, Any]:
    c = CJ2[b]
    wf = c["H"] - c["F"]
    nn = c["NN"]
    nn_d = float(nn[1:].split("x")[0])
    return dict(AM=min(c["A"], wf - 3), B=c["ND"], BE=nn, BF=c["F"], CD=None, D=c["C"], D4=c["C"],
                EE="M5", EW=None, KK=c["MM"], KV=c["B"], KW=round(nn_d / 2, 1), MM=c["D"], L=None,
                L2=c["S"] + c["F"], PL=5, WF=wf, XC=None, ZJ=c["Z"], SW=None)  # fmt: skip


CJ2_ROUND: Dict[int, Dict[str, Any]] = {b: _cj2_round(b) for b in CJ2}
ROUND_SERIES: Dict[str, Dict[int, Dict[str, Any]]] = {
    "ISO 6432": DSNU,
    "SMC CJ2": CJ2_ROUND,
}


# --------------------------------------------------------------------------- #
# Festo VUVG in-line valves (2017/02 catalogue, dimensions per size)
# --------------------------------------------------------------------------- #
# B1 width, H body height (H1; size 18: H2), H1 overall height, L1 overall
# length (both operator heads), L7 body length (size 18: L6), p135 pitch of
# ports 3 / 1 / 5 underneath (L9; size 18: L12), p24 distance of ports 2 /
# 4 on top (L10), D2 through-hole for screwing valves together, Lh their
# distance (L4; size 18: L7), Hh their centre below the top (H2; size 18:
# H3), pilot port 12/14 thread, ports: order-code port -> thread or push-in
# tube OD, mass_g product weight of the double-solenoid B52 valve, pitch =
# VABM grid. Ports 1 / 3 / 5 thread underneath = the size's thread.
VUVG: Dict[int, Dict[str, Any]] = {
    10: dict(B1=10.2, H=32.5, H1=32.5, L1=86.5, L7=47.0, p135=11.0, p24=12.0,
             D2=3.2, Lh=27.0, Hh=3.6, pilot="M3", base="M5", mass_g=55, pitch=10.5,
             ports={"M5": "M5", "M7": "M7x1", "Q4": 4, "Q6": 6, "Q4H": 4, "Q6H": 6}),
    14: dict(B1=14.4, H=34.8, H1=34.8, L1=107.0, L7=66.5, p135=14.9, p24=18.0,
             D2=3.2, Lh=37.0, Hh=5.8, pilot="M5", base="G1/8", mass_g=89, pitch=16.0,
             ports={"G18": "G1/8", "Q4": 4, "Q6": 6, "Q8": 8}),
    18: dict(B1=18.3, H=37.8, H1=43.1, L1=129.4, L7=86.0, p135=21.1, p24=23.8,
             D2=4.2, Lh=52.0, Hh=6.4, pilot="M5", base="G1/4", mass_g=164, pitch=19.0,
             ports={"G14": "G1/4", "Q6": 6, "Q8": 8, "Q10": 10}),
}  # fmt: skip

# VABM-L1-..S manifold rail for in-line valves (individual wiring):
# pitch (grid), L1 = a + pitch * n, holes L2 = L1 - dl at L3 from each end,
# W rail width, H rail height, end ports 1 / 3 / 5 thread, their distances
# from the rear edge (B4, B3, B2; size 18: B6, B5, B4) and axis height H3,
# hole D, mass = m0 + dm (n - 2) g (size 18: the catalogue repeats the
# size 14 weights, so no mass is given), positions 2 .. 16.
VABM_S: Dict[int, Dict[str, Any]] = {
    10: dict(pitch=10.5, a=19.5, dl=10.0, L3=5.0, W=52.1, H=16.8, port="G1/8",
             port_y=(8.0, 24.5, 41.0), port_z=9.8, D=4.5, m0=63, dm=15),
    14: dict(pitch=16.0, a=18.0, dl=10.0, L3=5.0, W=72.9, H=20.0, port="G1/4",
             port_y=(16.4, 36.5, 56.6), port_z=10.6, D=4.5, m0=118, dm=41),
    18: dict(pitch=19.0, a=23.0, dl=12.0, L3=6.0, W=95.6, H=29.0, port="G3/8",
             port_y=(18.8, 47.8, 76.8), port_z=11.5, D=4.5, m0=None, dm=None),
}  # fmt: skip
VABM_POSITIONS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16)

# VTUG valve terminal with I-Port interface, outlet on top (VABM-L1-..G /
# ..HW rails): grid, L1 = L0 + (n - 1) grid (L1 - L3 of the table), L5
# left end to the first valve position, B1 overall depth, B2 rail depth, H1
# overall height, ports 1 / 3 / 5 thread on the supply plate, ports 2 / 4
# thread / push-in, 12/14 pilot; ports 1 / 3 / 5 from the rear edge (B6,
# B5, B4), positions 4 .. 24.
VTUG: Dict[int, Dict[str, Any]] = {
    10: dict(pitch=10.5, L0=71.5, L5=57.3, B1=91.5, B2=54.0, H1=102.3, port="G1/8",
             port24="M5", port_y=(9.8, 25.6, 41.5)),
    14: dict(pitch=16.0, L0=80.0, L5=60.6, B1=110.0, B2=70.0, H1=113.1, port="G1/4",
             port24="G1/8", port_y=(16.0, 36.5, 56.5)),
    18: dict(pitch=19.0, L0=82.5, L5=63.5, B1=131.0, B2=90.5, H1=121.5, port="G3/8",
             port24="G1/4", port_y=(21.5, 47.5, 72.3)),
}  # fmt: skip
VTUG_POSITIONS = (4, 5, 6, 7, 8, 9, 10, 12, 16, 20, 24)

# VAEM-L1-S electrical interfaces of the VTUG: B1 depth, L1 length along
# the terminal, H1 height above the rail.
VAEM: Dict[str, Dict[str, Any]] = {
    "multipin": dict(type="VAEM-L1-S-M1", code="M1", B1=90.5, L1=41.9, H1=18.9),
    "multipin flat cable": dict(type="VAEM-L1-S-M3", code="M3", B1=90.5, L1=41.9, H1=32.7),
    "IO-Link": dict(type="VAEM-L1-S-{n}-PT", code="PT", B1=91.0, L1=42.5, H1=25.0),
}  # fmt: skip

# MPA-L sub-base grid, sub-base length (across), QS sizes of ports 2 / 4;
# valve height 55 (catalogue "overall length 107 mm, height 55 mm"); left
# end plate VMPAL-EPL-AP 43.1 wide x 107.5 long x 50.2 high; max. 32
# positions.
MPAL: Dict[int, Dict[str, Any]] = {
    10: dict(grid=10.7, L=107.3, qs=(4, 6), part="VMPAL-AP-10"),
    14: dict(grid=14.9, L=107.3, qs=(6, 8), part="VMPAL-AP-14"),
    20: dict(grid=21.2, L=107.3, qs=(8, 10, 12), part="VMPAL-AP-20"),
}  # fmt: skip
MPAL_COMMON = dict(H=55.0, EPL_W=43.1, EPL_L=107.5, EPL_H=50.2, max_positions=32)

# SMC SY base-mounted bar-stock manifold type 41: pitch, L1 = a + pitch n,
# L2 = L1 - dl, x0 first station from the end, base depth D and height H,
# A / B port heights, P / EA / EB end-port thread, P from the edge yP and
# EA / EB +- dP from P, valve length (double solenoid) and height above the
# base (grommet), A / B port options, weight W = w1 n + w0 g.
SY: Dict[int, Dict[str, Any]] = {
    3000: dict(pitch=10.5, a=17.5, dl=8.0, x0=14.0, D=53.7, H=28.5, zA=20.7, zB=6.5,
               port="Rc1/8", yP=30.5, dP=15.5, valve_L=97.3, valve_H=29.0,
               ab={"M5": "M5", "C4": 4, "C6": 6}, w1=30, w0=50),
    5000: dict(pitch=16.0, a=20.5, dl=10.5, x0=18.5, D=66.8, H=33.0, zA=23.5, zB=7.5,
               port="Rc1/4", yP=37.8, dP=20.0, valve_L=119.8, valve_H=30.4,
               ab={"01": "Rc1/8", "C6": 6, "C8": 8}, w1=61, w0=101),
}  # fmt: skip

# SMC MGPM (slide bearing), stroke <= 50 mm: A overall (plate face to the
# guide-rod ends, A - B = E guide-rod projection), B plate face to body rear, DA rod, DB guide rod, FA plate thickness, G body thickness,
# H body width, T plate width, S plate thickness across, U guide-rod
# distance, P port, MM / ML body mounting thread / depth on VA x VB, NN
# plate thread on R x Q, port.
MGP: Dict[int, Dict[str, Any]] = {
    12: dict(A=42, B=42, DA=6, DB=8, FA=8, G=26, H=58, T=56, S=22, U=41, Q=14, R=48,
             VA=50, VB=37, MM="M4", ML=10, NN="M4", P="M5"),
    16: dict(A=46, B=46, DA=8, DB=10, FA=8, G=30, H=64, T=62, S=25, U=46, Q=16, R=54,
             VA=56, VB=38, MM="M5", ML=12, NN="M5", P="M5"),
    20: dict(A=53, B=53, DA=10, DB=12, FA=10, G=36, H=83, T=81, S=30, U=54, Q=18, R=70,
             VA=72, VB=44, MM="M5", ML=13, NN="M5", P="Rc1/8"),
    25: dict(A=53.5, B=53.5, DA=12, DB=16, FA=10, G=42, H=93, T=91, S=38, U=64, Q=26, R=78,
             VA=82, VB=50, MM="M6", ML=15, NN="M6", P="Rc1/8"),
    32: dict(A=97, B=59.5, DA=16, DB=20, FA=12, G=48, H=112, T=110, S=44, U=78, Q=30, R=96,
             VA=98, VB=63, MM="M8", ML=20, NN="M8", P="Rc1/8"),
    40: dict(A=97, B=66, DA=16, DB=20, FA=12, G=54, H=120, T=118, S=44, U=86, Q=30, R=104,
             VA=106, VB=72, MM="M8", ML=20, NN="M8", P="Rc1/8"),
    50: dict(A=106.5, B=72, DA=20, DB=25, FA=16, G=64, H=148, T=146, S=60, U=110, Q=40, R=130,
             VA=130, VB=92, MM="M10", ML=22, NN="M10", P="Rc1/4"),
    63: dict(A=106.5, B=77, DA=20, DB=25, FA=16, G=78, H=162, T=158, S=70, U=124, Q=50, R=130,
             VA=142, VB=110, MM="M10", ML=22, NN="M10", P="Rc1/4"),
    80: dict(A=115, B=96.5, DA=25, DB=30, FA=22, G=91.5, H=202, T=198, S=75, U=156, Q=52,
             R=174, VA=180, VB=140, MM="M12", ML=25, NN="M12", P="Rc3/8"),
    100: dict(A=137, B=116, DA=30, DB=36, FA=25, G=111.5, H=240, T=236, S=90, U=188, Q=64,
              R=210, VA=210, VB=166, MM="M14", ML=31, NN="M14", P="Rc3/8"),
}  # fmt: skip
MGP_STROKES = (10, 20, 25, 30, 40, 50)

# Festo DFM (plain bearing GF): B1 plate width, B2 housing width, H1 plate
# height, H2 housing height, L20 housing length at zero stroke (L2 -
# stroke), L4 plate thickness, L7 guide-rod projection behind the housing
# for strokes < 40 / >= 40, D7 guide rod (GF), B12 guide-rod distance, EE.
DFM: Dict[int, Dict[str, Any]] = {
    12: dict(B1=60, B2=58, H1=28, H2=26, L20=36, L4=13, L7=(0, 6), D7=10, B12=41, EE="M5"),
    16: dict(B1=67, B2=65, H1=32, H2=30, L20=38, L4=12, L7=(0, 17), D7=12, B12=46, EE="M5"),
    20: dict(B1=83, B2=81, H1=36, H2=34, L20=41, L4=14, L7=(0, 26), D7=14, B12=58, EE="M5"),
    25: dict(B1=95, B2=93, H1=44, H2=42, L20=45.6, L4=14, L7=(13.4, 23.4), D7=16, B12=68,
             EE="G1/8"),
}  # fmt: skip
DFM_STROKES = (10, 20, 25, 30, 40, 50, 80, 100)

# ISO 6432 foot HBN (one foot): AB hole, AH axis height, AO, AT thickness,
# AU foot length, R1 upright radius, TR hole spacing, US width; mass g
# (HBN-..x1); key = bore.
HBN: Dict[int, Dict[str, Any]] = {
    8: dict(AB=4.5, AH=16, AO=5, AT=3, AU=11, R1=10, TR=25, US=35, mass=22, sku="HBN-8/10x1"),
    10: dict(AB=4.5, AH=16, AO=5, AT=3, AU=11, R1=10, TR=25, US=35, mass=22, sku="HBN-8/10x1"),
    12: dict(AB=5.5, AH=20, AO=6, AT=4, AU=14, R1=13, TR=32, US=42, mass=43, sku="HBN-12/16x1"),
    16: dict(AB=5.5, AH=20, AO=6, AT=4, AU=14, R1=13, TR=32, US=42, mass=43, sku="HBN-12/16x1"),
    20: dict(AB=6.6, AH=25, AO=8, AT=5, AU=17, R1=20, TR=40, US=54, mass=95, sku="HBN-20/25x1"),
    25: dict(AB=6.6, AH=25, AO=8, AT=5, AU=17, R1=20, TR=40, US=54, mass=95, sku="HBN-20/25x1"),
}  # fmt: skip

# ISO 6432 flange FBN: AB hole, AT thickness, TF hole spacing, UF length,
# UR width; mass g.
FBN: Dict[int, Dict[str, Any]] = {
    8: dict(AB=4.5, AT=3, TF=30, UF=40, UR=25, mass=12, sku="FBN-8/10"),
    10: dict(AB=4.5, AT=3, TF=30, UF=40, UR=25, mass=12, sku="FBN-8/10"),
    12: dict(AB=5.5, AT=4, TF=40, UF=53, UR=30, mass=26, sku="FBN-12/16"),
    16: dict(AB=5.5, AT=4, TF=40, UF=53, UR=30, mass=26, sku="FBN-12/16"),
    20: dict(AB=6.6, AT=5, TF=50, UF=66, UR=40, mass=52, sku="FBN-20/25"),
    25: dict(AB=6.6, AT=5, TF=50, UF=66, UR=40, mass=52, sku="FBN-20/25"),
}  # fmt: skip

# Clevis foot LBN (for the ISO 6432 rear eye and the ISO 21287 / 15552
# swivel eye): CM slot, EK pin, FL pivot height, GL, HB hole, LE, MR, RG
# hole spacing, UX width; key = pin diameter; mass g.
LBN: Dict[int, Dict[str, Any]] = {
    4: dict(CM=8.1, EK=4, FL=24, GL=13.8, HB=4.5, LE=21.5, MR=5, RG=12.5, UX=20, mass=20, sku="LBN-8/10"),
    6: dict(CM=12.1, EK=6, FL=27, GL=13, HB=5.5, LE=24, MR=7, RG=15, UX=25, mass=40, sku="LBN-12/16"),
    8: dict(CM=16.1, EK=8, FL=30, GL=16, HB=6.6, LE=26, MR=10, RG=20, UX=32, mass=84, sku="LBN-20/25"),
    10: dict(CM=16.1, EK=10, FL=35, GL=18.5, HB=6.6, LE=31, MR=11, RG=24, UX=35, mass=110, sku="LBN-32"),
    12: dict(CM=18.1, EK=12, FL=40, GL=24.5, HB=9, LE=35, MR=13, RG=30, UX=45, mass=191, sku="LBN-40"),
    16: dict(CM=21.1, EK=16, FL=45, GL=28, HB=9, LE=39, MR=14, RG=34, UX=50, mass=300, sku="LBN-50/63"),
}  # fmt: skip

# ISO 21287 foot HNA: AB, AH, AO, AT, AU, TR, US; mass g (HNA-.. is
# delivered as a pair of feet with screws).
HNA: Dict[int, Dict[str, Any]] = {
    20: dict(AB=7, AH=27, AO=6.25, AT=4, AU=16, TR=22, US=34.5, mass=84),
    25: dict(AB=7, AH=29, AO=6.25, AT=4, AU=16, TR=26, US=38.5, mass=90),
    32: dict(AB=7, AH=33.5, AO=7, AT=4, AU=16, TR=32, US=46, mass=123),
    40: dict(AB=10, AH=38, AO=9, AT=4, AU=18, TR=36, US=54, mass=157),
    50: dict(AB=10, AH=45, AO=8, AT=5, AU=21, TR=45, US=64, mass=278),
    63: dict(AB=10, AH=50, AO=8, AT=5, AU=21, TR=50, US=75, mass=328),
    80: dict(AB=12, AH=63, AO=10.5, AT=6, AU=26, TR=63, US=93, mass=634),
    100: dict(AB=14.5, AH=74, AO=12.5, AT=6, AU=27, TR=75, US=110, mass=814),
}  # fmt: skip

# ISO 21287 flange FNC (ADN catalogue): E, FB, MF, R, TF, UF; mass g.
FNC_ADN: Dict[int, Dict[str, Any]] = {
    20: dict(E=36, FB=6.6, MF=8, R=22, TF=55, UF=70, mass=141),
    25: dict(E=40, FB=6.6, MF=8, R=26, TF=60, UF=76, mass=165),
    32: dict(E=45, FB=7, MF=10, R=32, TF=64, UF=80, mass=221),
    40: dict(E=54, FB=9, MF=10, R=36, TF=72, UF=90, mass=291),
    50: dict(E=65, FB=9, MF=12, R=45, TF=90, UF=110, mass=536),
    63: dict(E=75, FB=9, MF=12, R=50, TF=100, UF=120, mass=679),
    80: dict(E=93, FB=12, MF=16, R=63, TF=126, UF=150, mass=1495),
    100: dict(E=110, FB=14, MF=16, R=75, TF=150, UF=175, mass=2041),
}  # fmt: skip

# ISO 21287 swivel flange SNCL (single eye, ADN catalogue): CD pin bore,
# E square, EW eye width, FL face to pin, L, MR eye radius; mass g.
SNCL_ADN: Dict[int, Dict[str, Any]] = {
    20: dict(CD=8, E=34.5, EW=16, FL=20, L=14, MR=8, mass=38),
    25: dict(CD=8, E=38.5, EW=16, FL=20, L=14, MR=8, mass=41),
    32: dict(CD=10, E=45, EW=26, FL=22, L=13, MR=10, mass=71),
    40: dict(CD=12, E=54, EW=28, FL=25, L=16, MR=12, mass=95),
    50: dict(CD=12, E=64, EW=32, FL=27, L=16, MR=12, mass=158),
    63: dict(CD=16, E=75, EW=40, FL=32, L=21, MR=16, mass=225),
    80: dict(CD=16, E=93, EW=50, FL=36, L=22, MR=16, mass=436),
    100: dict(CD=20, E=110, EW=60, FL=41, L=27, MR=20, mass=606),
}  # fmt: skip
