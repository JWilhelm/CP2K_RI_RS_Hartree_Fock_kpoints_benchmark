# Benchmarks: Hartree-Fock and hybrid exchange with k-points from RI-RS in CP2K

This repository holds the inputs, scripts and result tables for a CP2K pull request that adds Hartree-Fock and hybrid
exchange (PBE0, HSE06) for k-point calculations. The exchange is computed with the real-space resolution of the
identity (RI-RS) that GW and RPA in CP2K already use. The input section is `DFT%XC%HF%RI_RS`; the pull request
contains the exchange matrix in the SCF, the energy, the forces and the stress.

## Main results

1. **HSE06 band gaps agree with all-electron FHI-aims.** For 31 solids the opening of the gap by exact exchange
   (HSE06 gap minus PBE gap) differs from FHI-aims by at most 0.04 eV (mean absolute deviation 0.018 eV) when GTH-PBE0
   pseudopotentials are used.
2. **Forces and stress agree with finite differences of the energy.** 268 of 272 DEBUG runs end normally; the other 4
   stop on purpose with an error message for a combination that is not implemented.
3. **The quadrature for d_lP converges with EPS_FILTER.** The largest stress error of the 272 runs (9.7 bar, GaAs,
   `D_LP_COMPUTATION NUMERIC`) falls to 0.05 bar when EPS_FILTER is tightened from 10⁻⁶ to 10⁻⁸.
4. **Si₆₄ with a 4×4×4 k mesh:** HSE06 energy, forces and stress take 3 910 s on 4 nodes (before the load balancing of the d_lP forces; new timings follow).
5. **Band structures agree with FHI-aims.** Si, GaAs, MgO and NaCl at 7×7×7: the HSE06 gaps differ by at most 54 meV, the gap opening by exact exchange by at most 30 meV.
6. **HSE06 lattice constants agree with FHI-aims and VASP.** For 36 solids the lattice constant differs from the
   published HSE06 value by 0.010 Å on average (mean absolute deviation; at most 0.033 Å); with ADMM2 by 0.015 Å (at
   most 0.041 Å).

| Folder | Content |
|---|---|
| `1_hse06_band_gaps/` | HSE06 and PBE band gaps of 39 solids, CP2K against FHI-aims |
| `2_debug_forces_stress/` | 272 runs: analytic forces and stress against finite differences |
| `3_gaas_quadrature_eps_filter/` | GaAs: stress error against EPS_FILTER, and a check of the plane-wave cutoff |
| `4_si64_timing/` | Si₆₄ timing on 1 and 4 nodes |
| `5_band_structure_vs_fhi_aims/` | HSE06 and PBE band structures of Si, GaAs, MgO and NaCl, CP2K against FHI-aims |
| `6_hse06_lattice_constants/` | HSE06 lattice constants of 36 solids, with and without ADMM2, against FHI-aims and VASP |
| `7_comparison_ri_hfxk/` | RI-RS against RI-HFXk (`&HF%RI`): time, memory and energy for Si, GaAs, MgO and Si₈ |
| `8_hse06_soc_forces/` | HSE06 + perturbative spin-orbit coupling: forces and stress against finite differences (follow-up pull request) |
| `9_band_structure_admm/` | Band structure (`BAND_STRUCTURE`) with ADMM2, ADMMQ, ADMMP, ADMMS: band energies at the SCF k points against the SCF eigenvalues, HSE06 bands of Si, GaAs, MgO with and without ADMM2 (follow-up pull request) |

## 1. HSE06 band gaps against FHI-aims (`1_hse06_band_gaps/`)

**Result.** Compared is the gap opening, HSE06 gap minus PBE gap of the same code, so that differences of the PBE gap
(basis set, pseudopotential) drop out and the exact exchange is tested.

| CP2K minus FHI-aims, gap opening, 31 solids | mean | mean absolute deviation | largest |
|---|---|---|---|
| HSE06 with GTH-PBE pseudopotentials | −0.066 eV | 0.071 eV | −0.20 eV |
| HSE06 with GTH-PBE0 pseudopotentials | −0.005 eV | 0.018 eV | −0.04 eV |

With GTH-PBE pseudopotentials the solids with d electrons in the valence (ZnS, ZnSe, ZnTe, CdS, CdSe, CdTe, GaN in
both structures, GaAs) open the gap 0.13 to 0.20 eV too little. With GTH-PBE0 pseudopotentials the deviation is at
most 0.04 eV for all 31 solids. The deficit therefore comes from using pseudopotentials generated with PBE together
with exact exchange, not from RI-RS.

