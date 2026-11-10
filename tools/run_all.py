"""Run every solution file's tests and print one summary line each.

    python tools/run_all.py
    python tools/run_all.py leetcode/11-topological-sort   # just one directory

Each file is run in its own subprocess, so a crash or an infinite loop in one
problem cannot take the others down. Files that still raise
NotImplementedError are reported as stubs, not failures.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 120  # seconds per file


def targets(argv: list[str]) -> list[Path]:
    roots = [REPO_ROOT / a for a in argv] if argv else [
        REPO_ROOT / "leetcode", REPO_ROOT / "non-leetcode"
    ]
    found: list[Path] = []
    for root in roots:
        if root.is_file() and root.suffix == ".py":
            found.append(root)
        elif root.is_dir():
            found += [
                p for p in sorted(root.rglob("*.py"))
                if not p.name.startswith("_")
                and not any(part.startswith("_") for part in p.relative_to(root).parts)
            ]
    return found


def main(argv: list[str]) -> int:
    files = targets(argv)
    if not files:
        print("No solution files found.")
        return 0

    width = max(len(p.relative_to(REPO_ROOT).as_posix()) for p in files)
    passed = failed = stub = 0

    for path in files:
        rel = path.relative_to(REPO_ROOT).as_posix()
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, str(path)],
                capture_output=True, text=True, timeout=TIMEOUT, cwd=REPO_ROOT,
            )
            out = (proc.stdout or "") + (proc.stderr or "")
            code = proc.returncode
        except subprocess.TimeoutExpired:
            out, code = "", -9
        elapsed = (time.perf_counter() - t0) * 1000

        if code == -9:
            verdict, detail = "TIMEOUT", f">{TIMEOUT}s"
            failed += 1
        elif "NotImplementedError" in out or "stub:" in out.lower():
            verdict, detail = "STUB   ", "not written yet"
            stub += 1
        elif code == 0:
            summary = [ln for ln in out.splitlines() if "passed," in ln]
            verdict, detail = "OK     ", summary[-1] if summary else "exit 0"
            passed += 1
        else:
            summary = [ln for ln in out.splitlines() if ln.startswith("FAIL") or "passed," in ln]
            verdict = "FAIL   "
            detail = summary[-1] if summary else out.strip().splitlines()[-1] if out.strip() else f"exit {code}"
            failed += 1

        print(f"{verdict} {rel:<{width}}  {elapsed:7.0f} ms  {detail}")

    print("-" * (width + 40))
    print(f"{passed} file(s) green, {failed} failing, {stub} stub(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
