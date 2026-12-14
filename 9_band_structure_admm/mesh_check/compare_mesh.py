#!/usr/bin/env python3
"""compare_mesh.py <name> ...: largest |band energy - SCF eigenvalue| over all SCF k points, spins and bands.
SCF eigenvalues and k points (fractions of the reciprocal vectors) from <name>-*.mokp (Hartree), band energies
from <name>.bs (eV, converted with CP2K's evolt). A band k point matches an SCF k point if it equals k or -k
modulo reciprocal lattice vectors (time-reversal reduced SCF list)."""
import glob, sys
import numpy as np

EVOLT = 27.211386245988

def read_mokp(fn):
    lines = open(fn).read().splitlines()
    i = next(j for j, l in enumerate(lines) if l.startswith("# KPOINT_LIST"))
    kps = {}
    j = i + 1
    while not lines[j].startswith("#"):
        f = lines[j].split()
        kps[int(f[0])] = np.array([float(x) for x in f[1:4]])
        j += 1
    evals = {}
    for j, l in enumerate(lines):
        if l.startswith("# BEGIN_KPOINT_SPIN"):
            ikp, isp = (int(x) for x in l.split("=")[1].split())
            k = j + 2
            assert lines[k - 1].startswith("# EIGENVALUES")
            vals = []
            while not lines[k].startswith("#"):
                vals += [float(x) for x in lines[k].split()]
                k += 1
            evals[(ikp, isp)] = np.array(vals)
    return kps, evals

def read_bs(fn):
    pts = []
    cur = None
    for l in open(fn):
        if l.startswith("#  Point"):
            f = l.replace(":", " ").split()
            cur = (int(f[4]), np.array([float(x) for x in f[5:8]]), [])
            pts.append(cur)
        elif not l.startswith("#") and cur is not None and l.strip():
            cur[2].append(float(l.split()[1]) / EVOLT)
    return pts

def same(k1, k2):
    for s in (1, -1):
        d = k1 - s * k2
        if np.all(np.abs(d - np.round(d)) < 1e-6):
            return True
    return False

for name in sys.argv[1:]:
    kps, evals = read_mokp(glob.glob(f"{name}*.mokp")[0])
    bs = read_bs(f"{name}.bs")
    worst, nmatch = 0.0, 0
    for (ikp, isp), ev in evals.items():
        cand = [b for b in bs if b[0] == isp and same(b[1], kps[ikp])]
        assert cand, (name, ikp, isp)
        for b in cand:
            n = min(len(ev), len(b[2]))
            worst = max(worst, np.max(np.abs(np.array(b[2][:n]) - ev[:n])))
            nmatch += 1
    print(f"{name:28s} SCF k points {len(kps):3d}  matched band points {nmatch:4d}  max |diff| {worst:.2e} Ha")
