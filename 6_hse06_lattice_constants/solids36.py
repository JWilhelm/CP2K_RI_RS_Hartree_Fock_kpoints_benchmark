"""The 36 solids of the HSE06 lattice-constant table: structure, atoms, reference HSE06 parameters (a [A], or a, c [A]
and u for wurtzite) and the source of the reference."""
# name: (structure, atoms, centre parameters, reference)
JI, ZH, CARO, JANA = "Ji2022 FHI-aims", "Zhang2018 FHI-aims", "Caro2013 VASP", "Jana2018 VASP"
SOLIDS = {
    "C": ("diamond", ("C", "C"), (3.548,), JI), "Si": ("diamond", ("Si", "Si"), (5.445,), JI),
    "SiC": ("zb", ("Si", "C"), (4.353,), JI), "BN": ("zb", ("B", "N"), (3.600,), JI),
    "BP": ("zb", ("B", "P"), (4.529,), JI), "AlP": ("zb", ("Al", "P"), (5.480,), JI),
    "AlAs": ("zb", ("Al", "As"), (5.695,), JI), "AlSb": ("zb", ("Al", "Sb"), (6.185,), JI),
    "GaN-zb": ("zb", ("Ga", "N"), (4.503,), JI), "GaP": ("zb", ("Ga", "P"), (5.469,), JI),
    "GaAs": ("zb", ("Ga", "As"), (5.695,), JI), "GaSb": ("zb", ("Ga", "Sb"), (6.155,), JI),
    "InP": ("zb", ("In", "P"), (5.909,), JI), "ZnSe": ("zb", ("Zn", "Se"), (5.699,), JI),
    "ZnTe": ("zb", ("Zn", "Te"), (6.149,), JI), "CdTe": ("zb", ("Cd", "Te"), (6.571,), JI),
    "MgO": ("rocksalt", ("Mg", "O"), (4.208,), JI), "LiF": ("rocksalt", ("Li", "F"), (4.002,), JI),
    "NaCl": ("rocksalt", ("Na", "Cl"), (5.643,), JI),
    "Ge": ("diamond", ("Ge", "Ge"), (5.702,), ZH), "InAs": ("zb", ("In", "As"), (6.125,), ZH),
    "InSb": ("zb", ("In", "Sb"), (6.561,), ZH), "ZnS": ("zb", ("Zn", "S"), (5.419,), ZH),
    "CdS": ("zb", ("Cd", "S"), (5.885,), ZH), "CdSe": ("zb", ("Cd", "Se"), (6.147,), ZH),
    "BAs": ("zb", ("B", "As"), (4.781,), ZH), "LiCl": ("rocksalt", ("Li", "Cl"), (5.107,), ZH),
    "AlN": ("wurtzite", ("Al", "N"), (3.103, 4.970, 0.3818), CARO),
    "GaN-wz": ("wurtzite", ("Ga", "N"), (3.180, 5.172, 0.3772), CARO),
    "InN": ("wurtzite", ("In", "N"), (3.542, 5.711, 0.3796), CARO),
    "MgS": ("zb", ("Mg", "S"), (5.652,), JANA), "MgSe": ("rocksalt", ("Mg", "Se"), (5.454,), JANA),
    "MgTe": ("zb", ("Mg", "Te"), (6.452,), JANA), "BaS": ("rocksalt", ("Ba", "S"), (6.432,), JANA),
    "BaSe": ("rocksalt", ("Ba", "Se"), (6.656,), JANA), "BaTe": ("rocksalt", ("Ba", "Te"), (7.057,), JANA),
}
