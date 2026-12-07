"""C1-C6 verification of the frozen ClaimFirewall v2.2.26 package. Every step records its exit code and the script
continues; the process exits non-zero at the END if any check failed. No frozen file is modified.

The artifacts zip lives at frozen/claim_firewall_v2226_artifacts.zip in this public repository."""
import hashlib, json, os, pathlib, platform, shutil, subprocess, sys, tempfile, traceback, zipfile

ZIP_EXPECT = "2de5779046ff4cdf536aad47c8c5a31c5092010d299a87a78eff10911afd7a77"
PY_EXPECT = "e635b29f6cd47161784dbd4752c57baaed8fc35e80fac2b8b39083e0c722e6ec"
NORM_EXPECT = "cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91"
RAW_MANIFEST_REF = "56d0156997edb485a8ffc94527fb6126678468140d41454716a64440f354aa77"
PNG_REF = "652bd40b34bae8bdb17b2d10895081ccf01f967001d217bf860afba36589184b"

res = pathlib.Path("ci_results").resolve(); res.mkdir(exist_ok=True)
steps = {}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")

def rec(name, ok, **kw):
    steps[name] = dict(ok=bool(ok), **kw)
    print(f"[{'OK' if ok else 'FAIL'}] {name} {json.dumps(kw, ensure_ascii=False)}", flush=True)

def run(name, cmd, cwd, log_stem):
    """run a command, store raw stdout/stderr bytes verbatim, return (rc, stdout_bytes)"""
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True)
        (res / f"{log_stem}.stdout.log").write_bytes(p.stdout)
        (res / f"{log_stem}.stderr.log").write_bytes(p.stderr)
        print(f"----- {name}: rc={p.returncode} (stdout {len(p.stdout)} B, stderr {len(p.stderr)} B) -----")
        print(p.stdout.decode("utf-8", "replace")[-3500:])
        if p.stderr:
            print("[stderr]", p.stderr.decode("utf-8", "replace")[-2500:])
        return p.returncode, p.stdout
    except Exception:
        traceback.print_exc()
        return -999, b""

# ---------------- environment ----------------
info = {"platform": platform.platform(), "machine": platform.machine(), "python": sys.version, "executable": sys.executable,
        "os_name": os.name, "ImageOS": os.environ.get("ImageOS"), "ImageVersion": os.environ.get("ImageVersion"),
        "RUNNER_OS": os.environ.get("RUNNER_OS"), "RUNNER_ARCH": os.environ.get("RUNNER_ARCH")}
for mod in ("numpy", "matplotlib", "PIL"):
    try:
        info[mod] = __import__(mod).__version__
    except Exception as ex:
        info[mod] = f"IMPORT FAILED: {ex!r}"
try:
    info["install_status"] = json.loads((res / "install_status.json").read_text(encoding="utf-8"))
except Exception as ex:
    info["install_status"] = f"unavailable: {ex!r}"
# symlink permission probe (matters on Windows)
try:
    with tempfile.TemporaryDirectory() as t:
        tp = pathlib.Path(t); (tp / "a").write_text("x")
        os.symlink(str(tp / "a"), str(tp / "b"))
        info["symlink_creation_permitted"] = True
        info["symlink_probe"] = "os.symlink succeeded"
except Exception as ex:
    info["symlink_creation_permitted"] = False
    info["symlink_probe"] = f"{type(ex).__name__}: {ex}"