| Solid | FHI-aims gap opening (eV) | CP2K − FHI-aims, GTH-PBE (eV) | CP2K − FHI-aims, GTH-PBE0 (eV) |
|---|---|---|---|
| ZnS | 1.13 | −0.16 | +0.02 |
| ZnSe | 0.98 | −0.19 | +0.02 |
| ZnTe | 0.89 | −0.20 | −0.01 |
| CdS | 0.91 | −0.15 | +0.04 |
| CdSe | 0.81 | −0.19 | +0.02 |
| CdTe | 0.75 | −0.20 | +0.00 |
| GaN (zinc blende) | 1.20 | −0.14 | +0.01 |
| GaN (wurtzite) | 1.23 | −0.13 | +0.01 |
| GaAs | 0.79 | −0.14 | −0.01 |

The table of all 39 solids (experiment, FHI-aims PBE and HSE06, CP2K PBE, CP2K HSE06 with both pseudopotentials) is
`gaps_all_solids.txt`. `compare_hse06_fhi_aims.py` reads only that table; its output for all 31 solids is
`compare_output.txt`.

**How the set was chosen.** The set is all 41 solids of the HSE06 band-gap table of A. J. Garza and G. E. Scuseria,
"Predicting Band Gaps with Hybrid Density Functionals", J. Phys. Chem. Lett. 7, 4165 (2016), fixed before any run.

- FeO and CoO were removed: their HSE06 SCF did not converge to the antiferromagnetic ground state. This is a
  symmetry-breaking problem of the minority-spin d electron in the spin-polarised SCF and is unrelated to the exchange
  code; it is handled in a separate project on magnetic SCF convergence. This leaves 39 solids.
- 31 of the 39 solids are in the gap-opening comparison. The other 8 are listed in `gaps_all_solids.txt` with the
  reason:
  - Ge, GaSb, InAs, InSb, InN: metallic in PBE (FHI-aims PBE gap below 0.05 eV), so the gap opening is not defined.
  - NiO, MnO, VO₂: no FHI-aims reference run.

**Structures.** Experimental structures, as in Garza and Scuseria. `test_set.py` holds all structures with their
source: 35 of the 41 are taken from the Supporting Information of J. M. Crowley, J. Tahir-Kheli and W. A. Goddard III,
"Resolution of the Band Gap Prediction Problem for Materials Design", J. Phys. Chem. Lett. 7, 1198 (2016);
`test_set.py` documents the source of the six remaining lattice constants (MgS, MgSe, BAs, BaS, BaSe, BaTe).

**Settings.**

- CP2K: aug-DZVP-MOLOPT-GTH tier 1 basis, 6×6×6 k mesh (wurtzite 6×6×4), RI-RS with `RI_AO_RATIO 3`,
  `RS_AO_RATIO 8`, `EPS_FILTER 1.0E-10`.
- FHI-aims: all-electron, "tight" species defaults, 8×8×8 k mesh (wurtzite 6×6×4).

**Files.**

| File or folder | Content |
|---|---|
| `gaps_all_solids.txt` | table of all 39 solids |
| `compare_hse06_fhi_aims.py`, `compare_output.txt` | gap opening and statistics for the 31 solids |
| `cp2k_pbe_gth-pbe/` | 39 inputs, PBE band structures (`PBEBS_*`) |
| `cp2k_hse06_gth-pbe/` | 78 inputs: `PBE_*` is the PBE run that writes the wavefunction, the input without prefix is the HSE06 run restarting from it |
| `cp2k_hse06_gth-pbe0/` | 39 inputs (`PBE0PP_*`), HSE06 with GTH-PBE0 pseudopotentials from `POTENTIAL_UZH`, restarting from the same PBE wavefunction |
| `fhi_aims_inputs.tar.gz` | `control.in` and `geometry.in` of 36 solids, each for PBE and HSE06 (72 runs) |
| `fhi_aims_gaps.txt` | FHI-aims gaps of the 72 runs |
| `make_aims.py` | writes the FHI-aims inputs from `test_set.py` |
| `test_set.py` | structures, experimental gaps and structure source of the 41 solids |
| `parse_bs.py` | reads the gap from a CP2K band-structure file |

