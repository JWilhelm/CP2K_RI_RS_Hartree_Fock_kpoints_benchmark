"""fit_wurtzite.py <folder>: HSE06 a0 and c0 of the wurtzites (AlN, GaN-wz, InN) from the 5 x 3 grid
a = a0 (1 + 0.005 n), n = -2..2, times c/a = (c0/a0)(1 + 0.01 m), m = -1..1, at fixed u (make_table36.py).
Fits E(a, r) with r = c/a by a polynomial in x = a - a_centre, y = r - r_centre with the powers x^i y^j, i <= 3, j <= 2,
i + j <= 3 (9 coefficients, 15 points): the grid has five values of a but only three of r, so a cubic term in r cannot be
told apart from the linear one (a full cubic in (a, c) puts c/a 0.6 % off). Takes the minimum next to the centre. Prints a0 [A], c0 [A], c0/a0, rms fit residual [meV], and the u of the minimum of the
parabola through the energies at the centre cell with u = u0 - 0.005, u0, u0 + 0.005 next to the input u0."""
import glob, os, re, sys
import numpy as np

HA_EV = 27.211386
U_INPUT = {"AlN": 0.3818, "GaN-wz": 0.3772, "InN": 0.3796}   # Caro 2013, as in make_table36.py
folder = sys.argv[1]


def energy(out):
    """Total energy [eV] of a finished, converged run, else None."""
    if not os.path.exists(out):
        return None
    text = open(out, errors="replace").read()
    e = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
    if not e or "PROGRAM ENDED" not in text or "SCF run NOT converged" in text:
        return None
    return float(e[-1]) * HA_EV


for centre in sorted(f for w in U_INPUT for f in glob.glob(f"{folder}/{w}_*_a0.inp")):
    s = os.path.basename(centre)[:-7]
    rows = []
    for out in glob.glob(f"{folder}/{s}_a*.out"):
        name = os.path.basename(out)
        if not re.fullmatch(re.escape(s) + r"_a([-+]\d|0)(_c[-+]\d)?\.out", name):
            continue
        text = open(out, errors="replace").read()
        e = energy(out)
        a = re.findall(r"CELL\| Vector a \[angstrom\]:.*\|a\| =\s+(\S+)", text)
        c = re.findall(r"CELL\| Vector c \[angstrom\]:.*\|c\| =\s+(\S+)", text)
        if e is not None and a and c:
            rows.append((float(a[-1]), float(c[-1]), e))
    if len(rows) < 15:
        print(f"{s:28s} {len(rows)} of 15 points"); continue
    A, C, E = np.array(rows).T
    R = C / A
    ac, rc = A.mean(), R.mean()
    powers = [(i, j) for i in range(4) for j in range(3) if i + j <= 3]
    M = np.array([[(x - ac) ** i * (y - rc) ** j for i, j in powers] for x, y in zip(A, R)])
    coef, *_ = np.linalg.lstsq(M, E, rcond=None)
    d = np.zeros(2)                              # Newton steps to the stationary point next to the centre
    for _ in range(50):
        g = np.array([sum(k * i * d[0] ** (i - 1) * d[1] ** j for k, (i, j) in zip(coef, powers) if i),
                      sum(k * j * d[0] ** i * d[1] ** (j - 1) for k, (i, j) in zip(coef, powers) if j)])
        h_aa = sum(k * i * (i - 1) * d[0] ** (i - 2) * d[1] ** j for k, (i, j) in zip(coef, powers) if i > 1)
        h_rr = sum(k * j * (j - 1) * d[0] ** i * d[1] ** (j - 2) for k, (i, j) in zip(coef, powers) if j > 1)
        h_ar = sum(k * i * j * d[0] ** (i - 1) * d[1] ** (j - 1) for k, (i, j) in zip(coef, powers) if i and j)
        d -= np.linalg.solve([[h_aa, h_ar], [h_ar, h_rr]], g)
    a0, c0 = ac + d[0], (ac + d[0]) * (rc + d[1])
    rms = 1000 * np.sqrt(np.mean((M @ coef - E) ** 2))
    e_u = [energy(f"{folder}/{s}_{p}.out") for p in ("u-0.005", "a0", "u+0.005")]
    u0 = U_INPUT[s.split("_")[0]]
    u_min = "-" if None in e_u else f"{u0 - 0.0025 * (e_u[2] - e_u[0]) / (e_u[2] - 2 * e_u[1] + e_u[0]):.4f}"
    print(f"{s:28s} a0 = {a0:.4f} A  c0 = {c0:.4f} A  c0/a0 = {c0 / a0:.4f}  rms {rms:.3f} meV  "
          f"u_min {u_min} (input u0 {u0})")
