#!/bin/bash
# farm_debug.sbatch <list> <binary tag>: DEBUG runs of <list>, 16 at a time with 4 MPI x 2 OpenMP on one node
# (128 cores); a finished run is skipped when resubmitted
#SBATCH -N 1
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=2
#SBATCH --no-requeue
#SBATCH -o farm_%j.log
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
P=0000_build_G
L=libint_install
G=/opt/software/pc2/EB-SW/software/GCCcore/14.3.0/lib64
export CP2K_DATA_DIR=$P/source/data OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 T=$2
export LD_LIBRARY_PATH=$P/runtime_$2:$P/build/lib:$L/lib:$G:$LD_LIBRARY_PATH
run() {
  grep -a -q "PROGRAM ENDED AT" $1.out 2>/dev/null && return
  srun --exact -N1 -n4 -c2 --mem=0 $P/runtime_$T/cp2k.psmp -i $1.inp > $1.out 2>&1
  echo "$(date +%H:%M:%S) $1 exit $?"
}
export -f run; export P
date; xargs -P 16 -I{} bash -c 'run {}' < $1; date
