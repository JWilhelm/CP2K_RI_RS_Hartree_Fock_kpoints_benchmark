# collect_s14.py <dir> ...: one line per HSE06 output (rirs_*/rihfx_*) of RI-HFXk vs RI-RS
import sys, re, glob, os
def timing(txt, name):
    m = re.findall(rf"^ {re.escape(name)}\S*\s+(\d+)\s+\S+\s+\S+\s+\S+\s+\S+\s+(\S+)\s*$", txt, re.M)
    return (int(m[-1][0]), float(m[-1][1])) if m else (0, float("nan"))
def sacct(logdir, out):
    # MaxRSS / AveRSS of the step that ran this input (from the run_<job>.log of the submit folder)
    name = os.path.basename(out).replace(".out", ".inp")
    for log in glob.glob(os.path.join(os.path.dirname(logdir.rstrip("/")) or ".", "run_*.log")):
        lines = open(log).read().splitlines()
        for i, l in enumerate(lines):
            if l.endswith(f"start {name} step " + l.split()[-1]) and "start" in l:
                for l2 in lines[i:i + 4]:
                    if l2.count("|") == 4:
                        f = l2.split("|")
                        g = lambda s: float(s[:-1]) / {"K": 1e6, "M": 1e3, "G": 1}[s[-1]] if s and s[-1] in "KMG" else float(s or 0) / 1e9
                        return g(f[2]), g(f[4])
    return float("nan"), float("nan")
for d in sys.argv[1:]:
    for out in sorted(glob.glob(f"{d}/ri*.out")):
        t = open(out, errors="replace").read()
        e = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", t)
        nscf = re.findall(r"SCF run converged in\s+(\d+) steps", t)
        peak = re.findall(r"Estimated peak process memory \[MiB\]\s+(\d+)", t)
        stress = re.findall(r"STRESS\| 1/3 Trace\s+(\S+)", t)
        _, total = timing(t, "CP2K")
        if "rirs_" in out:
            n, hfx = timing(t, "hfx_ri_rs_kp_update_ks")
        else:
            n, hfx = timing(t, "hfx_ri_update_ks")
        _, scf = timing(t, "scf_env_do_scf ")
        _, frc = timing(t, "qs_ks_update_qs_env_forces")
        gap = float("nan")
        bs = out.replace(".out", ".bs")
        if os.path.exists(bs):
            occ = [(float(a), float(b)) for a, b in re.findall(r"^\s+\d+\s+(\S+)\s+(\S+)\s*$", open(bs).read(), re.M)]
            vb = max(x for x, o in occ if o > 1e-3); cb = min(x for x, o in occ if o <= 1e-3); gap = cb - vb
        maxrss, avers = sacct(d, out)
        err = "ABORT" if "ABORT" in t else ("" if "PROGRAM ENDED" in t else "NOT_ENDED")
        print(f"{os.path.basename(out):28s} E={e[-1] if e else '-':>22s} nscf={nscf[-1] if nscf else '-':>3s} "
              f"total={total:8.1f} hfx/step={hfx / max(n, 1):7.2f} (n={n:3d}) scf={scf:7.1f} forces={frc:7.1f} "
              f"peak_MiB={peak[-1] if peak else '-':>6s} maxRSS_GB={maxrss:6.2f} aveRSSx24_GB={24 * avers:7.1f} "
              f"gapG_eV={gap:6.3f} stress={stress[-1] if stress else '-'} {err}")