(res / "environment.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
print("ENVIRONMENT:\n" + json.dumps(info, indent=1, ensure_ascii=False))
print(f"Platform: {info['platform']} | Python: {sys.version.split()[0]} | numpy: {info['numpy']} | matplotlib: {info['matplotlib']} | install: "
      f"{info['install_status'].get('mode') if isinstance(info['install_status'], dict) else info['install_status']}")

# ---------------- C1 ----------------
zip_path = pathlib.Path("frozen/claim_firewall_v2226_artifacts.zip").resolve()
zsha = sha(zip_path)
print(f"Zip SHA-256: {zsha}")
rec("C1a_zip_sha256", zsha == ZIP_EXPECT, actual=zsha, expected=ZIP_EXPECT, size=zip_path.stat().st_size)
work = pathlib.Path("ci_verify_work").resolve()
shutil.rmtree(work, ignore_errors=True)
art = work / "claim_firewall_v2226_artifacts"
try:
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist(); zf.extractall(work)
    rec("C1_extract", True, entries=len(names))
except Exception as ex:
    rec("C1_extract", False, error=repr(ex))
py_file = art / "source" / "claim_firewall_v2226_corridor_sim.py"
psha = sha(py_file) if py_file.exists() else None
print(f"Extracted .py SHA-256: {psha}")
rec("C1b_py_sha256", psha == PY_EXPECT, actual=psha, expected=PY_EXPECT)

# ---------------- C2 ----------------
rc, _ = run("C2 verify_hashes.py", [sys.executable, "verification_kit/verify_hashes.py"], art, "C2_verify_hashes")
rec("C2_verify_hashes", rc == 0, rc=rc)
rc, _ = run("C2b verify_hashes.py --self-test", [sys.executable, "verification_kit/verify_hashes.py", "--self-test"], art, "C2b_self_test")
rec("C2b_self_test", rc == 0, rc=rc)

# ---------------- C3 ----------------
run_dir = work / "rerun_work"; shutil.rmtree(run_dir, ignore_errors=True); run_dir.mkdir(parents=True)
assert not any(run_dir.iterdir())
rc, out_b = run("C3 -W error run", [sys.executable, "-W", "error", str(py_file)], run_dir, "stdout_rerun_raw")
(run_dir / "stdout_rerun.log").write_bytes(out_b)          # verbatim stdout, used by --log
(res / "stdout_rerun.log").write_bytes(out_b)
stderr_b = (res / "stdout_rerun_raw.stderr.log").read_bytes()
(res / "exit_code_rerun.txt").write_text(str(rc), encoding="utf-8")
out_dir = run_dir / "corridor_v2226_outputs"
# stderr is recorded verbatim. Run-1 showed that matplotlib prints a non-warning INFO line ("Matplotlib is building the
# font cache; this may take a moment.") on a cold runner; that is not a Python warning (rc stays 0 under -W error).
# So C3 requires rc == 0 and no Warning/Traceback/Error text on stderr; any other stderr text is recorded as a note.
stderr_txt = stderr_b.decode("utf-8", "replace")
bad = [l for l in stderr_txt.splitlines() if any(k in l for k in ("Warning", "Traceback", "Error", "Exception"))]
rec("C3_W_error_rerun", rc == 0 and not bad and out_dir.is_dir(), rc=rc, stderr_bytes=len(stderr_b),
    stderr_text=stderr_txt.strip()[:500], warning_or_error_lines=bad, outputs_dir_exists=out_dir.is_dir())
text = out_b.decode("utf-8", "replace")
for line in text.splitlines():
    if any(k in line for k in ("Suite Summary:", "Audit manifest saved", "Manifest SHA-256", "Phase diagram saved", "[FAIL]", "[SKIP]")):
        print(line)

# ---------------- C4 / C5 ----------------
rc, vout = run("C4/C5 verify_hashes.py --outputs --log",
               [sys.executable, "verification_kit/verify_hashes.py", "--outputs", str(out_dir), "--log", str(run_dir / "stdout_rerun.log")],
               art, "C4C5_verify_outputs")
vtxt = vout.decode("utf-8", "replace")
summary_line = next((l for l in text.splitlines() if l.startswith("Suite Summary:")), None)
expected_line = ("Suite Summary: 115/116 PASS, 1 SKIP, 0 FAIL" if os.name == "nt" else "Suite Summary: 116/116 PASS, 0 SKIP, 0 FAIL")
skip_ids = sorted(l.strip().split(":")[0].replace("[SKIP] ", "") for l in text.splitlines() if l.strip().startswith("[SKIP]"))
expected_skips = ["T104"] if os.name == "nt" else []
rec("C4_suite_summary_line", summary_line == expected_line and skip_ids == expected_skips,
    line=summary_line, expected=expected_line, skip_ids=skip_ids, expected_skips=expected_skips)
rec("C4C5_verify_outputs", rc == 0, rc=rc,
    manifest_status=next((l for l in vtxt.splitlines() if l.startswith("manifest")), None))

# ---------------- C6 ----------------
raw_m = out_dir / "corridor_audit_manifest_v2226.json"; png = out_dir / "viable_corridor_phase_diagram_v2226.png"
rm_sha = sha(raw_m) if raw_m.exists() else None; png_sha = sha(png) if png.exists() else None
print(f"RAW manifest SHA-256: {rm_sha}\nPNG SHA-256: {png_sha}")
norm_sha = None
try:
    sys.path.insert(0, str(art / "verification_kit"))
    import verify_hashes as vh
    norm_sha = vh.normalize_manifest(json.loads(raw_m.read_text(encoding="utf-8")))
except Exception as ex:
    print("normalize failed:", repr(ex))
print(f"NORMALIZED manifest SHA-256: {norm_sha}")
rec("C5_normalized_manifest", norm_sha == NORM_EXPECT, actual=norm_sha, expected=NORM_EXPECT)
# C6: Ubuntu (same library pins as the reference) must be byte-identical; elsewhere informational (judged in the report)
is_linux = sys.platform.startswith("linux")
rec("C6_raw_manifest_equals_linux_ref", rm_sha == RAW_MANIFEST_REF, actual=rm_sha, expected=RAW_MANIFEST_REF, informational=not is_linux)
rec("C6_png_equals_linux_ref", png_sha == PNG_REF, actual=png_sha, expected=PNG_REF, informational=not is_linux)

# ---------------- collect ----------------
dst = res / "outputs"; shutil.rmtree(dst, ignore_errors=True)
if out_dir.is_dir():
    shutil.copytree(out_dir, dst)
summary = {"info": info, "steps": steps, "suite_summary_line": summary_line,
           "sha": {"zip": zsha, "py": psha, "raw_manifest": rm_sha, "png": png_sha, "normalized_manifest": norm_sha}}
(res / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
failed = [k for k, v in steps.items() if not v["ok"] and not v.get("informational")]
print("\nFAILED STEPS:", failed if failed else "none")
sys.exit(1 if failed else 0)
