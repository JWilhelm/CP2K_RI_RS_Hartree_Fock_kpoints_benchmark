"""HSE06 band-gap test set: all 41 solids of Garza & Scuseria, J. Phys. Chem. Lett. 7, 4165 (2016),
Supporting Information table (HSE06 gaps at experimental geometries, Gaussian basis, GAUSSIAN PBC).

Structures: experimental structures of the CRYSTAL input decks in the SI of Crowley, Tahir-Kheli, Goddard,
J. Phys. Chem. Lett. 7, 1198 (2016) (the geometry source named by Garza & Scuseria); the six SC40 solids
missing there (MgS, MgSe, BAs, BaS, BaSe, BaTe) with the experimental lattice constants of
Heyd, Peralta, Scuseria, Martin, J. Chem. Phys. 123, 174101 (2005), Table I (structure) and Table V (a).
Experimental gaps: as listed by Garza & Scuseria (SI table).

Usage: python3 test_set.py  -> prints the table; import cell_and_coords(name) for CP2K inputs.
"""

import math

# name: (structure, lattice parameters [Å], atoms, exp gap [eV], Garza HSE06 gap [eV], structure source)
# zb/diamond/rocksalt: atoms = (cation, anion) at (0,0,0) and (1/4,1/4,1/4) resp. (1/2,1/2,1/2)
# wurtzite: (a, c, z of the anion with the cation at z = 0)
CROWLEY = "Crowley 2016 SI"
HEYD = "Heyd 2005 Table V"
SYSTEMS = {
    "Ge": ("diamond", (5.6568,), ("Ge", "Ge"), 0.74, 0.80, CROWLEY),
    "Si": ("diamond", (5.4305,), ("Si", "Si"), 1.17, 1.21, CROWLEY),
    "SiC": ("zb", (4.3581,), ("Si", "C"), 2.42, 2.32, CROWLEY),
    "BP": ("zb", (4.538,), ("B", "P"), 2.40, 2.13, CROWLEY),
    "AlP": ("zb", (5.4210,), ("Al", "P"), 2.50, 2.42, CROWLEY),
    "AlAs": ("zb", (5.62,), ("Al", "As"), 2.23, 2.13, CROWLEY),
    "GaP": ("zb", (5.448,), ("Ga", "P"), 2.35, 2.39, CROWLEY),
    "GaAs": ("zb", (5.6521,), ("Ga", "As"), 1.52, 1.11, CROWLEY),
    "GaSb": ("zb", (6.1347,), ("Ga", "Sb"), 0.82, 0.90, CROWLEY),
    "InP": ("zb", (5.869,), ("In", "P"), 1.42, 1.77, CROWLEY),
    "InAs": ("zb", (6.058,), ("In", "As"), 0.42, 0.57, CROWLEY),
    "InSb": ("zb", (6.476,), ("In", "Sb"), 0.24, 0.47, CROWLEY),
    "ZnS": ("zb", (5.3829,), ("Zn", "S"), 3.80, 3.44, CROWLEY),
    "ZnSe": ("zb", (5.6740,), ("Zn", "Se"), 2.82, 2.38, CROWLEY),
    "ZnTe": ("zb", (6.1060,), ("Zn", "Te"), 2.39, 2.34, CROWLEY),
    "CdSe": ("zb", (6.0770,), ("Cd", "Se"), 1.90, 1.48, CROWLEY),
    "CdTe": ("zb", (6.4827,), ("Cd", "Te"), 1.57, 1.64, CROWLEY),
    "GaN-zb": ("zb", (4.531,), ("Ga", "N"), 3.30, 3.08, CROWLEY),
    "GaN-wz": ("wurtzite", (3.1900, 5.1890, 0.6230), ("Ga", "N"), 3.50, 3.48, CROWLEY),
    "InN": ("wurtzite", (3.5377, 5.7037, 0.3769), ("In", "N"), 0.72, 0.72, CROWLEY),
    "C": ("diamond", (3.5666,), ("C", "C"), 5.50, 5.43, CROWLEY),
    "AlSb": ("zb", (6.0959,), ("Al", "Sb"), 1.69, 1.82, CROWLEY),
    "BN": ("zb", (3.616,), ("B", "N"), 6.36, 5.91, CROWLEY),
    "CdS": ("zb", (5.8304,), ("Cd", "S"), 2.55, 2.21, CROWLEY),
    "MgS": ("zb", (5.622,), ("Mg", "S"), 4.78, 4.67, HEYD),
    "MgTe": ("zb", (6.517,), ("Mg", "Te"), 3.60, 3.54, CROWLEY),
    "AlN": ("wurtzite", (3.1100, 4.9800, 0.6179), ("Al", "N"), 6.19, 5.74, CROWLEY),
    "MgO": ("rocksalt", (4.214,), ("Mg", "O"), 7.90, 6.59, CROWLEY),
    "BAs": ("zb", (4.777,), ("B", "As"), 1.46, 1.88, HEYD),
    "MgSe": ("rocksalt", (5.40,), ("Mg", "Se"), 2.47, 2.69, HEYD),
    "BaS": ("rocksalt", (6.389,), ("Ba", "S"), 3.88, 3.19, HEYD),
    "BaSe": ("rocksalt", (6.595,), ("Ba", "Se"), 3.58, 2.74, HEYD),
    "BaTe": ("rocksalt", (7.007,), ("Ba", "Te"), 3.08, 2.21, HEYD),
    "FeO": ("afm2", (4.3410,), ("Fe", "O"), 2.40, 2.41, CROWLEY),
    "CoO": ("afm2", (4.2630,), ("Co", "O"), 2.50, 2.82, CROWLEY),
    "NiO": ("afm2", (4.178,), ("Ni", "O"), 4.00, 4.09, CROWLEY),
    "MnO": ("afm2", (4.4461,), ("Mn", "O"), 4.00, 4.77, CROWLEY),
    "VO2": ("vo2_m1", (5.3480, 4.5170, 5.3750, 115.235), ("V", "O"), 0.60, 1.00, CROWLEY),
    "NaCl": ("rocksalt", (5.6573,), ("Na", "Cl"), 8.97, 6.74, CROWLEY),
    "LiCl": ("rocksalt", (5.146,), ("Li", "Cl"), 9.40, 8.15, CROWLEY),
    "LiF": ("rocksalt", (4.027,), ("Li", "F"), 14.20, 13.28, CROWLEY),
}

