"""Install numpy/matplotlib: try the reference pins first, fall back to unpinned latest, and record which one happened."""
import json, pathlib, subprocess, sys

out = pathlib.Path("ci_results"); out.mkdir(exist_ok=True)
PINS = ["numpy==2.5.5", "matplotlib==3.11.2"]

def pip(*args):
    p = subprocess.run([sys.executable, "-m", "pip", *args], text=True, capture_output=True)
    print(p.stdout); print(p.stderr, file=sys.stderr)
    return p.returncode

rc_up = pip("install", "--upgrade", "pip")
rc = pip("install", *PINS)
status = {"upgrade_pip_rc": rc_up, "pinned_requested": PINS, "pinned_install_rc": rc}
if rc == 0:
    status["mode"] = "PINNED"
    print("INSTALL MODE: PINNED", PINS)
else:
    print("!!! PINNED INSTALL FAILED (rc=%d) -> FALLING BACK TO UNPINNED LATEST numpy/matplotlib !!!" % rc)
    rc2 = pip("install", "numpy", "matplotlib")
    status["unpinned_install_rc"] = rc2
    status["mode"] = "FALLBACK_UNPINNED" if rc2 == 0 else "INSTALL_FAILED"
    print("INSTALL MODE:", status["mode"])
(out / "install_status.json").write_text(json.dumps(status, indent=1), encoding="utf-8")
sys.exit(0 if status["mode"] != "INSTALL_FAILED" else 1)
