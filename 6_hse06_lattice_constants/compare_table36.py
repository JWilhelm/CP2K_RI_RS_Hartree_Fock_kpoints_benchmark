"""compare_table36.py <eos_fit.txt without ADMM> <eos_fit.txt ADMM2> <wurtzite fits without ADMM> <wurtzite fits ADMM2>
<outdir>: RI-RS HSE06 lattice constants of the 36 solids (make_table36.py) against the reference HSE06 values
(solids36.py). The eos_fit.txt files are written by fit_eos.py, the wurtzite files are the output of fit_wurtzite.py.
Writes table36.txt (a0 and a0 - a_ref for both runs, c0 for the wurtzites, mean, mean absolute and maximum deviation)
and lattice_table36.pdf/png (a0 - a_ref per solid, in mA)."""
import re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from solids36 import SOLIDS

plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral"], "mathtext.fontset": "stix",
                     "font.size": 9, "axes.linewidth": 0.6})
LEG = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
eos_plain, eos_admm, wz_plain, wz_admm, out = sys.argv[1:6]


def read_fits(eos_file, wz_file):
    """{solid: (a0, c0 or None)} from fit_eos.py and fit_wurtzite.py output (7 E(a) points or the 15-point grid)."""
    fits = {}
    for line in open(eos_file):
        f = line.split()
        if not line.startswith("#") and int(f[1]) == 7:
            fits[f[0].split("_aug-")[0]] = (float(f[2]), None)
    for line in open(wz_file):
        m = re.match(r"(\S+?)_aug-\S+\s+a0 = (\S+) A\s+c0 = (\S+) A", line)
        if m:
            fits[m[1]] = (float(m[2]), float(m[3]))
    return fits


runs = {"without ADMM": read_fits(eos_plain, wz_plain), "ADMM2": read_fits(eos_admm, wz_admm)}
order = sorted(SOLIDS, key=lambda s: SOLIDS[s][2][0])
lines = ["# solid structure reference a_ref c_ref | a0 a0-a_ref [mA] c0 c0-c_ref [mA] without ADMM | same with ADMM2"]
for s in order:
    structure, _, ref, source = SOLIDS[s]
    row = f"{s:7s} {structure:9s} {source.replace(' ', '_'):19s} {ref[0]:6.3f} " + (f"{ref[1]:6.3f}" if len(ref) > 1 else "     -")
    for fits in runs.values():
        if s not in fits:
            row += " |  not finished"
            continue
        a, c = fits[s]
        row += f" | {a:7.4f} {1000 * (a - ref[0]):6.1f}"
        row += f" {c:7.4f} {1000 * (c - ref[1]):6.1f}" if c is not None else "       -      -"
    lines.append(row)
for name, fits in runs.items():
    dev = [1000 * (fits[s][0] - SOLIDS[s][2][0]) for s in order if s in fits]
    lines.append(f"# {name}: {len(dev)} of {len(SOLIDS)} solids, a0 - a_ref: mean {sum(dev) / len(dev):+.1f} mA, "
                 f"mean absolute {sum(map(abs, dev)) / len(dev):.1f} mA, maximum absolute {max(map(abs, dev)):.1f} mA")
open(f"{out}/table36.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines[-2:]))

fig, ax = plt.subplots(figsize=(7.0, 2.8))
for (name, fits), marker, color in zip(runs.items(), ("o", "s"), ("black", "tab:red")):
    x = [i for i, s in enumerate(order) if s in fits]
    ax.plot(x, [1000 * (fits[order[i]][0] - SOLIDS[order[i]][2][0]) for i in x], marker, color=color, ms=4,
            mfc="none" if name == "ADMM2" else color, label=f"RI-RS HSE06, {name}")
ax.axhline(0, color="gray", lw=0.5)
ax.set_xticks(range(len(order)))
ax.set_xticklabels(order, rotation=90)
ax.set_xlim(-0.7, len(order) - 0.3)
ax.set_ylabel("$a_0-a_0^\\mathrm{ref}$ (mÅ)")
ax.set_ylim(-40, 50)
ax.yaxis.set_major_locator(MultipleLocator(10))
ax.yaxis.set_minor_locator(MultipleLocator(5))
ax.grid(axis="y", lw=0.3, color="0.85")
ax.legend(loc="lower left", **LEG)
fig.tight_layout()
fig.savefig(f"{out}/lattice_table36.pdf")
fig.savefig(f"{out}/lattice_table36.png", dpi=200)