Input file names: `aug-DZVP-t1` = aug-DZVP-MOLOPT-GTH tier 1, `k6` = 6×6×6 k mesh, `ri3` = `RI_AO_RATIO 3`,
`rs8` = `RS_AO_RATIO 8`.

## 2. Forces and stress against finite differences (`2_debug_forces_stress/`)

Each run is a CP2K `RUN_TYPE DEBUG` calculation: the analytic forces and the analytic stress are compared with
finite differences of the energy (displacement `DX 0.001`). ADMM is the auxiliary density matrix method.

**Result.** 268 of 272 runs end normally. The numbers are the largest difference between analytic and numerical value
within each group (forces in a.u. = Hartree/Bohr).

| Group | Runs ended normally | Largest force difference (a.u.) | Largest stress difference (bar) |
|---|---|---|---|
| Si, without ADMM | 72 of 72 | 1.0·10⁻⁶ | 5.95 |
| HI with spin-orbit coupling, without ADMM | 16 of 20 | 6.2·10⁻⁶ | 1.90 |
| Al with smearing, without ADMM | 24 of 24 | 6.8·10⁻⁷ | 5.24 |
| GaAs, without ADMM, d_lP ANALYTIC | 6 of 6 | 2.3·10⁻⁵ | 0.66 |
| GaAs, without ADMM, d_lP NUMERIC | 6 of 6 | 2.3·10⁻⁵ | 9.67 |
| Si with ADMM | 144 of 144 | 3.2·10⁻⁶ | 0.28 (96 runs; 48 runs forces only) |
| All | 268 of 272 | | |

- **The 4 runs that do not end normally** are the four HI runs with HSE06 and `DFT%SOC%METHOD PERTURBATIVE`
  (`gpw_rks_fixed_hse06_analytic_socpert`, `gpw_rks_fixed_hse06_numeric_socpert`,
  `gapw_rks_fixed_hse06_analytic_socpert`, `gapw_rks_fixed_hse06_numeric_socpert`). They stop on purpose with the
  error message "Forces and stress of DFT%SOC%METHOD PERTURBATIVE are not implemented with the XWPBE functional"
  (the table cuts the message after 110 characters).
- **GaAs force differences with GPW** (1.3·10⁻⁵ a.u. for HSE06, 2.3·10⁻⁵ a.u. for PBE0) come from the plane-wave grid
  of the semilocal part, not from the exact exchange: plain PBE without exact exchange shows 1.9·10⁻⁵ a.u. at
  `CUTOFF 200`, and at `CUTOFF 400` the difference is 4·10⁻⁸ a.u. for PBE and 7·10⁻⁸ a.u. for PBE0 (folder 3,
  `debug_lines_cutoff_check.txt`). GaAs with Hartree-Fock only (no semilocal part) and GaAs with GAPW agree to
  9·10⁻⁸ a.u. at `CUTOFF 200`.
- **GaAs stress with d_lP NUMERIC** (2.2 to 9.7 bar) is the error of the quadrature at `EPS_FILTER 1.0E-6`; see
  folder 3.
- **HI with self-consistent spin-orbit coupling, Hartree-Fock, d_lP NUMERIC:** the differences fall with EPS_FILTER:
  6.2·10⁻⁶ a.u. and 1.90 bar at 10⁻⁶, 5.8·10⁻⁷ a.u. and 0.12 bar at 10⁻⁸, 1.2·10⁻⁷ a.u. and 0.01 bar at 10⁻¹⁰
  (`gpw_rks_fixed_hf_numeric_socscf`, `..._eps8`, `..._eps10`).
- **48 ADMM runs test forces only:** ADMMP and ADMMS with UKS, because CP2K has the stress of these two ADMM variants
  only for spin-restricted calculations.

**How the runs were chosen.** The runs are all combinations of the options below that CP2K allows; none was removed
afterwards.

- Without ADMM, Si (72 runs): GPW or GAPW; RKS, UKS with multiplicity 1, UKS with multiplicity 3; fixed occupations or
  Fermi-Dirac smearing; Hartree-Fock, PBE0 or HSE06; `D_LP_COMPUTATION` ANALYTIC or NUMERIC.
- Without ADMM, HI with spin-orbit coupling (20 runs): CP2K allows spin-orbit coupling only with RKS and fixed
  occupations, and the self-consistent method only with GPW. Perturbative: GPW or GAPW, three functionals, ANALYTIC or
  NUMERIC (12 runs). Self-consistent: GPW, three functionals, ANALYTIC or NUMERIC (6 runs), plus the two runs with
  tighter EPS_FILTER named above.