# GTH-PBE pseudopotential valence charges of the aug-MOLOPT sets (BASIS_AUG_MOLOPT_GTH)
VALENCE = {"Ge": 4, "Si": 4, "C": 4, "B": 3, "P": 5, "Al": 3, "As": 5, "Ga": 13, "Sb": 5, "In": 13,
           "Zn": 12, "S": 6, "Se": 6, "Te": 6, "Cd": 12, "N": 5, "Mg": 10, "O": 6, "Ba": 10, "Fe": 16,
           "Co": 17, "Ni": 18, "Mn": 15, "V": 13, "Na": 9, "Cl": 7, "Li": 3, "F": 7}
# Initial magnetic moments (µ_B) of the AFM-II transition-metal ions (high spin)
MOMENT = {"Mn": 5, "Fe": 4, "Co": 3, "Ni": 2}

# VO2 M1 in the P2_1/n setting of the deck (a' = a + c of P2_1/c): V and two O sites
VO2_SITES = (("V", (0.2580, 0.0250, 0.2830)), ("O", (0.60, 0.21, 0.4)), ("O", (0.11, 0.31, 0.4)))
P21N_OPS = (((1, 1, 1), (0, 0, 0)), ((-1, 1, -1), (0.5, 0.5, 0.5)), ((-1, -1, -1), (0, 0, 0)),
            ((1, -1, 1), (0.5, 0.5, 0.5)))


