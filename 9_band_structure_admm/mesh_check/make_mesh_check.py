#!/usr/bin/env python3
"""Inputs of the mesh-point check: RI-RS HF + ADMM band structure at the SCF k points vs SCF eigenvalues.
Si2 (displaced atom, so few symmetries), HSE06 or PBE0, DZVP-MOLOPT-SR-GTH, AUX_FIT SZV-MOLOPT-SR-GTH,
Monkhorst-Pack 3x3x3. Every run writes the SCF eigenvalues (MO_KP) and the band structure at the SCF k points
(KPOINT_SET with all 27 Monkhorst-Pack points as special points, NPOINTS 1).
Usage: make_mesh_check.py <outdir>"""
import os, sys, itertools

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

def kmesh_points(n):
    # Monkhorst-Pack n x n x n, time-reversal reduced as CP2K does for the SCF list is not needed:
    # all n^3 points go into the band path; the comparison uses those in the .mokp list
    pts = [((2 * i - n - 1) / (2 * n)) for i in range(1, n + 1)]
    return list(itertools.product(pts, pts, pts))

ADMM = {
    "noadmm": None,
    "admm2": ("NONE", "BASIS_PROJECTION", "NONE"),
    "admmq": ("NONE", "CHARGE_CONSTRAINED_PROJECTION", "NONE"),
    "admmp": ("NONE", "BASIS_PROJECTION", "MERLOT"),
    "admms": ("NONE", "CHARGE_CONSTRAINED_PROJECTION", "MERLOT"),
}
ADMM_METHOD = {"admm2": "ADMM2", "admmq": "ADMMQ", "admmp": "ADMMP", "admms": "ADMMS"}

FUNC = {
    "hse06": """      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          OMEGA 0.11
          POTENTIAL_TYPE SHORTRANGE
        &END INTERACTION_POTENTIAL
{rirs}      &END HF
      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          OMEGA 0.11
          SCALE_X -0.25
          SCALE_X0 1.0
        &END XWPBE
      &END XC_FUNCTIONAL
""",
    "pbe0": """      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE COULOMB
        &END INTERACTION_POTENTIAL
{rirs}      &END HF
      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.75
        &END PBE
      &END XC_FUNCTIONAL
""",
}
RIRS = """        &RI_RS
          D_LP_COMPUTATION ANALYTIC
          EPS_FILTER 1.0E-4
          &AUTO_RI
            RI_AO_RATIO 2
          &END AUTO_RI
          &GRID_OPTIMIZATION
            MAX_ITER 2
            RS_AO_RATIO 2
          &END GRID_OPTIMIZATION
        &END RI_RS
"""

def make(name, admm, func, uks):
    pts = kmesh_points(3)
    special = "".join(f"          SPECIAL_POINT {x:.10f} {y:.10f} {z:.10f}\n" for x, y, z in pts)
    if admm == "noadmm":
        admm_sec = ""
        aux = ""
    else:
        admm_sec = f"""    &AUXILIARY_DENSITY_MATRIX_METHOD
      ADMM_TYPE {ADMM_METHOD[admm]}
    &END AUXILIARY_DENSITY_MATRIX_METHOD
"""
        aux = "      BASIS_SET AUX_FIT SZV-MOLOPT-SR-GTH\n"
    spin = "    UKS\n" if uks else ""
    # UKS: triplet with fixed occupations sloshes between bands at k points; Fermi-Dirac smearing with a fixed moment of 2
    smear = """      &SMEAR ON
        ELECTRONIC_TEMPERATURE 1000
        FIXED_MAGNETIC_MOMENT 2
        METHOD FERMI_DIRAC
      &END SMEAR
""" if uks else ""
    alpha = "0.2" if uks else "0.4"
    inp = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {name}
  RUN_TYPE ENERGY
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME POTENTIAL_UZH
    SORT_BASIS EXP
{spin}{admm_sec}    &KPOINTS
      SCHEME MONKHORST-PACK 3 3 3
    &END KPOINTS
    &MGRID
      CUTOFF 150
      REL_CUTOFF 30
    &END MGRID
    &PRINT
      &BAND_STRUCTURE
        ADDED_MOS 4
        FILE_NAME {name}.bs
        &KPOINT_SET
          NPOINTS 1
{special}          UNITS B_VECTOR
        &END KPOINT_SET
      &END BAND_STRUCTURE
      &MO_KP
        NDIGITS 14
      &END MO_KP
    &END PRINT
    &QS
      EPS_DEFAULT 1.0E-10
      METHOD GPW
    &END QS
    &SCF
      ADDED_MOS 4
      EPS_EIGVAL 1.0E-11
      EPS_SCF 1.0E-9
      MAX_SCF 200
      SCF_GUESS ATOMIC
{smear}      &MIXING
        ALPHA {alpha}
        BETA 0.5
        METHOD BROYDEN_MIXING
      &END MIXING
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
    &END SCF
    &XC
{FUNC[func].format(rirs=RIRS)}    &END XC
  &END DFT
  &SUBSYS
    &CELL
      A 0.0 2.715 2.715
      B 2.715 0.0 2.715
      C 2.715 2.715 0.0
    &END CELL
    &COORD
      SCALED
      Si 0.00 0.00 0.00
      Si 0.26 0.25 0.235
    &END COORD
    &KIND Si
{aux}      BASIS_SET DZVP-MOLOPT-SR-GTH
      POTENTIAL GTH-PBE0-q4
    &END KIND
  &END SUBSYS
&END FORCE_EVAL
"""
    open(os.path.join(out, name + ".inp"), "w").write(inp)

names = []
for admm in ADMM:
    for uks in (False, True):
        for func in ("hse06", "pbe0"):
            name = f"si_{func}_{admm}_{'uks' if uks else 'rks'}"
            make(name, admm, func, uks)
            names.append(name)
open(os.path.join(out, "list.txt"), "w").write("\n".join(names) + "\n")
print(len(names), "inputs")
