# HSE06 forces and stress with perturbative spin-orbit coupling

Benchmark for the CP2K pull request that adds second derivatives to the native short-range PBE exchange functional
XWPBE, so that forces and stress of HSE06 with `DFT%SOC METHOD PERTURBATIVE` and RI-RS Hartree-Fock exchange with
k-points (`DFT%XC%HF%RI_RS`) can be computed. With the current CP2K master such a run stops with
"Forces and stress of DFT%SOC%METHOD PERTURBATIVE are not implemented with the XWPBE functional".

HSE06: XWPBE (OMEGA 0.11, SCALE_X -0.25, SCALE_X0 1.0) + PBE correlation, HF exchange `SHORTRANGE` OMEGA 0.11,
fraction 0.25. All runs: 3×3×3 k-points, DEBUG run with step DX 0.001 bohr for forces and stress.

## Analytic forces and stress against finite differences (`debug_forces_stress/`)

Largest |numerical − analytic| force component (hartree/bohr) and largest |numerical − analytic| element of the
virial pv (hartree), converted to bar, from `parse_debug.py`.

| System | Method | Occupations | SCF steps | Force error | Virial error | Stress error |
|---|---|---|---|---|---|---|
| HI | GAPW | fixed | 37 | 1.6e-07 | 2.3e-07 | 0.10 bar |
| HI | GAPW | Fermi-Dirac smearing | 37 | 1.6e-07 | 2.6e-07 | 0.11 bar |
| HI | GPW | fixed | 34 | 1.6e-07 | 2.7e-07 | 0.12 bar |
| HI | GPW | Fermi-Dirac smearing | 36 | 1.6e-07 | 2.7e-07 | 0.11 bar |
| Pb₂ | GPW | Fermi-Dirac smearing | 24 | 4.0e-08 | 3.0e-06 | 3.10 bar |

All 5 of 5 runs agree with finite differences. For Pb₂ the virial error is 7e-6 of the virial (diagonal elements 0.42-0.43 hartree).

## Control: XWPBE second derivatives set to zero (`control_xwpbe_second_derivatives_zero/`)

Same inputs, with a test build in which the second derivatives d²e/dρ² and d²e/d|∇ρ|² of XWPBE are set to zero.

| System | Method | Occupations | Force error | Stress error |
|---|---|---|---|---|
| HI | GAPW | fixed | 1.6e-04 | 107.8 bar |
| HI | GPW | fixed | 6.1e-05 | 83.7 bar |

Example, HI GPW fixed occupations, x force on atom 1 (hartree/bohr): finite differences −0.01258188, with the pull
request −0.01258177, second derivatives set to zero −0.01261367.

## TDDFPT of H₂O with native HSE06: dependence on the finite-difference step (`tddfpt_h2o_step_size/`)

The second derivatives are finite differences of the analytic first derivatives with relative step 1e-3. Test builds
with 1e-2 (`*_t2`) and 1e-4 (`*_t4`) give the same five lowest excitation energies to 1e-5 eV:

| Step | Singlet energies (eV) | Spin-polarized (UKS) energies (eV) |
|---|---|---|
| 1e-2 | 9.27945 10.94874 11.50439 13.61464 15.58962 | 7.89627 9.27945 9.70569 10.19586 10.94874 |
| 1e-3 | 9.27945 10.94874 11.50439 13.61464 15.58962 | 7.89627 9.27945 9.70569 10.19586 10.94874 |
| 1e-4 | 9.27945 10.94874 11.50439 13.61464 15.58962 | 7.89627 9.27945 9.70569 10.19586 10.94874 |
