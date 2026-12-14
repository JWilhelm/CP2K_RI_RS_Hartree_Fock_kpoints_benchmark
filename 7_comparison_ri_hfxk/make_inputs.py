# Inputs for RI-HFXk (DFT%XC%HF%RI) vs RI-RS (DFT%XC%HF%RI_RS): HSE06, aug-DZVP-MOLOPT-GTH tier 1, GTH-PBE0
# potentials (POTENTIAL_UZH), CUTOFF 600 / REL_CUTOFF 60, EPS_SCF 1e-6, both from the same PBE wavefunction.
# Usage: python3 make_inputs.py <output dir>
import sys
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

valence = {"Si": 4, "Ga": 13, "As": 5, "Mg": 10, "O": 6}


def fcc(a):
    h = a / 2
    return [(0, h, h), (h, 0, h), (h, h, 0)]


systems = {
    "Si": (fcc(5.431), [("Si", (0, 0, 0)), ("Si", (5.431 / 4,) * 3)]),
    "GaAs": (fcc(5.6521), [("Ga", (0, 0, 0)), ("As", (5.6521 / 4,) * 3)]),
    "MgO": (fcc(4.214), [("Mg", (0, 0, 0)), ("O", (4.214 / 2,) * 3)]),
}
a = 5.431
diamond = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
si8 = [("Si", tuple(a * x for x in f)) for f in diamond] + \
      [("Si", tuple(a * (x + .25) for x in f)) for f in diamond]
systems["Si8"] = ([(a, 0, 0), (0, a, 0), (0, 0, a)], si8)

# aug: aug-DZVP-MOLOPT-GTH tier 1 (BASIS_AUG_MOLOPT_GTH); sr: DZVP-MOLOPT-SR-GTH (BASIS_MOLOPT), no diffuse functions
basis_name = {"aug": "aug-DZVP-MOLOPT-GTH-q{q}-tier-1", "sr": "DZVP-MOLOPT-SR-GTH-q{q}"}
basis_file = {"aug": "BASIS_AUG_MOLOPT_GTH", "sr": "BASIS_MOLOPT"}

# Band edges at Gamma, X and L of the fcc Brillouin zone (primitive cells only)
bs_points = """          SPECIAL_POINT GAMMA 0.0 0.0 0.0
          SPECIAL_POINT X 0.5 0.0 0.5
          SPECIAL_POINT L 0.5 0.5 0.5"""


def cell_coord_kind(name, basis):
    vecs, atoms = systems[name]
    s = "  &SUBSYS\n    &CELL\n"
    for lab, v in zip("ABC", vecs):
        s += f"      {lab} {v[0]:.8f} {v[1]:.8f} {v[2]:.8f}\n"
    s += "    &END CELL\n    &COORD\n"
    for el, p in atoms:
        s += f"      {el:3s} {p[0]:.8f} {p[1]:.8f} {p[2]:.8f}\n"
    s += "    &END COORD\n"
    for el in sorted({el for el, _ in atoms}):
        s += (f"    &KIND {el}\n      ELEMENT {el}\n      BASIS_SET {basis_name[basis].format(q=valence[el])}\n"
              f"      POTENTIAL GTH-PBE0-q{valence[el]}\n    &END KIND\n")
    return s + "  &END SUBSYS\n"


hse_xc = """      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          SCALE_X -0.25
          SCALE_X0 1.0
          OMEGA 0.11
        &END XWPBE
      &END XC_FUNCTIONAL"""

hf = {
    "rirs": """        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE SHORTRANGE
          OMEGA 0.11
        &END INTERACTION_POTENTIAL
        &RI_RS
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &GRID_OPTIMIZATION
            RS_AO_RATIO 8
          &END GRID_OPTIMIZATION
        &END RI_RS""",
    "rihfx": """        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE SHORTRANGE
          OMEGA 0.11
        &END INTERACTION_POTENTIAL
        &RI
          RI_METRIC TRUNCATED
          CUTOFF_RADIUS 1.5
          ! RI-HFXk aborts unless RI%EPS_PGF_ORB equals QS%EPS_PGF_ORB (1e-7 = sqrt(EPS_DEFAULT 1e-14))
          EPS_PGF_ORB 1.0E-7
          &PRINT
            KP_RI_MEMORY_ESTIMATE
          &END PRINT
        &END RI""",
}