- Without ADMM, GaAs (12 runs, RKS, fixed occupations) and Al (24 runs, smearing, RKS and UKS with multiplicity 1):
  the Si inputs with the solid replaced, for GPW or GAPW, three functionals, ANALYTIC or NUMERIC.
- With ADMM, Si (144 runs): the 36 combinations of GPW or GAPW, the three spin settings, fixed occupations or smearing
  and the three functionals (d_lP ANALYTIC), each with ADMM2, ADMMP, ADMMQ and ADMMS.

**Settings.** Two atoms per cell (Si, GaAs, Al: moved off their symmetric positions); SZV-MOLOPT-SR-GTH basis (with ADMM:
DZVP-MOLOPT-SR-GTH and the auxiliary basis admm-dzp), 3×3×3 k mesh, `CUTOFF 200`, `EPS_FILTER 1.0E-6`.

**Files.**

| File or folder | Content |
|---|---|
| `table_without_admm.txt` (128 runs), `table_with_admm.txt` (144 runs) | one line for each run: SCF steps, largest force difference `dF` (a.u.), largest stress difference `dpv` (a.u. and bar), or the error message |
| `debug_lines_without_admm.txt`, `debug_lines_with_admm.txt` | the DEBUG lines of each output, one block for each run starting with `=== name` |
| `inputs/` | the 272 inputs |
| `make_matrix.py`, `make_gaas_al_inputs.py` | write the inputs |
| `parse_debug.py` | writes the tables from the outputs |
| `farm_debug.sbatch` | runs the inputs, 16 at a time on one node |

Run names: `gpw`/`gapw`; `rks`/`uks1`/`uks3` (UKS with multiplicity 1 or 3); `fixed`/`smear` (occupations);
`hf`/`pbe0`/`hse06`; `analytic`/`numeric` (`D_LP_COMPUTATION`); `nosoc`/`socpert`/`socscf` (no spin-orbit coupling,
perturbative, self-consistent); `admm2`/`admmp`/`admmq`/`admms`; prefix `gaas_` or `al_` for GaAs and Al.

## 3. GaAs: quadrature for d_lP against EPS_FILTER (`3_gaas_quadrature_eps_filter/`)

**Result.** GaAs, Hartree-Fock, GPW, SZV-MOLOPT-SR-GTH basis, 3×3×3 k mesh, DEBUG runs as in folder 2. The table shows
the largest difference between analytic stress and finite differences.

| EPS_FILTER | Stress difference, d_lP NUMERIC (bar) | Stress difference, d_lP ANALYTIC (bar) |
|---|---|---|
| 10⁻⁶ | 9.67 | 0.08 |
| 10⁻⁷ | 0.66 | not run |
| 10⁻⁸ | 0.05 | 0.11 |
| 10⁻⁹ | 0.10 | 0.10 |

The 9.7 bar at EPS_FILTER 10⁻⁶ is the error of the quadrature. It falls to the level of the finite-difference noise
(about 0.1 bar) with tighter EPS_FILTER. `D_LP_COMPUTATION AUTO` at EPS_FILTER 10⁻⁶ chooses ANALYTIC for this system
(this run is the 0.08 bar entry). The forces agree with finite differences to 3·10⁻⁸ a.u. in all 7 runs (2·10⁻⁸ a.u.
at 10⁻⁸ and 10⁻⁹).

**Check of the plane-wave cutoff** (GaAs, GPW; see folder 2):

| Run | Functional | CUTOFF (Ry) | Largest force difference (a.u.) |
|---|---|---|---|
| `gaas_pbe_c200` | PBE, no exact exchange | 200 | 1.9·10⁻⁵ |
| `gaas_pbe_c400` | PBE, no exact exchange | 400 | 4·10⁻⁸ |
| `gaas_pbe0_c400` | PBE0 | 400 | 7·10⁻⁸ |

**How the runs were chosen.** The GaAs run with the largest stress difference of folder 2 was repeated with EPS_FILTER
10⁻⁷, 10⁻⁸ and 10⁻⁹, together with ANALYTIC runs at 10⁻⁸ and 10⁻⁹ and one AUTO run. All 7 runs and the 3 cutoff
runs are listed; all 10 of 10 end normally.

