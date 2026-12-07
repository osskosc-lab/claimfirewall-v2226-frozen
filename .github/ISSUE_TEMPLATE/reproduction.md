---
name: Independent reproduction log
about: Submit a third-party reproduction of ClaimFirewall v2.2.26-FINAL-FROZEN
title: "[reproduction] "
labels: ["reproduction"]
---

## Environment

- OS (name, version, architecture):
- Python version (`python -V` or `py -3 -V`):
- numpy / matplotlib versions (`python -c "import numpy,matplotlib; print(numpy.__version__, matplotlib.__version__)"`):
- How you obtained the package (git clone / Release zip / other):
- Date of the run (with time zone):

## Hashes (full 64 hex digits)

- `claim_firewall_v2226_FINAL_FROZEN.zip` SHA-256 (sidecar check: OK / MISMATCH):
- `claim_firewall_v2226_artifacts.zip` SHA-256:
- `claim_firewall_v2226_corridor_sim.py` SHA-256:
- Normalized manifest SHA-256 (`verify_hashes.py --outputs ... --log ...`):
- Raw manifest SHA-256 (optional):
- PNG SHA-256 (optional; may differ off Linux):

## Suite Summary line (copy verbatim)

```
Suite Summary:
```

Expected:
- Ubuntu / macOS (POSIX): `Suite Summary: 116/116 PASS, 0 SKIP, 0 FAIL`
- Windows (non-POSIX): `Suite Summary: 115/116 PASS, 1 SKIP, 0 FAIL` (the SKIP is T104)

## Exit code

- Process exit code of `python -W error …/claim_firewall_v2226_corridor_sim.py`:

## Result

- [ ] Sidecar and `SHA256SUMS.txt` checks all OK
- [ ] `verify_hashes.py --outputs … --log …` reported `NORMALIZED match` or `EXACT match`
- [ ] Exit code 0 and 0 FAIL
- Notes / deviations (if any):

## Raw log

Please attach the raw `stdout.log` from the empty-directory rerun (and, if useful, the `verify_hashes.py` output). Do not paste only a paraphrase.
