#!/bin/bash
# run_dir.sbatch <dir> <input> ...: copies the inputs into <dir> and runs them there one after the other on the whole node, 24 MPI x 8 OMP, binary b8
# (= final PR tree: HF commit 4871ad325a + HF_worktree_b7.patch + line fix); MaxRSS of every step from sacct
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --no-requeue
#SBATCH -o run_%j.log
B=<project>/0000_build_A2
P=${BINDIR:-$B/runtime_${BIN:-b8}}  # BINDIR: another runtime folder (e.g. a build of an older CP2K master)
L=<scratch>/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install
export CP2K_DATA_DIR=$B/source_A2/data OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
export LD_LIBRARY_PATH=$P:$L/lib:/opt/software/pc2/EB-SW/software/GCCcore/14.3.0/lib64:$LD_LIBRARY_PATH
ulimit -s unlimited
D=$1; shift; mkdir -p $D; for I in "$@"; do cp $I $D/; done; cd $D
step=0
for I in "$@"; do
  echo "$(date +%H:%M:%S) start $I step $step"
  srun $P/cp2k.psmp -i $I > ${I%.inp}.out 2>&1
  echo "$(date +%H:%M:%S) end $I exit $?"
  sleep 2; sacct -j $SLURM_JOB_ID.$step -o JobID,Elapsed,MaxRSS,MaxRSSTask,AveRSS -n -P
  step=$((step+1))
done
