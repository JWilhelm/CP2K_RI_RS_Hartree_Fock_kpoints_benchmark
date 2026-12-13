"""make_aims.py <species_defaults dir> <outdir>: FHI-aims PBE and HSE06 band gaps at the geometries of the CP2K test set
(test_set.py: experimental structures of Garza & Scuseria), all-electron, scalar-relativistic atomic ZORA, tight species
defaults (defaults_2020/tight), k grid 8x8x8 (Gamma-centred; 6x6x4 for wurtzite). The magnetic oxides (FeO, CoO, NiO,
MnO) and VO2 are left out here (separate spin setup). One folder <system>_<xc> per run, list in <outdir>/list_all."""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from test_set import SYSTEMS, cell_and_coords

species_dir, out = sys.argv[1], sys.argv[2]
XC = {"pbe": "xc                 pbe\n",
      "hse06": "xc                 hse06 0.11\nhse_unit           bohr-1\nexx_band_structure_version 1\n"}
names = []
for system, (structure, *_rest) in SYSTEMS.items():
    if structure in ("afm2", "vo2_m1"):
        continue
    cell, atoms = cell_and_coords(system)
    k = "6 6 4" if structure == "wurtzite" else "8 8 8"
    elements = sorted({a[1] for a in atoms})
    for xc, xc_lines in XC.items():
        d = f"{out}/{system}_{xc}"
        os.makedirs(d, exist_ok=True)
        with open(f"{d}/geometry.in", "w") as g:
            for v in cell:
                g.write("lattice_vector " + " ".join(f"{x:.8f}" for x in v) + "\n")
            for _kind, el, xyz in atoms:
                g.write("atom " + " ".join(f"{x:.8f}" for x in xyz) + f" {el}\n")
        with open(f"{d}/control.in", "w") as c:
            c.write(xc_lines + "relativistic       atomic_zora scalar\nspin               none\n"
                    f"k_grid             {k}\nsc_accuracy_rho    1E-6\nsc_accuracy_eev    1E-4\n"
                    "sc_accuracy_etot   1E-6\nsc_iter_limit      200\n")
            for el in elements:
                c.write(open(glob.glob(f"{species_dir}/*_{el}_default")[0]).read())
        names.append(f"{system}_{xc}")
open(f"{out}/list_all", "w").write("\n".join(names) + "\n")
print(len(names), "runs")