**Files.** `inputs/` (10 inputs), `debug_lines_eps_filter_series.txt` and `debug_lines_cutoff_check.txt` (the DEBUG
lines of each output, one block for each run starting with `=== name`).

## 4. Si₆₄ timing (`4_si64_timing/`)

**System.** Si₆₄ (2×2×2 conventional cell), aug-DZVP-MOLOPT-GTH tier 1 basis, 4×4×4 k mesh, HSE06 energy, forces and
stress in one run, restarting from a PBE wavefunction; 24 MPI ranks × 8 OpenMP threads on each node.

**Result.** Compared are this pull request and an earlier development version of the same code. In the earlier
version one step of the exchange setup (`B_lattice_of_own_ri_columns`) was a sum over all MPI ranks; in this pull
request it is a direct exchange of data between the ranks. The numbers are the column "TOTAL TIME, MAXIMUM" of the
CP2K timing report, in seconds.

| Routine | Earlier version, 1 node | Earlier version, 4 nodes | This pull request, 1 node | This pull request, 4 nodes |
|---|---|---|---|---|
| CP2K (total) | 11 648 | 4 962 | 11 524 | 3 910 |
| `hfx_ri_rs_kp_forces_stress` | 8 680 | 3 524 | 8 566 | 2 490 |
| `forces_stress_from_d_lP_analytic` | 8 254 | 3 251 | 8 147 | 2 218 |
| `hfx_ri_rs_kp_update_ks` (16 calls) | 2 756 | 1 349 | 2 751 | 1 347 |
| `setup_ri_rs_exchange` | 1 828 | 953 | 1 825 | 951 |
| `B_lattice_of_own_ri_columns` | 38 | 1 069 | 11 | 30 |

The total energies of the four runs agree within 3·10⁻¹¹ eV (10⁻¹² Hartree).

**How the runs were chosen.** One system, the two code versions, 1 and 4 nodes each; 4 of 4 runs end normally.

**Files.**

| File | Content |
|---|---|
| `PBE_Si64.inp` | PBE run that writes the wavefunction |
| `Si64_hse06.inp` | HSE06 energy, forces and stress |
| `run.sbatch` | job script |
| `timers_a8_n1.txt`, `timers_a8_n4.txt` | energy, stress and timing report of this pull request on 1 and 4 nodes |
| `timers_h36_n1.txt`, `timers_h36_n4.txt` | the same for the earlier version |

In the file names `a8` stands for the code of this pull request and `h36` for the earlier version; `n1` and `n4` are
the number of nodes. The timing report cuts routine names after 30 characters
(`forces_stress_from_d_lP_analyt`).

## 5. Band structures against FHI-aims (`5_band_structure_vs_fhi_aims/`)

![Band structures](5_band_structure_vs_fhi_aims/bands_cp2k_vs_aims.png)

Band structures of (a) Si, (b) GaAs, (c) MgO and (d) NaCl along Γ-X-W-K-Γ-L-U-W-L-K, HSE06 (red) and PBE (blue),
CP2K (solid) and FHI-aims (dashed), each relative to its own valence-band maximum E_VBM. Same experimental geometries and
the same 7x7x7 Monkhorst-Pack k mesh in both codes (odd, contains Γ). CP2K: basis aug-DZVP-MOLOPT-GTH tier 1 in (a), (b)
and (d), aug-TZVP-MOLOPT-GTH tier 1 in (c); HSE06 with the exact exchange from RI-RS (RI_AO_RATIO 3, RS_AO_RATIO 8) and
GTH-PBE0 pseudopotentials, PBE with GTH-PBE pseudopotentials; the exact exchange is computed directly at every k point of
the path. FHI-aims: all-electron, tight species defaults, scalar-relativistic atomic ZORA; on the path the exact exchange
is Fourier-interpolated from the k mesh. The Ga 3d bands of GaAs (below the plotted window) lie 0.4 eV deeper in CP2K
with the GTH-PBE0 pseudopotential, and the O 2s band of MgO is shifted by exact exchange 54 meV more than in FHI-aims;
all-electron CP2K calculations (GAPW, pob-TZVP-rev2, non-relativistic, compared with non-relativistic FHI-aims) give the
same shift by exact exchange as FHI-aims within 2 meV (Ga 3d) and 4 meV (O 2s), so these differences come from the
GTH-PBE0 pseudopotentials, not from the RI-RS exchange.

