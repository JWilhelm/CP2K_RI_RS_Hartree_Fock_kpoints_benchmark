"""make_table36.py <outdir> [admm2]: HSE06 equations of state of the 36 of the 39 band-gap solids that have a VASP or FHI-aims HSE06 lattice
constant (NiO, MnO, VO2 left out: no such reference).
Settings: GTH-PBE0 (POTENTIAL_UZH), aug-DZVP-MOLOPT-GTH tier 2, CUTOFF 600, REL_CUTOFF 60, RI_AO_RATIO 3,
RS_AO_RATIO 8, EPS_FILTER 1e-10, EPS_SCF 1e-7, CELL_REF = centre cell (fixed plane-wave grid), RI-RS grid and AUTO_RI
of the centre point read by all other points (RESTART_FILE_NAME).
Centre a0 = reference HSE06 value (FHI-aims of Ji 2022 / Zhang 2018 where available, else VASP of Caro 2013 / Jana 2018).
Cubic (diamond, zincblende, rock salt; k 6x6x6): PBE start, centre, a = a0 (1 + 0.005 n), n = -3..3.
Wurtzite (AlN, GaN-wz, InN; k 6x6x4): PBE start, centre (a0, c0, u0 of Caro 2013), grid a = a0 (1 + 0.005 n), n = -2..2,
times c/a = (c0/a0)(1 + 0.01 m), m = -1..1, at fixed u0; u0 is checked by two energies at the centre cell with
u = u0 -+ 0.005 (minimum of the parabola through the three energies; the energy is stationary in u, so an error du of
u0 changes E only in second order). A GEO_OPT of u was tried first: its first force alone needs ~20 h on 16 cores.
ADMM2 check: Si, GaAs, MgO, C at the centre with ADMM2 (BASIS_PROJECTION, no purification, AUX_FIT admm-dzp-q<v>).
With "admm2": the whole table with ADMM2 in all HSE06 runs (tag ..._pp0_admm2), one task file tasks_admm2 for one node.
Writes the inputs and one task file per node (lines "<task> <task it waits for or ->")."""
import math, os, sys

from solids36 import SOLIDS

out = sys.argv[1]
admm_table = sys.argv[2:] == ["admm2"]
Q = {"Ge": 4, "Si": 4, "C": 4, "B": 3, "P": 5, "Al": 3, "As": 5, "Ga": 13, "Sb": 5, "In": 13, "Zn": 12, "S": 6,
     "Se": 6, "Te": 6, "Cd": 12, "N": 5, "Mg": 10, "O": 6, "Ba": 10, "Na": 9, "Cl": 7, "Li": 3, "F": 7}
ADMM_SOLIDS = ("Si", "GaAs", "MgO", "C")
# nodes, balanced by the measured S4 single-point cost (heaviest first inside each node)
NODES = {"A": ["GaN-wz", "MgO", "ZnS", "ZnSe", "BaS", "BaSe", "BaTe", "CdS", "CdSe", "CdTe"],
         "B": ["InN", "BN", "SiC", "GaN-zb", "LiF", "BP", "GaP", "ZnTe", "InP", "LiCl", "InAs", "GaAs", "BAs", "InSb",
               "GaSb"],
         "C": ["C", "AlN", "Si", "AlP", "NaCl", "AlAs", "AlSb", "MgSe", "MgS", "MgTe", "Ge"]}
assert sorted(sum(NODES.values(), [])) == sorted(SOLIDS)

HF = """      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE SHORTRANGE
          OMEGA 0.11
        &END INTERACTION_POTENTIAL
        &RI_RS
          EPS_FILTER 1.0E-10
{restart}          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &GRID_OPTIMIZATION
            MAX_ITER 20
            RS_AO_RATIO 8
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END HF
      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          SCALE_X -0.25
          SCALE_X0 1.0
          OMEGA 0.11
        &END XWPBE
      &END XC_FUNCTIONAL
"""
PBE = """      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
"""
ADMM = """    &AUXILIARY_DENSITY_MATRIX_METHOD
      METHOD BASIS_PROJECTION
      ADMM_PURIFICATION_METHOD NONE
      EXCH_CORRECTION_FUNC DEFAULT
      EXCH_SCALING_MODEL NONE
    &END AUXILIARY_DENSITY_MATRIX_METHOD
"""


def cell_atoms(structure, els, par):
    if structure == "wurtzite":
        a, c, u = par
        cell = [[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]]
        frac = [(els[0], (1 / 3, 2 / 3, 0.0)), (els[0], (2 / 3, 1 / 3, 0.5)),
                (els[1], (1 / 3, 2 / 3, u)), (els[1], (2 / 3, 1 / 3, u + 0.5))]
        return cell, [(e, [sum(f[i] * cell[i][j] for i in range(3)) for j in range(3)]) for e, f in frac]
    a = par[0]
    h = a / 2
    shift = 0.5 if structure == "rocksalt" else 0.25
    return [[0, h, h], [h, 0, h], [h, h, 0]], [(els[0], [0.0] * 3), (els[1], [shift * a] * 3)]


