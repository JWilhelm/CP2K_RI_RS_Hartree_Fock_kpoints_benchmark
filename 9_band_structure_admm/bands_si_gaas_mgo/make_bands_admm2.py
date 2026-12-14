#!/usr/bin/env python3
"""make_bands_admm2.py <0112 cp2k dir> <outdir>: HSE06 RI-RS band structures of Si, GaAs, MgO on the
Γ-X-W-K-Γ-L-U-W-L-K path (91 points), Monkhorst-Pack 7x7x7, GTH-PBE0, aug-DZVP-MOLOPT-GTH tier 1, from the
inputs PBE0PP_<s>_aug-DZVP-t1_k7_ri3_rs8.inp of 0112: NOADMM_<s> (unchanged input, new binary) and ADMM2_<s>
(ADMM2, AUX_FIT admm-dzp-q<N> of BASIS_ADMM_UZH)."""
import os, re, sys

src, out = (os.path.abspath(x) for x in sys.argv[1:3])
os.makedirs(out, exist_ok=True)
ADMM = """    &AUXILIARY_DENSITY_MATRIX_METHOD
      ADMM_TYPE ADMM2
    &END AUXILIARY_DENSITY_MATRIX_METHOD
"""
for s in ("Si", "GaAs", "MgO"):
    tag = f"{s}_aug-DZVP-t1_k7_ri3_rs8"
    t = open(f"{src}/PBE0PP_{tag}.inp").read()
    for variant in ("NOADMM", "ADMM2"):
        u = t.replace(f"PBE0PP_{tag}", f"{variant}_{s}")
        if variant == "ADMM2":
            u, n = re.subn(r"(    POTENTIAL_FILE_NAME POTENTIAL_UZH\n)",
                           r"    BASIS_SET_FILE_NAME BASIS_ADMM_UZH\n\1", u)
            assert n == 1
            u, n = re.subn(r"(    SORT_BASIS EXP\n)", lambda m: m.group(1) + ADMM, u)
            assert n == 1
            u, n = re.subn(r"( +)BASIS_SET aug-DZVP-MOLOPT-GTH-(q\d+)-tier-1\n",
                           lambda m: m.group(0) + f"{m.group(1)}BASIS_SET AUX_FIT admm-dzp-{m.group(2)}\n", u)
            assert n == 2 or (s == "Si" and n == 1), (s, n)
        open(f"{out}/{variant}_{s}.inp", "w").write(u)
print("done")
