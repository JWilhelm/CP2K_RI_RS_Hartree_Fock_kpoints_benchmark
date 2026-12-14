"""plot_bands.py <run_dir> <k> <outdir>: band structures of Si, GaAs, MgO, NaCl along
Γ-X-W-K-Γ-L-U-W-L-K, CP2K (RI-RS HSE06 with GTH-PBE0 potentials, PBE with GTH-PBE potentials, basis of each solid in
CP2K_BASIS, Monkhorst-Pack k x k x k; files in <run_dir>/cp2k or <run_dir>/tests) against FHI-aims (<run_dir>/aims:
all-electron, tight, k x k x k Γ-centred), PBE and HSE06. The valence-band maximum of each code and functional is set to 0.
Writes bands_cp2k_vs_aims.png/.pdf and band_numbers.txt (gaps and band widths)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator

from band_readers import read_aims_path, read_cp2k_path

run_dir, k_mesh, out = sys.argv[1:4]
aims_dir = f"{run_dir}/aims"
# CP2K basis and folder of each solid: MgO needs aug-TZVP-MOLOPT-GTH tier 1 for its conduction bands (with aug-DZVP-MOLOPT-GTH
# tier 1 the lowest conduction band at X is 0.7 eV too high in PBE and HSE06)
CP2K_BASIS = {"Si": ("cp2k", "aug-DZVP-t1"), "GaAs": ("cp2k", "aug-DZVP-t1"), "MgO": ("tests", "aug-TZVP-t1"),
              "NaCl": ("cp2k", "aug-DZVP-t1")}
SYSTEMS = ["Si", "GaAs", "MgO", "NaCl"]
# energy window of each panel (eV, relative to the VBM)
WINDOW = {"Si": (-13, 8), "GaAs": (-14, 8), "MgO": (-8, 16), "NaCl": (-8, 12)}
COLOUR = {"HSE06": "#b2182b", "PBE": "#2166ac"}


def reciprocal_vectors(geometry):
    cell = np.array([[float(x) for x in line.split()[1:4]] for line in open(geometry) if line.startswith("lattice_vector")])
    return 2 * np.pi * np.linalg.inv(cell).T


def band_numbers(system, energies, occupations):
    """gaps and band widths in eV; bands are counted from the highest occupied band n_v downwards"""
    n_v = int(np.sum(occupations[0] > 1.0)) - 1
    vbm = energies[:, n_v].max()
    e = energies - vbm
    numbers = {"gap at Γ": e[0, n_v + 1] - e[0, n_v],
               "gap on path": e[:, n_v + 1].min(),
               "width of lowest conduction band": e[:, n_v + 1].max() - e[:, n_v + 1].min()}
    if system in ("Si", "GaAs"):
        numbers["valence band width (4 sp bands)"] = -e[:, n_v - 3].min()
    else:
        numbers["anion p band width"] = -e[:, n_v - 2].min()
        numbers["anion s band at Γ"] = e[0, n_v - 3]
    if system == "GaAs":
        numbers["Ga 3d bands at Γ (mean of 5)"] = e[0, n_v - 8:n_v - 3].mean()
    numbers["splitting of the VBM at Γ"] = e[0, n_v] - e[0, n_v - 2]
    return e, numbers


plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 9, "axes.linewidth": 0.6})
fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.6))
lines_out = []
for panel, (system, ax) in enumerate(zip(SYSTEMS, axes.flat)):
    b = reciprocal_vectors(f"{aims_dir}/{system}_hse06/geometry.in")
    curves = {}
    folder, basis = CP2K_BASIS[system]
    for method, label, path in (("HSE06", "CP2K", f"{run_dir}/{folder}/PBE0PP_{system}_{basis}_k{k_mesh}_ri3_rs8.bs"),
                                ("PBE", "CP2K", f"{run_dir}/{folder}/PBEBS_{system}_{basis}_k{k_mesh}_ri3_rs8.bs")):
        curves[(label, method)] = read_cp2k_path(path)
    for method in ("HSE06", "PBE"):
        curves[("FHI-aims", method)] = read_aims_path(f"{aims_dir}/{system}_{method.lower()}")
    k_ref = curves[("CP2K", "HSE06")][0]
    for key, (k, _, _) in curves.items():
        assert np.allclose(k, k_ref, atol=1e-6), (system, key)
    x = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(k_ref @ b, axis=0), axis=1))])
    numbers = {}
    for (label, method), (_, energies, occupations) in curves.items():
        e, numbers[(label, method)] = band_numbers(system, energies, occupations)
        ax.plot(x, e, color=COLOUR[method], lw=0.9 if method == "HSE06" else 0.7,
                ls="-" if label == "CP2K" else (0, (3, 2)), zorder=3 if method == "HSE06" else 2)
    special = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
    labels = ["Γ", "X", "W", "K", "Γ", "L", "U", "W", "L", "K"]
    for i in special[1:-1]:
        ax.axvline(x[i], color="0.6", lw=0.5, zorder=1)
    ax.axhline(0, color="0.6", lw=0.5, ls=":", zorder=1)
    ax.set_xticks([x[i] for i in special], labels)
    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(*WINDOW[system])
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.tick_params(axis="x", length=0)
    ax.tick_params(axis="y", which="both", direction="in")
    if panel % 2 == 0:
        ax.set_ylabel(r"$E - E_\mathrm{VBM}$ (eV)")
    ax.text(0.0, 1.015, f"({'abcd'[panel]}) {system}",
            transform=ax.transAxes, ha="left", va="bottom")
    lines_out.append(f"{system} (CP2K basis {basis})")
    for name in numbers[("CP2K", "HSE06")]:
        row = f"  {name:34s}"
        for method in ("HSE06", "PBE"):
            c, a = numbers[("CP2K", method)][name], numbers[("FHI-aims", method)][name]
            row += f" | {method:5s} CP2K {c:8.3f} aims {a:8.3f} diff {1000 * (c - a):+7.0f} meV"
        lines_out.append(row)
handles = [Line2D([], [], color=COLOUR[m], ls="-" if c == "CP2K" else (0, (3, 2)), lw=0.9)
           for m in ("HSE06", "PBE") for c in ("CP2K", "FHI-aims")]
names = ["CP2K HSE06 (RI-RS)", "FHI-aims HSE06", "CP2K PBE", "FHI-aims PBE"]
# NaCl: no bands between the Cl 3s band (-12 eV) and the Cl 3p bands (above -3 eV)
axes[1, 1].legend(handles, names, loc="lower center", frameon=True, fancybox=False, edgecolor="black",
                  facecolor="white", framealpha=1, fontsize=8, ncol=2)
fig.tight_layout(h_pad=1.2, w_pad=1.0)
os.makedirs(out, exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(f"{out}/bands_cp2k_vs_aims.{ext}", dpi=300)
open(f"{out}/band_numbers.txt", "w").write("\n".join(lines_out) + "\n")
print("\n".join(lines_out))