def write(name, k, method, run, basis="aug", cutoff_radius=None):
    tag = f"{name}_k{k}" if basis == "aug" else f"{name}_{basis}_k{k}"
    if cutoff_radius:
        tag = tag.replace(f"_k{k}", f"_rc{cutoff_radius}_k{k}")
    project = f"PBE_{tag}" if method == "pbe" else f"{method}_{run}_{tag}"
    stress = "  STRESS_TENSOR ANALYTICAL\n" if run == "force" else ""
    stress_print = "  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n  &END PRINT\n" if run == "force" else ""
    if method == "pbe":
        xc = "      &XC_FUNCTIONAL PBE\n      &END XC_FUNCTIONAL"
        guess, restart_print = "ATOMIC", "ON"
    else:
        hf_text = hf[method]
        if cutoff_radius:
            hf_text = hf_text.replace("          OMEGA 0.11\n", f"          OMEGA 0.11\n          CUTOFF_RADIUS {cutoff_radius}\n", 1)
        xc = "      &HF\n        FRACTION 0.25\n" + hf_text + "\n      &END HF\n" + hse_xc
        guess, restart_print = "RESTART", "OFF"
    auto_basis = "    AUTO_BASIS RI_HFX MEDIUM\n" if method == "rihfx" else ""
    restart = f"    WFN_RESTART_FILE_NAME PBE_{tag}-RESTART.kp\n" if method != "pbe" else ""
    bs = ""
    if method != "pbe" and name != "Si8":
        bs = f"""    &PRINT
      &BAND_STRUCTURE
        ADDED_MOS 4
        FILE_NAME {project}.bs
        &KPOINT_SET
          NPOINTS 0
          UNITS B_VECTOR
{bs_points}
        &END KPOINT_SET
      &END BAND_STRUCTURE
    &END PRINT
"""
    text = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {project}
  RUN_TYPE {"ENERGY_FORCE" if run == "force" else "ENERGY"}
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
{stress}  &DFT
    BASIS_SET_FILE_NAME {basis_file[basis]}
    POTENTIAL_FILE_NAME POTENTIAL_UZH
    SORT_BASIS EXP
{auto_basis}    &KPOINTS
      SCHEME MONKHORST-PACK {k} {k} {k}
      SYMMETRY F
    &END KPOINTS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-14
      METHOD GPW
    &END QS
{restart}    &SCF
      EPS_EIGVAL 1.0E-11
      EPS_SCF 1.0E-6
      MAX_SCF 200
      SCF_GUESS {guess}
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
      &END MIXING
      &PRINT
        &RESTART {restart_print}
        &END RESTART
      &END PRINT
    &END SCF
    &XC
{xc}
    &END XC
{bs}  &END DFT
{stress_print}{cell_coord_kind(name, basis)}&END FORCE_EVAL
"""
    (out / f"{project}.inp").write_text(text)


cases = [(s, k) for s in ("Si", "GaAs", "MgO") for k in (3, 4, 6)] + [("Si", 8), ("Si8", 3), ("Si8", 4)]
for s, k in cases:
    write(s, k, "pbe", "energy")
    for method in ("rirs", "rihfx"):
        for run in ("energy", "force"):
            write(s, k, method, run)
for s, k in [(s, k) for s in ("Si", "MgO") for k in (3, 4, 6)]:
    write(s, k, "pbe", "energy", "sr")
    for method in ("rirs", "rihfx"):
        for run in ("energy", "force"):
            write(s, k, method, run, "sr")
# RI-HFXk crashes at 3x3x3 with the default short-range radius (31-36 A from EPS_SCHWARZ):
# both codes with &HF%INTERACTION_POTENTIAL CUTOFF_RADIUS 8 A (erfc(0.11 bohr^-1 * 8 A) = 0.019)
for s in ("Si", "MgO"):
    write(s, 3, "pbe", "energy", "sr", 8)
    for method in ("rirs", "rihfx"):
        for run in ("energy", "force"):
            write(s, 3, method, run, "sr", 8)
