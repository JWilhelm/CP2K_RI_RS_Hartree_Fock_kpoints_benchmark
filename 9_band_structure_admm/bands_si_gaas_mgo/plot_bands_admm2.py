"""plot_bands_admm2.py <run_dir> <ref_dir> <outdir>: HSE06 band structures of Si, GaAs and MgO along Γ-X-W-K-Γ-L-U-W-L-K,
RI-RS HFX without ADMM (<run_dir>/NOADMM_<s>.bs) and with ADMM2 (<run_dir>/ADMM2_<s>.bs, AUX_FIT admm-dzp-q<N>),
GTH-PBE0 potentials, aug-DZVP-MOLOPT-GTH tier 1, Monkhorst-Pack 7x7x7. The valence-band maximum of each run is set to 0.
Also checks that NOADMM_<s>.bs equals the band structure of the same input before this change
(<ref_dir>/PBE0PP_<s>_aug-DZVP-t1_k7_ri3_rs8.bs). Writes bands_hse06_admm2.png/.pdf and band_numbers.txt."""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator

from band_readers import read_cp2k_path

run_dir, ref_dir, out = sys.argv[1:4]
SYSTEMS = ["Si", "GaAs", "MgO"]
WINDOW = {"Si": (-15, 10), "GaAs": (-20, 10), "MgO": (-10, 20)}
STYLE = {"NOADMM": dict(color="black", ls="-", lw=0.9), "ADMM2": dict(color="#b2182b", ls=(0, (3, 2)), lw=0.9)}


def reciprocal_vectors(inp):
    text = open(inp).read()
    cell = np.array([[float(x) for x in re.search(rf"^\s+{v}\s+(.+)$", text, re.M).group(1).split()] for v in "ABC"])
    return 2 * np.pi * np.linalg.inv(cell).T


def vbm_and_numbers(energies, occupations):
    n_v = int(np.sum(occupations[0] > 1.0)) - 1
    vbm = energies[:, n_v].max()
    e = energies - vbm
    return e, n_v, {"gap at Γ": e[0, n_v + 1] - e[0, n_v], "gap on path": e[:, n_v + 1].min(),
                    "lowest valence band at Γ": e[0, 0]}


plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 10, "axes.linewidth": 0.6})
fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.9))
lines_out = []
for panel, (system, ax) in enumerate(zip(SYSTEMS, axes)):
    b = reciprocal_vectors(f"{run_dir}/NOADMM_{system}.inp")
    curves = {v: read_cp2k_path(f"{run_dir}/{v}_{system}.bs") for v in STYLE}
    k_ref, e_ref, _ = read_cp2k_path(f"{ref_dir}/PBE0PP_{system}_aug-DZVP-t1_k7_ri3_rs8.bs")
    assert np.allclose(curves["NOADMM"][0], k_ref, atol=1e-8)
    unchanged = np.max(np.abs(curves["NOADMM"][1] - e_ref))
    x = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(k_ref @ b, axis=0), axis=1))])
    numbers = {}
    for v, (k, energies, occupations) in curves.items():
        e, n_v, numbers[v] = vbm_and_numbers(energies, occupations)
        ax.plot(x, e, zorder=3 if v == "ADMM2" else 2, **STYLE[v])
        if v == "NOADMM":
            e_no = e
        else:
            e_ad = e
    max_diff_occ = np.max(np.abs(e_no[:, :n_v + 1] - e_ad[:, :n_v + 1]))
    max_diff_cb = np.max(np.abs(e_no[:, n_v + 1:n_v + 5] - e_ad[:, n_v + 1:n_v + 5]))
    special = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
    labels = ["Γ", "X", "W", "K", "Γ", "L", "U", "W", "L", "K"]
    for i in special[1:-1]:
        ax.axvline(x[i], color="0.6", lw=0.5, zorder=1)
    ax.axhline(0, color="0.6", lw=0.5, ls=":", zorder=1)
    ax.set_xticks([x[i] for i in special], labels, fontsize=8)
    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(*WINDOW[system])
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.tick_params(axis="x", length=0)
    ax.tick_params(axis="y", which="both", direction="in")
    if panel == 0:
        ax.set_ylabel(r"$E - E_\mathrm{VBM}$ (eV)")
    ax.text(0.0, 1.015, f"({'abc'[panel]}) {system}", transform=ax.transAxes, ha="left", va="bottom")
    lines_out.append(f"{system}: no ADMM before vs after this change, max |diff| {unchanged:.2e} eV (91 k points, all bands)")
    for name in numbers["NOADMM"]:
        a, d = numbers["NOADMM"][name], numbers["ADMM2"][name]
        lines_out.append(f"  {name:26s} no ADMM {a:9.3f}  ADMM2 {d:9.3f}  diff {1000 * (d - a):+6.0f} meV")
    lines_out.append(f"  max |ADMM2 - no ADMM| occupied bands {1000 * max_diff_occ:6.0f} meV, "
                     f"lowest 4 conduction bands {1000 * max_diff_cb:6.0f} meV")
handles = [Line2D([], [], **STYLE[v]) for v in STYLE]
# MgO has no bands between the valence-band maximum (0 eV) and the conduction-band minimum (6 eV)
axes[2].legend(handles, ["no ADMM", "ADMM2"], loc="center", bbox_to_anchor=(0.5, 0.43), ncol=2, frameon=True,
               fancybox=False, edgecolor="black", facecolor="white", framealpha=1, fontsize=8, handlelength=1.8,
               columnspacing=1.0, borderpad=0.3)
fig.tight_layout(w_pad=0.6)
os.makedirs(out, exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(f"{out}/bands_hse06_admm2.{ext}", dpi=300)
open(f"{out}/band_numbers.txt", "w").write("\n".join(lines_out) + "\n")
print("\n".join(lines_out))
