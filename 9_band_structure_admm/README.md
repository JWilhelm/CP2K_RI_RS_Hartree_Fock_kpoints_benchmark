# Band structure with RI-RS Hartree-Fock exchange and ADMM

Follow-up to cp2k/cp2k#6982: `DFT%PRINT%BAND_STRUCTURE` with `DFT%XC%HF%RI_RS` and ADMM (ADMM2, ADMMQ, ADMMP, ADMMS).
ADMM1 cannot be run with k-points in CP2K ("Only ADMM_PURIFICATION_METHOD NONE implemeted for ADMM K-points").

## mesh_check: band energies at the SCF k points against the SCF eigenvalues

Si, two atoms (one displaced, few symmetries left), DZVP-MOLOPT-SR-GTH, AUX_FIT basis SZV-MOLOPT-SR-GTH, GTH-PBE0-q4,
Monkhorst-Pack 3x3x3, EPS_SCF 1e-9. The band path (`KPOINT_SET`, `NPOINTS 1`) runs through all 27 mesh points; the SCF
eigenvalues come from `DFT%PRINT%MO_KP` (`.mokp`). UKS: Fermi-Dirac smearing 1000 K, `FIXED_MAGNETIC_MOMENT 2`.
`make_mesh_check.py` writes the inputs, `compare_mesh.py` gives the largest |band energy − SCF eigenvalue| over all
SCF k points, spins and bands. Before this change, every ADMM run aborts with
"BAND_STRUCTURE with DFT%XC%HF%RI_RS is not implemented with ADMM".

Table of all test cases (`compare.txt`):

```
si_hse06_admm2_rks           SCF k points  14  matched band points   27  max |diff| 4.67e-08 Ha
si_hse06_admm2_uks           SCF k points  14  matched band points   54  max |diff| 4.75e-08 Ha
si_hse06_admmp_rks           SCF k points  14  matched band points   27  max |diff| 4.64e-08 Ha
si_hse06_admmp_uks           SCF k points  14  matched band points   54  max |diff| 4.78e-08 Ha
si_hse06_admmq_rks           SCF k points  14  matched band points   27  max |diff| 4.39e-08 Ha
si_hse06_admmq_uks           SCF k points  14  matched band points   54  max |diff| 4.57e-08 Ha
si_hse06_admms_rks           SCF k points  14  matched band points   27  max |diff| 4.67e-08 Ha
si_hse06_admms_uks           SCF k points  14  matched band points   54  max |diff| 4.83e-08 Ha
si_hse06_noadmm_rks          SCF k points  14  matched band points   27  max |diff| 4.83e-08 Ha
si_hse06_noadmm_uks          SCF k points  14  matched band points   54  max |diff| 4.98e-08 Ha
si_pbe0_admm2_rks            SCF k points  14  matched band points   27  max |diff| 4.67e-08 Ha
si_pbe0_admm2_uks            SCF k points  14  matched band points   54  max |diff| 4.77e-08 Ha
si_pbe0_admmp_rks            SCF k points  14  matched band points   27  max |diff| 4.65e-08 Ha
si_pbe0_admmp_uks            SCF k points  14  matched band points   54  max |diff| 4.79e-08 Ha
si_pbe0_admmq_rks            SCF k points  14  matched band points   27  max |diff| 4.29e-08 Ha
si_pbe0_admmq_uks            SCF k points  14  matched band points   54  max |diff| 4.48e-08 Ha
si_pbe0_admms_rks            SCF k points  14  matched band points   27  max |diff| 4.64e-08 Ha
si_pbe0_admms_uks            SCF k points  14  matched band points   54  max |diff| 4.79e-08 Ha
si_pbe0_noadmm_rks           SCF k points  14  matched band points   27  max |diff| 4.96e-08 Ha
si_pbe0_noadmm_uks           SCF k points  14  matched band points   54  max |diff| 5.12e-08 Ha
```

Result: 20 of 20 agree within 5.1e-8 Ha (criterion 1e-6 Ha).

## bands_si_gaas_mgo: HSE06 band structures with and without ADMM2

Si, GaAs, MgO, HSE06, GTH-PBE0, aug-DZVP-MOLOPT-GTH tier 1, Monkhorst-Pack 7x7x7, path Γ-X-W-K-Γ-L-U-W-L-K (91 points),
RI-RS with RI_AO_RATIO 3, RS_AO_RATIO 8. `NOADMM_*`: no ADMM; `ADMM2_*`: ADMM2 with AUX_FIT basis admm-dzp-q<N>
(BASIS_ADMM_UZH); `ADMM2TZ2P_*`: ADMM2 with AUX_FIT basis admm-tz2p-q<N>. Figure `bands_hse06_admm2.pdf`
(`plot_bands_admm2.py`), numbers in `band_numbers.txt`.
