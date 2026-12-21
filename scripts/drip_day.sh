#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 || ! $1 =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
  echo "usage: scripts/drip_day.sh YYYY-MM-DD" >&2
  exit 2
fi

repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo"
date -d "$1" >/dev/null 2>&1 || { echo "invalid date: $1" >&2; exit 2; }
python3 - "$1" <<'PY'
import datetime, json, pathlib, shutil, subprocess, sys
root = pathlib.Path.cwd()
date = datetime.date.fromisoformat(sys.argv[1])
state_path = root / ".hydroguard/state.json"
manifest_path = root / ".hydroguard/day_manifest.json"
state = json.loads(state_path.read_text())
manifest = json.loads(manifest_path.read_text())
if date < datetime.date.fromisoformat(state["start_date"]):
    raise SystemExit("date is before the project start date")
next_day = state["last_completed_day"] + 1
expected = datetime.date.fromisoformat(state["start_date"]) + datetime.timedelta(days=next_day - 1)
if date != expected:
    raise SystemExit(f"expected {expected.isoformat()} for day {next_day}")
item = next((d for d in manifest["days"] if d["day"] == next_day), None)
if item is None:
    raise SystemExit("all 42 days are complete")
stage = root / ".hydroguard/staged_days" / f"day-{next_day:02d}"
for rel in item["files"]:
    source, target = stage / rel, root / rel
    if not source.is_file():
        raise SystemExit(f"missing staged file: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
if any((stage / rel).parts[0] in ("tests", "scripts") for rel in item["files"]):
    result = subprocess.run(["python3", "-m", "unittest", "discover", "-s", "tests"], env={**__import__("os").environ, "PYTHONPATH": "src"})
    if result.returncode:
        raise SystemExit(result.returncode)
state["last_completed_day"] = next_day
state["last_date"] = date.isoformat()
state_path.write_text(json.dumps(state, indent=2) + "\n")
subprocess.run(["git", "add", "-A"], check=True)
subprocess.run(["git", "commit", "-m", item["commit_message"]], check=True)
remote = state.get("remote")
if remote and subprocess.run(["git", "remote", "get-url", remote], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
    subprocess.run(["git", "push", remote, state["branch"]], check=True)
else:
    print("No configured remote; skipped push.")
PY
