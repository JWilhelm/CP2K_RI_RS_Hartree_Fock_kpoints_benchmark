#!/usr/bin/env python3
"""gen_G.py <dir with 0037 and 0038 inputs copied>: GaAs (RKS, fixed occupations) and Al (smearing, RKS and UKS1) DEBUG
variants of the Si inputs: same settings, subsystem replaced; Al and GaAs with GTH-PBE pseudopotentials and SZV-MOLOPT-SR-GTH."""
import glob, os, re, sys
d = sys.argv[1]
GAAS = ("  &SUBSYS\n    &CELL\n      A 0.0 2.83 2.83\n      B 2.83 0.0 2.83\n      C 2.83 2.83 0.0\n    &END CELL\n"
        "    &COORD\n      SCALED\n      Ga 0.00 0.00 0.00\n      As 0.26 0.25 0.235\n    &END COORD\n"
        "    &KIND Ga\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q13\n    &END KIND\n"
        "    &KIND As\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q5\n    &END KIND\n  &END SUBSYS\n")
AL = ("  &SUBSYS\n    &CELL\n      A 0.0 2.86 2.86\n      B 2.86 0.0 2.86\n      C 2.86 2.86 0.0\n    &END CELL\n"
      "    &COORD\n      SCALED\n      Al 0.00 0.00 0.00\n      Al 0.52 0.49 0.47\n    &END COORD\n"
      "    &KIND Al\n      BASIS_SET SZV-MOLOPT-SR-GTH\n      POTENTIAL GTH-PBE-q3\n    &END KIND\n  &END SUBSYS\n")
names = []
for f in sorted(glob.glob(f"{d}/g*pw_*_nosoc.inp")):
    base = os.path.basename(f)[:-4]
    if "_admm" in base:
        continue
    spin, occ = base.split("_")[1:3]
    for tag, subsys, ok in (("gaas", GAAS, spin == "rks" and occ == "fixed"),
                            ("al", AL, occ == "smear" and spin in ("rks", "uks1"))):
        if not ok:
            continue
        name = f"{tag}_{base}"
        text = open(f).read()
        text = re.sub(r"  &SUBSYS\n.*?  &END SUBSYS\n", subsys, text, flags=re.S)
        text = re.sub(r"PROJECT \S+", f"PROJECT {name}", text)
        open(f"{d}/{name}.inp", "w").write(text)
        names.append(name)
print(len(names)); open(f"{d}/list_extra", "w").write("\n".join(names) + "\n")
