"""Band gaps from a CP2K band-structure file (DFT%PRINT%BAND_STRUCTURE).

Set 1: path through the special points, set 2: the SCF k mesh. A band counts as occupied when its
occupation exceeds half of the maximum occupation (2 closed shell, 1 per spin open shell).
gap = min CBM - max VBM over the k points of a set (both spins), direct = min over k of CBM(k) - VBM(k).

python3 parse_bs.py <file.bs> ...
"""

import sys


def read_sets(path):
    sets = {}
    iset = None
    point = None
    with open(path) as f:
        for line in f:
            if line.startswith("# Set"):
                iset = int(line.split()[2].rstrip(":"))
                sets.setdefault(iset, {})
            elif line.startswith("#  Point"):
                words = line.split()
                ik, spin = int(words[2]), int(words[4].rstrip(":"))
                k = tuple(float(x) for x in words[5:8])
                point = sets[iset].setdefault(ik, {"k": k, "bands": {}})["bands"].setdefault(spin, [])
            elif line.startswith("#"):
                continue
            elif line.strip() and point is not None:
                _, energy, occupation = line.split()
                point.append((float(energy), float(occupation)))
    return sets


def gaps(points):
    """(gap, k of VBM, k of CBM, direct gap, k of direct gap) of one set in eV."""
    occ_max = max(o for p in points.values() for b in p["bands"].values() for _, o in b)
    vbm, cbm, direct = (-1e9, None), (1e9, None), (1e9, None)
    for p in points.values():
        v_k, c_k = -1e9, 1e9
        for bands in p["bands"].values():
            v_k = max([v_k] + [e for e, o in bands if o > 0.5 * occ_max])
            c_k = min([c_k] + [e for e, o in bands if o <= 0.5 * occ_max])
        vbm = max(vbm, (v_k, p["k"]))
        cbm = min(cbm, (c_k, p["k"]))
        direct = min(direct, (c_k - v_k, p["k"]))
    return cbm[0] - vbm[0], vbm[1], cbm[1], direct[0], direct[1]


def band_gaps(path):
    """{'path': gaps of set 1, 'mesh': gaps of set 2, 'all': gaps over both sets}"""
    sets = read_sets(path)
    result = {name: gaps(sets[i]) for name, i in (("path", 1), ("mesh", 2)) if i in sets}
    merged = {(i, ik): p for i in sets for ik, p in sets[i].items()}
    result["all"] = gaps(merged)
    return result


if __name__ == "__main__":
    for path in sys.argv[1:]:
        for name, (g, kv, kc, d, kd) in band_gaps(path).items():
            print(f"{path} {name:4s} gap {g:8.4f} eV  VBM {kv}  CBM {kc}  direct {d:8.4f} eV at {kd}")
