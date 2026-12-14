#!/bin/bash
# reruns the 4x4x4 RI-RS energy-only inputs with b10t (d_lP screening 1e-8 for every run), 12 MPI x 8 OMP on login3
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
B=<project>/0000_build_A2
P=$B/runtime_b10t
L=<scratch>/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install
export CP2K_DATA_DIR=$B/source_A2/data OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
export LD_LIBRARY_PATH=$P:$L/lib:/opt/software/pc2/EB-SW/software/GCCcore/14.3.0/lib64:$LD_LIBRARY_PATH
ulimit -s unlimited
S=<project>/0080_ri_hfx_vs_ri_rs
D=$S/rirs_k4_b10t; mkdir -p $D; cd $D
cp $S/rirs_k4/*-RESTART.kp $S/rirs_k4/*.bs . 2>/dev/null
for s in MgO Si GaAs Si8 Si_sr MgO_sr; do
  cp $S/rirs_energy_${s}_k4.inp .
  echo "$(date +%H:%M:%S) start $s"
  nice mpirun -np 12 --bind-to none $P/cp2k.psmp -i rirs_energy_${s}_k4.inp > rirs_energy_${s}_k4.out 2>&1
  echo "$(date +%H:%M:%S) end $s exit $?"
done
echo ALLDONE
