from datetime import datetime
from pathlib import Path
import subprocess
import sys

LOG_FILE = Path.home() / "automation" / "master_run.log"


def run_step(name: str, cmd: list[str]) -> str:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
        out = (res.stdout or res.stderr).strip().replace("\n", " | ")
        return f"[{name}] exit={res.returncode} -> {out}"
    except Exception as exc:
        return f"[{name}] error -> {exc}"


def main():
    lines = [
        f"=== Run at {datetime.now().isoformat()} ===",
        run_step("prices", [sys.executable, "fetch_prices.py"]),
        run_step("jobs", [sys.executable, "find_jobs.py"]),
        run_step("storage", [sys.executable, "clean_storage.py", "--apply"]),
    ]
    summary = "\n".join(lines) + "\n"
    print(summary.strip())
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(summary)


if __name__ == "__main__":
    main()
