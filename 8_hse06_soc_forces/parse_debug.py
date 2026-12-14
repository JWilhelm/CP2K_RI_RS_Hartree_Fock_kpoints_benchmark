#!/usr/bin/env python3
"""parse_debug.py <list> : one line per DEBUG run of <list> (outputs <name>.out in the current folder): SCF steps,
largest |numerical - analytical| force [a.u.], largest relative force error of components above 1e-4 a.u.,
largest |numerical - analytical| pv_virial [a.u.] and stress error in bar, or the abort message."""
import re, sys

AU_PRESSURE_BAR = 2.9421015697e8  # 1 hartree/bohr^3 in bar

for name in open(sys.argv[1]).read().split():
    try:
        text = open(name + ".out", errors="replace").read()
    except FileNotFoundError:
        print(f"{name:52s} NOT RUN")
        continue
    if "[ABORT]" in text:
        block = text[text.index("[ABORT]"):].splitlines()[:6]
        msg = " ".join(l.strip(" *").replace("\\___/", "").replace("|", "").replace("O/", "").strip() for l in block)
        print(f"{name:52s} ABORT {re.sub(' +', ' ', msg)[:110]}")
        continue
    steps = re.findall(r"SCF run converged in\s+(\d+) steps", text)
    not_conv = text.count("SCF run NOT converged")
    forces = [(float(a), float(b)) for a, b in re.findall(
        r"DEBUG\|\s+\d+\s+[xyz]\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+-?\d+\.\d+\s+-?\d+\.\d+", text)]
    df = max((abs(a - b) for a, b in forces), default=float("nan"))
    rel = max((abs(a - b) / abs(a) for a, b in forces if abs(a) > 1e-4), default=float("nan"))
    m = re.search(r"DEBUG\| Difference pv_virial \[a\.u\.\]\n((?:.*\n){3})", text)
    vol = re.search(r"CELL\| Volume \[angstrom\^3\]:\s+(\d+\.\d+)", text)
    if m and vol:
        dv = max(abs(float(x)) for x in m.group(1).replace("DEBUG|", "").split())
        bar = dv / (float(vol.group(1)) / 0.529177210903**3) * AU_PRESSURE_BAR
        stress = f"dpv={dv:.1e} ({bar:6.2f} bar)"
    else:
        stress = "no stress"
    ended = "PROGRAM ENDED" in text
    print(f"{name:52s} scf={'/'.join(steps[:1])}{' NOTCONV' if not_conv else ''} dF={df:.1e} rel={rel:.1e} "
          f"{stress}{'' if ended else ' NOT ENDED'}")