def write(project, structure, els, par, par0, xc, guess, wfn, save_wfn, admm=admm_table):
    cell, atoms = cell_atoms(structure, els, par)
    cell0, _ = cell_atoms(structure, els, par0)
    k = "6 6 4" if structure == "wurtzite" else "6 6 6"
    kinds = ""
    for el in sorted(set(els)):
        aux = f"      BASIS_SET AUX_FIT admm-dzp-q{Q[el]}\n" if admm else ""
        kinds += (f"    &KIND {el}\n      ELEMENT {el}\n      BASIS_SET aug-DZVP-MOLOPT-GTH-q{Q[el]}-tier-2\n{aux}"
                  f"      POTENTIAL GTH-PBE0-q{Q[el]}\n    &END KIND\n")
    vec = lambda v: " ".join(f"{x:.8f}" for x in v)
    restart = "" if save_wfn else "        &RESTART OFF\n        &END RESTART\n"
    text = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {project}
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH
{"    BASIS_SET_FILE_NAME BASIS_ADMM_UZH" + chr(10) if admm else ""}    POTENTIAL_FILE_NAME POTENTIAL_UZH
    SORT_BASIS EXP
{ADMM if admm else ""}{"    WFN_RESTART_FILE_NAME " + wfn + chr(10) if wfn else ""}    &KPOINTS
      SCHEME MONKHORST-PACK {k}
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
    &SCF
      EPS_EIGVAL 1.0E-11
      EPS_SCF 1.0E-7
      MAX_SCF 200
      SCF_GUESS {guess}
      ADDED_MOS 8
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
      &END MIXING
      &PRINT
{restart}      &END PRINT
    &END SCF
    &XC
{xc}    &END XC
  &END DFT
  &SUBSYS
    &CELL
      A {vec(cell[0])}
      B {vec(cell[1])}
      C {vec(cell[2])}
      &CELL_REF
        A {vec(cell0[0])}
        B {vec(cell0[1])}
        C {vec(cell0[2])}
      &END CELL_REF
    &END CELL
    &COORD
{"".join(f"      {e} {vec(r)}{chr(10)}" for e, r in atoms)}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""
    open(f"{out}/{project}.inp", "w").write(text)


os.makedirs(out, exist_ok=True)
n_inputs = 0
for node, names in NODES.items():
    centre_tasks, point_tasks = [], []
    for s in names:
        structure, els, par0, _ = SOLIDS[s]
        tag = f"{s}_aug-DZVP-t2_k6_pp0" + ("_admm2" if admm_table else "")
        write(f"PBE_{tag}", structure, els, par0, par0, PBE, "ATOMIC", None, True, admm=False)
        write(f"{tag}_a0", structure, els, par0, par0, HF.format(restart=""), "RESTART", f"PBE_{tag}-RESTART.kp", True)
        centre_tasks += [(f"PBE_{tag}", "-"), (f"{tag}_a0", f"PBE_{tag}")]
        hf = HF.format(restart=f"          RESTART_FILE_NAME {tag}_a0-HF_RI_RS.restart\n")
        if structure == "wurtzite":
            a0, c0, u0 = par0
            for n in (-2, -1, 0, 1, 2):
                for m in (-1, 0, 1):
                    if n == 0 and m == 0:
                        continue
                    a = a0 * (1 + 0.005 * n)
                    p = f"{tag}_a{n:+d}_c{m:+d}"
                    write(p, structure, els, (a, a * c0 / a0 * (1 + 0.01 * m), u0), par0, hf, "RESTART",
                          f"{tag}_a0-RESTART.kp", False)
                    point_tasks.append((p, f"{tag}_a0"))
            for du in (-0.005, 0.005):
                p = f"{tag}_u{du:+.3f}"
                write(p, structure, els, (a0, c0, u0 + du), par0, hf, "RESTART", f"{tag}_a0-RESTART.kp", False)
                point_tasks.append((p, f"{tag}_a0"))
        else:
            for n in (-3, -2, -1, 1, 2, 3):
                p = f"{tag}_a{n:+d}"
                write(p, structure, els, (par0[0] * (1 + 0.005 * n),), par0, hf, "RESTART", f"{tag}_a0-RESTART.kp",
                      False)
                point_tasks.append((p, f"{tag}_a0"))
        if s in ADMM_SOLIDS and not admm_table:
            write(f"{tag}_admm2_a0", structure, els, par0, par0, HF.format(restart=""), "RESTART",
                  f"PBE_{tag}-RESTART.kp", False, admm=True)
            point_tasks.append((f"{tag}_admm2_a0", f"PBE_{tag}"))
    # all start and centre runs first (heaviest solid first), then the points in the same solid order
    tasks = centre_tasks + point_tasks
    n_inputs += len(tasks)
    open(f"{out}/tasks_{'admm2' if admm_table else node}", "a" if admm_table else "w").write(
        "".join(f"{t} {d}\n" for t, d in tasks))
print(len(SOLIDS), "solids,", n_inputs, "inputs")
