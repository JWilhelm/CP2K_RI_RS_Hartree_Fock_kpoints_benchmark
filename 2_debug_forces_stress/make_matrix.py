#!/usr/bin/env python3
"""make_matrix.py <outdir> [admm]: CP2K DEBUG inputs (forces and stress against finite differences of the energy) for
all combinations of QS method, spin, occupation, functional, d_lP computation and SOC of RI-RS Hartree-Fock exchange
with k-points; SZV-MOLOPT-SR-GTH, list <outdir>/list_all. With "admm": the same combinations (d_lP ANALYTIC only) for
ADMM2, ADMMP, ADMMQ and ADMMS with DZVP-MOLOPT-SR-GTH and the AUX_FIT basis admm-dzp of BASIS_ADMM_UZH, list
<outdir>/list_admm. SOC only where CP2K allows it: RKS, no smearing, ADDED_MOS -1, HI with GTH_SOC_POTENTIALS (GAPW without ADMM: H
all-electron pc-1 as regtest-soc-kp/09). ADMMP/ADMMS with UKS: forces only (CP2K has their stress for closed shells)."""
import itertools, os, sys

out = sys.argv[1]
admm_mode = len(sys.argv) > 2 and sys.argv[2] == "admm"
os.makedirs(out, exist_ok=True)

SPIN = {"rks": "", "uks1": "    UKS\n    MULTIPLICITY 1\n", "uks3": "    UKS\n    MULTIPLICITY 3\n"}
OCC = {"fixed": "", "smear": "      ADDED_MOS -1\n      &SMEAR\n        METHOD FERMI_DIRAC\n"
                              "        ELECTRONIC_TEMPERATURE [K] 3000\n      &END SMEAR\n"}
HF_POT = {"hf": ("1.0", "          POTENTIAL_TYPE COULOMB\n"),
          "pbe0": ("0.25", "          POTENTIAL_TYPE COULOMB\n"),
          "hse06": ("0.25", "          POTENTIAL_TYPE SHORTRANGE\n          OMEGA 0.11\n")}
XC = {"hf": "      &XC_FUNCTIONAL NONE\n      &END XC_FUNCTIONAL\n",
      "pbe0": "      &XC_FUNCTIONAL PBE\n        &PBE\n          SCALE_X 0.75\n        &END PBE\n      &END XC_FUNCTIONAL\n",
      "hse06": "      &XC_FUNCTIONAL\n        &PBE\n          SCALE_X 0.0\n          SCALE_C 1.0\n        &END PBE\n"
               "        &XWPBE\n          OMEGA 0.11\n          SCALE_X -0.25\n          SCALE_X0 1.0\n        &END XWPBE\n"
               "      &END XC_FUNCTIONAL\n"}
SOC = {"nosoc": "", "socpert": "    &SOC\n    &END SOC\n", "socscf": "    &SOC\n      METHOD SELF_CONSISTENT\n    &END SOC\n"}

# (METHOD, EXCH_SCALING_MODEL) of DFT%AUXILIARY_DENSITY_MATRIX_METHOD, all without purification
ADMM = {"admm2": ("BASIS_PROJECTION", "NONE"), "admmp": ("BASIS_PROJECTION", "MERLOT"),
        "admmq": ("CHARGE_CONSTRAINED_PROJECTION", "NONE"), "admms": ("CHARGE_CONSTRAINED_PROJECTION", "MERLOT")}
AUX_Q = {"Si": 4, "H": 1, "I": 7}

SI = ("    &CELL\n      A 0.0 2.715 2.715\n      B 2.715 0.0 2.715\n      C 2.715 2.715 0.0\n    &END CELL\n"
      "    &COORD\n      SCALED\n      Si 0.00 0.00 0.00\n      Si 0.26 0.25 0.235\n    &END COORD\n"
      "    &KIND Si\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q4\n    &END KIND\n")
HI = ("    &CELL\n      ABC 5.0 4.5 4.5\n    &END CELL\n"
      "    &COORD\n      I 0.00 0.00 0.00\n      H 1.61 0.10 0.07\n    &END COORD\n"
      "    &KIND H\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q1\n    &END KIND\n"
      "    &KIND I\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q7\n    &END KIND\n")

