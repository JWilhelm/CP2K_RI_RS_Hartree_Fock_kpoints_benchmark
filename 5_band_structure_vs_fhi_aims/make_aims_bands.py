"""make_aims_bands.py <0040 folder> <outdir> <cp2k .bs dir> <k> <systems>: FHI-aims PBE and HSE06 band structures along the
path of the CP2K band-structure runs (set 1 of the .bs files: special points in fractions of the reciprocal vectors,
10 intervals per segment). Species, xc and convergence settings are copied from the S4 FHI-aims runs (0040: tight,
atomic ZORA, for_aux hydro 5 g 6.0); k grid k x k x k Gamma-centred (FHI-aims refuses k_offset with exact exchange, so
the shifted even Monkhorst-Pack mesh of CP2K cannot be used; an odd k gives the same mesh in both codes); exact exchange on the path with
exx_band_structure_version 4."""
import glob, os, re, shutil, sys

src, out, bsdir, k = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
for system in sys.argv[5:]:
    bs = glob.glob(f"{bsdir}/PBE0PP_{system}_aug-DZVP-t1_k6_ri3_rs8.bs")[0]
    special = []
    for line in open(bs):
        if line.startswith("# Set 2"):
            break
        m = re.match(r"#  Special point\s+\d+\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", line)
        if m:
            special.append((m[4], [float(x) for x in m.groups()[:3]]))
    band_lines = "".join(
        "output band " + " ".join(f"{x:.8f}" for x in k1 + k2) + f" 11 {l1} {l2}\n"
        for (l1, k1), (l2, k2) in zip(special[:-1], special[1:]))
    for xc in ("pbe", "hse06"):
        d = f"{out}/{system}_{xc}"
        os.makedirs(d, exist_ok=True)
        shutil.copy(f"{src}/{system}_{xc}/geometry.in", d)
        control = open(f"{src}/{system}_{xc}/control.in").read()
        assert "k_grid             8 8 8" in control
        control = control.replace("k_grid             8 8 8", f"k_grid             {k} {k} {k}")
        # version 1 is refused by aims (bug fixed in MR !2219, spurious band splitting); version 4 is the aims default
        control = control.replace("exx_band_structure_version 1", "exx_band_structure_version 4")
        species_start = control.index("  species")  # 'output band' belongs to the general part, before the species
        with open(f"{d}/control.in", "w") as c:
            c.write(control[:species_start] + band_lines + control[species_start:])
    print(system, len(special) - 1, "segments")
