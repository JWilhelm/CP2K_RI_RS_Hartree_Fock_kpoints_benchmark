#!/usr/bin/env python3
"""Gap opening by exact exchange (HSE06 gap - PBE gap of the same code), CP2K RI-RS minus FHI-aims, for the solids of
gaps_all_solids.txt marked 'yes'. CP2K HSE06 once with GTH-PBE and once with GTH-PBE0 pseudopotentials.

python3 compare_hse06_fhi_aims.py > compare_output.txt
"""
rows = []
for line in open("gaps_all_solids.txt"):
    if line.startswith("#"):
        continue
    f = line.split()
    if f[7] != "yes":
        continue
    solid, aims_pbe, aims_hse, cp2k_pbe, hse_gth_pbe, hse_gth_pbe0 = f[0], *map(float, f[2:7])
    open_aims = aims_hse - aims_pbe
    rows.append((solid, open_aims, hse_gth_pbe - cp2k_pbe - open_aims, hse_gth_pbe0 - cp2k_pbe - open_aims))

print("gap opening = HSE06 gap - PBE gap [eV]; columns: FHI-aims opening, CP2K minus FHI-aims with GTH-PBE / GTH-PBE0")
print(f"{'solid':8s} {'aims':>6s} {'GTH-PBE':>8s} {'GTH-PBE0':>9s}")
for solid, o, d, d0 in rows:
    print(f"{solid:8s} {o:6.2f} {d:+8.2f} {d0:+9.2f}")
for name, i in (("GTH-PBE ", 2), ("GTH-PBE0", 3)):
    d = [r[i] for r in rows]
    print(f"CP2K - FHI-aims, {name}: N = {len(d)}, mean {sum(d) / len(d):+.3f} eV, "
          f"mean absolute deviation {sum(map(abs, d)) / len(d):.3f} eV, largest {max(d, key=abs):+.2f} eV")