names = []
for admm, method, spin, occ, func, dlp, soc in itertools.product(ADMM if admm_mode else ["noadmm"], ["gpw", "gapw"],
                                                               SPIN, OCC, HF_POT,
                                                               ["analytic"] if admm_mode else ["analytic", "numeric"],
                                                               SOC):
    if soc != "nosoc" and (spin != "rks" or occ != "fixed" or (soc == "socscf" and method == "gapw") or admm_mode):
        continue  # CP2K: SOC only spin-restricted without smearing and ADMM, self-consistent SOC only with GPW
    name = f"{method}_{spin}_{occ}_{func}_{dlp}_{soc}" + (f"_{admm}" if admm_mode else "")
    fraction, pot = HF_POT[func]
    subsys = HI if soc != "nosoc" else SI
    all_electron_h = soc != "nosoc" and method == "gapw" and not admm_mode  # as regtest-soc-kp/09 (no AE AUX_FIT basis)
    if all_electron_h:
        subsys = subsys.replace("BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q1", "BASIS_SET pc-1\n      POTENTIAL ALL")
    # CP2K: ADMMP and ADMMS stress only for closed shells (hfx_admm_utils.F)
    stress = not (admm_mode and admm in ("admmp", "admms") and spin != "rks")
    admm_section = ""
    if admm_mode:
        subsys = subsys.replace("SZV-MOLOPT-SR-GTH", "DZVP-MOLOPT-SR-GTH")
        for el, q in AUX_Q.items():
            subsys = subsys.replace(f"    &KIND {el}\n", f"    &KIND {el}\n      BASIS_SET AUX_FIT admm-dzp-q{q}\n")
        admm_section = (f"    &AUXILIARY_DENSITY_MATRIX_METHOD\n      METHOD {ADMM[admm][0]}\n"
                        "      ADMM_PURIFICATION_METHOD NONE\n      EXCH_CORRECTION_FUNC DEFAULT\n"
                        f"      EXCH_SCALING_MODEL {ADMM[admm][1]}\n    &END AUXILIARY_DENSITY_MATRIX_METHOD\n")
    w = open(f"{out}/{name}.inp", "w").write
    w(f"&GLOBAL\n  PRINT_LEVEL MEDIUM\n  PROJECT {name}\n  RUN_TYPE DEBUG\n&END GLOBAL\n\n"
      f"&DEBUG\n  DEBUG_FORCES T\n  DEBUG_STRESS_TENSOR {'T' if stress else 'F'}\n  DX 0.001\n  STOP_ON_MISMATCH F\n&END DEBUG\n\n"
      f"&FORCE_EVAL\n  METHOD Quickstep\n  STRESS_TENSOR {'ANALYTICAL' if stress else 'NONE'}\n  &DFT\n"
      "    BASIS_SET_FILE_NAME BASIS_MOLOPT\n"
      + ("    BASIS_SET_FILE_NAME EMSL_BASIS_SETS\n    POTENTIAL_FILE_NAME ALL_POTENTIALS\n" if all_electron_h else "")
      + ("    BASIS_SET_FILE_NAME BASIS_ADMM_UZH\n" if admm_mode else "")
      + f"    POTENTIAL_FILE_NAME {'GTH_SOC_POTENTIALS' if soc != 'nosoc' else 'GTH_POTENTIALS'}\n    SORT_BASIS EXP\n"
      + SPIN[spin] + SOC[soc] + admm_section +
      "    &KPOINTS\n      SCHEME MONKHORST-PACK 3 3 3\n    &END KPOINTS\n"
      "    &MGRID\n      CUTOFF 200\n      REL_CUTOFF 40\n    &END MGRID\n"
      f"    &QS\n      EPS_DEFAULT 1.0E-12\n      METHOD {method.upper()}\n    &END QS\n"
      "    &SCF\n      EPS_EIGVAL 1.0E-11\n      EPS_SCF 1.0E-8\n      MAX_SCF 1000\n      SCF_GUESS ATOMIC\n"
      + OCC[occ] + ("      ADDED_MOS -1\n" if soc != "nosoc" else "") +
      "      &MIXING\n        METHOD BROYDEN_MIXING\n        ALPHA 0.2\n        BETA 0.5\n      &END MIXING\n"
      "      &PRINT\n        &RESTART OFF\n        &END RESTART\n      &END PRINT\n    &END SCF\n"
      f"    &XC\n      &HF\n        FRACTION {fraction}\n        &INTERACTION_POTENTIAL\n" + pot +
      "        &END INTERACTION_POTENTIAL\n"
      f"        &RI_RS\n          D_LP_COMPUTATION {dlp.upper()}\n          EPS_FILTER 1.0E-6\n"
      "          &AUTO_RI\n            RI_AO_RATIO 2\n          &END AUTO_RI\n"
      "          &GRID_OPTIMIZATION\n            MAX_ITER 2\n            RS_AO_RATIO 2\n          &END GRID_OPTIMIZATION\n"
      "        &END RI_RS\n      &END HF\n" + XC[func] + "    &END XC\n  &END DFT\n"
      "  &SUBSYS\n" + subsys + "  &END SUBSYS\n&END FORCE_EVAL\n")
    names.append(name)
open(f"{out}/list_{'admm' if admm_mode else 'all'}", "w").write("\n".join(names) + "\n")
print(len(names), "inputs")