| HSE06 gap in eV | CP2K | FHI-aims | gap opening HSE06 − PBE, CP2K | FHI-aims |
|---|---|---|---|---|
| Si (indirect) | 1.202 | 1.179 | 0.593 | 0.590 |
| GaAs | 1.281 | 1.319 | 0.798 | 0.788 |
| MgO | 6.428 | 6.482 | 1.734 | 1.764 |
| NaCl | 6.311 | 6.360 | 1.302 | 1.297 |

Files: `band_numbers.txt` (gaps, band widths, Ga 3d and anion s levels, CP2K against FHI-aims), `plot_bands.py`, `make_cp2k_k7.py` and `make_aims_bands.py` (inputs), `ga3d_all_electron.txt` and `o2s_all_electron.txt` (GAPW all-electron checks), `inputs_outputs.tar.gz` (all CP2K and FHI-aims inputs and outputs, without wavefunction files).

## 6. HSE06 lattice constants (`6_hse06_lattice_constants/`)

![Lattice constants](6_hse06_lattice_constants/lattice_table36.png)

Lattice constant a0 from CP2K HSE06 minus the published HSE06 value a0^ref for 36 solids, without ADMM (filled circles)
and with ADMM2 (open squares). References: FHI-aims (Ji et al. 2022 for 19 solids, Zhang et al. 2018 for 8 solids) and
VASP (Caro et al. 2013 for the wurtzites AlN, GaN and InN, Jana et al. 2018 for 6 Mg and Ba chalcogenides); the
reference of every solid is in `solids36.py`. The 36 solids are all solids of the band-gap set of section 1 that have a
published VASP or FHI-aims HSE06 lattice constant. NiO, MnO and VO₂ are left out because no such value exists for them.
CP2K: GTH-PBE0 pseudopotentials, aug-DZVP-MOLOPT-GTH tier 2, 6×6×6 k mesh (wurtzite 6×6×4), RI_AO_RATIO 3, RS_AO_RATIO
8, CUTOFF 600 Ry, fixed plane-wave grid (CELL_REF). Cubic solids: seven energies at a0^ref (1 + 0.005 n), n = −3…3,
third-order Birch-Murnaghan fit. Wurtzites: 15 energies on a grid of five a and three c/a at the u of Caro et al.,
polynomial fit in a and c/a; the minimum of the energy in u (from u − 0.005, u, u + 0.005) agrees with that u within
0.0004 for all three. ADMM2: BASIS_PROJECTION, no purification, auxiliary basis admm-dzp from `BASIS_ADMM_UZH`.

| CP2K minus reference, a0 | solids | mean | mean absolute deviation | largest |
|---|---|---|---|---|
| HSE06 without ADMM | 36 of 36 | +0.001 Å | 0.010 Å | −0.033 Å (CdTe) |
| HSE06 with ADMM2 | 36 of 36 | +0.006 Å | 0.015 Å | +0.041 Å (MgSe) |

The wurtzites have c0 within 0.042 Å of Caro et al. without ADMM (0.056 Å with ADMM2). ADMM2 makes the 36 runs at a0^ref
21 times faster than without ADMM.

![Convergence](6_hse06_lattice_constants/convergence_k_ri_rs.png)

Convergence of the HSE06 band gap of the 39 solids of section 1 and of a0 of Si and GaAs with the k mesh, RI_AO_RATIO and
RS_AO_RATIO (caption with all details in `convergence_caption.txt`). At the settings above (k 6×6×6, RI_AO_RATIO 3,
RS_AO_RATIO 8) the mean gap error is 5 meV from the k mesh and below 1 meV from RI_AO_RATIO and RS_AO_RATIO, and a0 is converged to 1.3 mÅ.

Files: `table36.txt` (a0, c0 and deviations of both tables), `solids36.py` (structures and references),
`make_table36.py` (inputs; `make_table36.py <dir> admm2` for ADMM2), `fit_eos.py`, `fit_wurtzite.py`,
`compare_table36.py` (table and figure), `inputs_outputs.tar.gz` (all CP2K inputs and outputs of both tables, without
wavefunction and restart files; cluster paths replaced by placeholders).

## Not included

- Band-gap runs: the band-structure files (`.bs`) and the CP2K outputs; only the gaps are here (`gaps_all_solids.txt`).
- DEBUG runs: the full outputs; only the DEBUG lines are here.
- Wavefunction and restart files.
- FHI-aims outputs; only the gaps are here (`fhi_aims_gaps.txt`).
