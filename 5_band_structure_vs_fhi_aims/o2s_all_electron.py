"""o2s_all_electron.py (run in the 0112 folder): O 2s level of MgO at Γ relative to the VBM, PBE and HSE06, and its shift by
exact exchange (HSE06 - PBE): CP2K GAPW all-electron (pob-TZVP-rev2, non-relativistic, runtime_G7) vs FHI-aims
non-relativistic, and the GTH runs (aug-TZVP-MOLOPT-GTH tier 1) vs FHI-aims scalar-relativistic (atomic ZORA)."""
import sys
import numpy as np
sys.path.insert(0, "scripts")
from band_readers import read_aims_path, read_cp2k_path


def o2s_and_gap(k, energies, occupations):
    n_v = int(np.sum(occupations[0] > 1.0)) - 1
    e = energies[0] - energies[:, n_v].max()
    return e[n_v - 3], e[n_v + 1]


pairs = [("CP2K GAPW AE pob-TZVP-rev2 nonrel", read_cp2k_path, "gapw_mgo/PBEBS_MgO_AE_pob-TZVP-rev2_k7_ri3_rs8.bs",
          "gapw_mgo/PBE0PP_MgO_AE_pob-TZVP-rev2_k7_ri3_rs8.bs"),
         ("FHI-aims nonrel", read_aims_path, "gapw_mgo/aims_nonrel_MgO_pbe", "gapw_mgo/aims_nonrel_MgO_hse06"),
         ("CP2K GTH aug-TZVP-t1", read_cp2k_path, "tests/PBEBS_MgO_aug-TZVP-t1_k7_ri3_rs8.bs",
          "tests/PBE0PP_MgO_aug-TZVP-t1_k7_ri3_rs8.bs"),
         ("FHI-aims ZORA", read_aims_path, "aims/MgO_pbe", "aims/MgO_hse06")]
for name, reader, pbe, hse in pairs:
    (s_p, g_p), (s_h, g_h) = o2s_and_gap(*reader(pbe)), o2s_and_gap(*reader(hse))
    print(f"{name:36s} O 2s PBE {s_p:8.3f} HSE06 {s_h:8.3f} shift {s_h - s_p:7.3f} eV | gap(Γ) PBE {g_p:6.3f} HSE06 {g_h:6.3f}")
