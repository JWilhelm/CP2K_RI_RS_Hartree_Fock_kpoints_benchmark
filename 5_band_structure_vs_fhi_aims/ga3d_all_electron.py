"""ga3d_all_electron.py (run in the 0112 folder): Ga 3d level at Γ (mean of the 5 d bands), gap at Γ and sp valence band
width of GaAs, relative to the VBM: CP2K GAPW all-electron (pob-TZVP-rev2, non-relativistic) vs FHI-aims non-relativistic,
and the GTH runs vs FHI-aims scalar-relativistic (atomic ZORA). The GAPW .bs files print the Ga and As 1s energies (below
-9999.99999999 eV) as asterisks: the F14.8 field of qs_band_structure.F overflows. These two core levels are not used here
and are read as NaN."""
import os
import sys

import numpy as np

sys.path.insert(0, "scripts")
from band_readers import read_aims_path


def read_bs_gamma(path):
    """energies and occupations of the first point (Γ) of a CP2K .bs file"""
    energies, occupations = [], []
    with open(path) as f:
        for line in f:
            if line.startswith("#  Point 2 "):
                break
            if line.startswith("#") or not line.strip():
                continue
            _, energy, occupation = line.split()
            energies.append(np.nan if "*" in energy else float(energy))
            occupations.append(float(occupation))
    return np.array(energies), np.array(occupations)


def read_aims_gamma(folder):
    _, energies, occupations = read_aims_path(folder)
    return energies[0], occupations[0]


runs = [("CP2K GAPW AE pob-TZVP-rev2 nonrel PBE", read_bs_gamma, "gapw/PBEBS_GaAs_AE_pob-TZVP-rev2_k7_ri3_rs8.bs"),
        ("CP2K GAPW AE pob-TZVP-rev2 nonrel HSE06", read_bs_gamma, "gapw/PBE0PP_GaAs_AE_pob-TZVP-rev2_k7_ri3_rs8.bs"),
        ("FHI-aims nonrel PBE", read_aims_gamma, "gapw/aims_nonrel_GaAs_pbe"),
        ("FHI-aims nonrel HSE06", read_aims_gamma, "gapw/aims_nonrel_GaAs_hse06"),
        ("CP2K GTH-PBE aug-DZVP-t1 PBE", read_bs_gamma, "cp2k/PBEBS_GaAs_aug-DZVP-t1_k7_ri3_rs8.bs"),
        ("CP2K GTH-PBE0 aug-DZVP-t1 HSE06", read_bs_gamma, "cp2k/PBE0PP_GaAs_aug-DZVP-t1_k7_ri3_rs8.bs"),
        ("CP2K GTH-PBE0 aug-TZVP-t1 HSE06", read_bs_gamma, "tests/PBE0PP_GaAs_aug-TZVP-t1_k7_ri3_rs8.bs"),
        ("FHI-aims ZORA PBE", read_aims_gamma, "aims/GaAs_pbe"),
        ("FHI-aims ZORA HSE06", read_aims_gamma, "aims/GaAs_hse06")]
for name, reader, path in runs:
    if not os.path.exists(path):
        print(f"{name:42s} not run yet ({path})")
        continue
    energies, occupations = reader(path)
    n_v = int(np.sum(occupations > 1.0)) - 1
    e = energies - energies[n_v]
    print(f"{name:42s} Ga 3d {e[n_v - 8:n_v - 3].mean():8.3f}  gap(Γ) {e[n_v + 1]:6.3f}  VB width {-e[n_v - 3]:7.3f} eV")
