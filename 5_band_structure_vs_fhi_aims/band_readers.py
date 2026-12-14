"""Band energies along the path: CP2K .bs files (set 1) and FHI-aims band100N.out files."""
import glob

import numpy as np


def read_cp2k_path(path):
    """k points (fractions of the reciprocal vectors), eigenvalues [k, band] (eV) and occupations of set 1 of a .bs file"""
    ks, energies, occupations = [], [], []
    with open(path) as f:
        for line in f:
            if line.startswith("# Set 2"):
                break
            if line.startswith("#  Point"):
                ks.append([float(x) for x in line.split()[5:8]])
                energies.append([])
                occupations.append([])
            elif not line.startswith("#") and line.strip() and ks:
                _, e, o = line.split()
                energies[-1].append(float(e))
                occupations[-1].append(float(o))
    return np.array(ks), np.array(energies), np.array(occupations)


def read_aims_path(folder):
    """the same for the band100N.out files of FHI-aims; the first point of each further segment repeats the last one"""
    ks, energies, occupations = [], [], []
    for i, path in enumerate(sorted(glob.glob(f"{folder}/band1*.out"))):
        data = np.loadtxt(path)
        data = data if i == 0 else data[1:]
        ks.append(data[:, 1:4])
        occupations.append(data[:, 4::2])
        energies.append(data[:, 5::2])
    return np.vstack(ks), np.vstack(energies), np.vstack(occupations)
