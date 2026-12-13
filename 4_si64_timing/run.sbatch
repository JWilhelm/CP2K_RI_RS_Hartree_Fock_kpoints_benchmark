#!/bin/bash
# Si64 (Si 2x2x2 conventional cell, aug-DZVP-MOLOPT-GTH tier 1, 4x4x4 k mesh); args: <binary folder> <input>; 24 MPI x 8 OpenMP per node
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --no-requeue
#SBATCH -o run_%j.log
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
P=0000_build_A
[ -d $P/$1 ] || P=0000_build
L=libint_install
export CP2K_DATA_DIR=data OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
ulimit -s unlimited
export LD_LIBRARY_PATH=$P/$1:$L/lib:/opt/software/pc2/EB-SW/software/GCCcore/14.3.0/lib64:$LD_LIBRARY_PATH
srun $P/$1/cp2k.psmp -i $2 > ${2%.inp}_$1.out 2>&1
