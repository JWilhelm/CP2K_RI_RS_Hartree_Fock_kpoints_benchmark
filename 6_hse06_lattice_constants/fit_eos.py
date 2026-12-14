"""fit_eos.py <folder>: third-order Birch-Murnaghan fit E(V) of the HSE06 E(a) scans (fcc primitive cells,
V = a^3/4). Prints per setting: points found, a0 [A], B0 [GPa], rms fit residual [meV]; writes eos_fit.txt and
eos_points.txt (setting, a [A], E - E(a0 grid point) [meV]) into the folder."""
import glob, os, re, sys
import numpy as np

HA_EV, EVA3_GPA = 27.211386, 160.21766
folder = sys.argv[1]
settings = sorted({os.path.basename(f)[:-7] for f in glob.glob(f"{folder}/*_a0.inp")})
fits, points = [], []
for s in settings:
    rows = []
    for out in [f for f in glob.glob(f"{folder}/{s}_a*.out") if re.fullmatch(re.escape(s) + r"_a[-+0-9]+\.out", os.path.basename(f))]:
        text = open(out, errors="replace").read()
        e = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
        v = re.findall(r"CELL\| Volume \[angstrom\^3\]:\s+(\S+)", text)
        if e and v and "PROGRAM ENDED" in text and "SCF run NOT converged" not in text:
            rows.append((float(v[-1]), float(e[-1]) * HA_EV))
    rows.sort()
    if len(rows) < 5:
        print(f"{s:28s} {len(rows)} points"); continue
    V, E = np.array(rows).T
    x = V ** (-2.0 / 3.0)
    c = np.polyfit(x, E, 3)                      # BM3: E is a cubic polynomial in V^(-2/3)
    dc = np.polyder(c)
    roots = [r.real for r in np.roots(dc) if abs(r.imag) < 1e-12 and np.polyval(np.polyder(dc), r.real) > 0]
    x0 = min(roots, key=lambda r: abs(r - x.mean()))
    V0 = x0 ** -1.5
    B0 = (4.0 / 9.0) * x0 ** 3.5 * np.polyval(np.polyder(dc), x0) * EVA3_GPA   # B = V d2E/dV2 = (4/9) x^(7/2) d2E/dx2
    rms = 1000 * np.sqrt(np.mean((np.polyval(c, x) - E) ** 2))
    a0 = (4 * V0) ** (1 / 3)
    fits.append((s, len(rows), a0, B0, rms))
    Eref = E[np.argmin(abs(V - V.mean()))]
    points += [(s, (4 * v) ** (1 / 3), 1000 * (e - Eref)) for v, e in zip(V, E)]
    print(f"{s:28s} {len(rows)} points  a0 = {a0:.4f} A  B0 = {B0:6.1f} GPa  rms {rms:.3f} meV")
with open(f"{folder}/eos_fit.txt", "w") as f:
    f.write("# setting points a0[A] B0[GPa] rms[meV]\n")
    f.writelines(f"{s} {n} {a:.5f} {b:.2f} {r:.4f}\n" for s, n, a, b, r in fits)
with open(f"{folder}/eos_points.txt", "w") as f:
    f.write("# setting a[A] E-E(a0)[meV]\n")
    f.writelines(f"{s} {a:.5f} {e:.4f}\n" for s, a, e in points)
