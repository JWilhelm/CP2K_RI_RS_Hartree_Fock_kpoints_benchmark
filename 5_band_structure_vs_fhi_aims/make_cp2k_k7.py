"""make_cp2k_k7.py <0104 dir> <0041 dir> <0042 dir> <outdir> <systems>: CP2K inputs on the odd 7x7x7 Monkhorst-Pack mesh
(contains Γ, same mesh as FHI-aims k_grid 7 7 7) from the 6x6x6 inputs of the S4 runs, aug-DZVP-MOLOPT-GTH tier 1, RI 3, RS 8:
PBE_<s>_k7 (PBE start, GTH-PBE, writes the restart), PBEBS_<s>_k7 (PBE bands, GTH-PBE) and PBE0PP_<s>_k7 (HSE06 RI-RS,
GTH-PBE0 of POTENTIAL_UZH), both from the PBE_k7 restart. Only the path set (Γ-X-W-K-Γ-L-U-W-L-K, 91 points) is printed."""
import os, re, sys

d104, d41, d42, out = (os.path.abspath(x) for x in sys.argv[1:5])
os.makedirs(out, exist_ok=True)
names = []
for s in sys.argv[5:]:
    tag6, tag7 = f"{s}_aug-DZVP-t1_k6_ri3_rs8", f"{s}_aug-DZVP-t1_k7_ri3_rs8"
    for prefix, src in (("PBE", d104), ("PBEBS", d41), ("PBE0PP", d42)):
        t = open(f"{src}/{prefix}_{tag6}.inp").read()
        t, n = re.subn("MONKHORST-PACK 6 6 6", "MONKHORST-PACK 7 7 7", t)
        assert n == 1, (s, prefix)
        t = t.replace(f"{prefix}_{tag6}", f"{prefix}_{tag7}")
        t = re.sub(r"WFN_RESTART_FILE_NAME \S+", f"WFN_RESTART_FILE_NAME {out}/PBE_{tag7}-RESTART.kp", t)
        t, n = re.subn(r"        &KPOINT_SET\n          NPOINTS 1\n.*?        &END KPOINT_SET\n", "", t, flags=re.S)
        assert n == (0 if prefix == "PBE" else 1), (s, prefix, n)
        assert "_k6_" not in t, (s, prefix)
        open(f"{out}/{prefix}_{tag7}.inp", "w").write(t)
    names.append(tag7)
open(f"{out}/list_cp2k", "w").write("\n".join(names) + "\n")
print(len(names), "systems")
