# RI-RS against RI-HFXk (`&HF%RI`) for HSE06 with k-points

Both methods ran in the same CP2K build (this pull request) with HSE06 on one Otus node with 192 cores (24 MPI ranks x 8 OpenMP threads), from identical inputs except the exchange section (`&HF%RI_RS` against `&HF%RI`). Each HSE06 run starts from a converged PBE run (`PBE_*.inp`). RI-HFXk uses `RI%EPS_PGF_ORB 1e-7`, equal to the value of the rest of the calculation.

Systems: Si, GaAs, MgO and Si₈ with aug-DZVP-MOLOPT-GTH (tier 1), Si and MgO with DZVP-MOLOPT-SR-GTH (`*_sr_*`), each at 3x3x3 and 4x4x4; `*_rc8_*` uses `INTERACTION_POTENTIAL%CUTOFF_RADIUS 8` Å instead of the default.

## Result

Only Si with DZVP-MOLOPT-SR-GTH ran with RI-HFXk (energy runs):

| Si, DZVP-MOLOPT-SR-GTH | RI-HFXk: wall time / core-h / memory per rank | RI-RS: wall time / core-h / memory per rank | E(RI-HFXk) − E(RI-RS), meV per two-atom cell |
|---|---|---|---|
| 3x3x3 | 68 min / 218 / 35.4 GB | 3.2 s / 0.17 / 0.49 GB | 19.9 |
| 3x3x3, `CUTOFF_RADIUS` 8 Å | 28 min / 89 / 13.4 GB | 3.7 s / 0.20 / 0.51 GB | 19.9 |
| 4x4x4 | 65 min / 208 / 35.2 GB | 3.8 s / 0.20 / 0.51 GB | 13.7 |

All other RI-HFXk runs stop before the first SCF step with a segmentation fault in `dbcsr_put_block`, called from `build_kp_exchange_integrals` in `hfx_ri_kp.F` (Si₈: assertion `shard->data_promised <= shard->data_allocated` in `dbm_shard.c`). The crash appears with pull request #6413; with the CP2K master just before it, the Si (aug-DZVP-MOLOPT-GTH) and MgO (DZVP-MOLOPT-SR-GTH) inputs at 3x3x3 run out of memory instead (24 ranks on a normal node and 12 ranks on a 1.5 TB node).

## Folders

| Folder | Content |
|---|---|
| `both_<system>_k3/` | 3x3x3: PBE start, RI-HFXk and RI-RS, energy and force runs |
| `rirs_k4/`, `rirs_k4_b10t/` | 4x4x4 with RI-RS (`b10t`: tighter three-centre integral screening for energy runs, now in the pull request) |
| `rihfx_<system>_k4/` | 4x4x4 with RI-HFXk |
| `frc_Si_sr_*/` | RI-HFXk force runs, Si with DZVP-MOLOPT-SR-GTH |
| `old_master_2751791e47_k3/` | RI-HFXk with the CP2K master of 10 Dec 2026 (same crash) |
| `pre6413_53c8a456cf_*/` | RI-HFXk with the CP2K master just before #6413 (out of memory) |
| `aborted_eps_pgf_orb/` | first RI-HFXk attempt, stopped because `RI%EPS_PGF_ORB` differed from the rest of the calculation |
| `*.inp` (top level) | all generated inputs; `make_inputs.py` writes them, `collect_s14.py` collects the table |
| `run_*.log`, `*.sbatch` | job logs and Slurm scripts |

Paths are shortened to `<project>`, `<scratch>`, `<cp2k_source>`, `<home>`, `<user>`. Wavefunction and restart files are left out.