def cell_and_coords(name):
    """Primitive cell vectors (Å, rows) and atoms [(element, kind, cartesian Å)]."""
    structure, par, (el1, el2), *_ = SYSTEMS[name]
    if structure in ("diamond", "zb", "rocksalt"):
        a = par[0]
        cell = [[0, a / 2, a / 2], [a / 2, 0, a / 2], [a / 2, a / 2, 0]]
        shift = 0.25 if structure != "rocksalt" else 0.5
        atoms = [(el1, el1, (0.0, 0.0, 0.0)), (el2, el2, (shift * a,) * 3)]
    elif structure == "afm2":
        # rhombohedral AFM-II cell (CRYSTAL SUPERCEL 0 1 1 / 1 0 1 / 1 1 0 of the fcc cell)
        a = par[0]
        cell = [[a, a / 2, a / 2], [a / 2, a, a / 2], [a / 2, a / 2, a]]
        atoms = [(el1, el1 + "1", (0.0, 0.0, 0.0)), (el1, el1 + "2", (0.0, a / 2, a / 2)),
                 (el2, el2, (a / 2, a / 2, a / 2)), (el2, el2, (a / 2, a, a))]
    elif structure == "wurtzite":
        a, c, z = par
        cell = [[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]]
        frac = [(el1, (1 / 3, 2 / 3, 0.0)), (el1, (2 / 3, 1 / 3, 0.5)),
                (el2, (1 / 3, 2 / 3, z)), (el2, (2 / 3, 1 / 3, (z + 0.5) % 1))]
        atoms = [(e, e, frac_to_cart(cell, f)) for e, f in frac]
    elif structure == "vo2_m1":
        a, b, c, beta = par
        bt = math.radians(beta)
        cell = [[a, 0, 0], [0, b, 0], [c * math.cos(bt), 0, c * math.sin(bt)]]
        frac = []
        for e, x in VO2_SITES:
            for s, t in P21N_OPS:
                f = tuple((s[i] * x[i] + t[i]) % 1.0 for i in range(3))
                if all(min(abs(f[i] - g[i]) % 1, 1 - abs(f[i] - g[i]) % 1) > 1e-4 for _, g in frac for i in [0]) \
                        or not any(sum(min(abs(f[i] - g[i]) % 1, 1 - abs(f[i] - g[i]) % 1) for i in range(3)) < 1e-4
                                   for _, g in frac):
                    frac.append((e, f))
        atoms = [(e, e, frac_to_cart(cell, f)) for e, f in frac]
    return cell, atoms


def frac_to_cart(cell, f):
    return tuple(sum(f[i] * cell[i][j] for i in range(3)) for j in range(3))


def shortest_distances(name, n=6):
    cell, atoms = cell_and_coords(name)
    d = []
    for i, (ei, _, ri) in enumerate(atoms):
        for j, (ej, _, rj) in enumerate(atoms):
            for n1 in range(-2, 3):
                for n2 in range(-2, 3):
                    for n3 in range(-2, 3):
                        if i == j and (n1, n2, n3) == (0, 0, 0):
                            continue
                        t = [rj[k] - ri[k] + n1 * cell[0][k] + n2 * cell[1][k] + n3 * cell[2][k] for k in range(3)]
                        d.append((round(math.sqrt(sum(x * x for x in t)), 3), ei + "-" + ej))
    return sorted(set(d))[:n]


if __name__ == "__main__":
    print(f"{'system':8s} {'structure':9s} {'atoms':>5s} {'exp':>6s} {'HSE06':>6s}  source")
    for name, (structure, par, els, eg, hse, src) in SYSTEMS.items():
        print(f"{name:8s} {structure:9s} {len(cell_and_coords(name)[1]):5d} {eg:6.2f} {hse:6.2f}  {src} {par}")
    print("N =", len(SYSTEMS))
    for name in ("Si", "GaN-wz", "NiO", "VO2"):
        print(name, shortest_distances(name, 8))
