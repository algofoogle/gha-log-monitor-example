"""Report progress using only the files written by the mock flow."""

from datetime import datetime, timezone
import os
from pathlib import Path
import re
import time


def read_lines(path):
    try:
        contents = path.read_text(encoding="utf-8", errors="replace")
        return contents.split("\n")[:-1]
    except FileNotFoundError:
        return []


def main():
    scale = float(os.environ.get("DEMO_TIME_SCALE", "1"))
    run_dir = Path(os.environ.get("DEMO_RUN_DIR", "runs/demo"))
    started = time.monotonic()
    interval = 120 * scale
    previous_count = 0
    update = 1
    print(f"Watching {run_dir}. Heartbeat every {interval:g} seconds.", flush=True)

    while True:
        time.sleep(max(0, started + update * interval - time.monotonic()))
        update += 1
        flow = read_lines(run_dir / "flow.log")
        now = datetime.now(timezone.utc)
        if not flow:
            print(f"{now.isoformat(timespec='seconds')}  Waiting for flow.log", flush=True)
            continue

        stages = [
            path for path in run_dir.iterdir()
            if path.is_dir() and re.match(r"^\d+-", path.name)
        ]
        latest_stage = max(stages, key=lambda path: int(path.name.split("-")[0]), default=None)
        warnings = read_lines(run_dir / "warning.log")
        errors = read_lines(run_dir / "error.log")
        elapsed = (now - datetime.fromisoformat(flow[0].split()[0])).total_seconds()
        quiet = (now - datetime.fromisoformat(flow[-1].split()[0])).total_seconds()
        new_count = max(0, len(flow) - previous_count)
        previous_count = len(flow)
        print(
            f"{now.isoformat(timespec='seconds')}  elapsed {elapsed:.0f}s"
            f"  |  latest stage {latest_stage.name if latest_stage else 'waiting'}"
            f"  |  flow.log {len(flow)} lines (+{new_count})"
            f"  |  warnings {len(warnings)}, errors {len(errors)}"
            f"  |  last output {quiet:.1f}s ago"
        )
        for label, lines in (("Latest warning", warnings), ("Latest error", errors)):
            if lines:
                print(f"  {label}: {lines[-1]}")
        for line in flow[-min(10, new_count):] if new_count else []:
            print(f"  {line}")


if __name__ == "__main__":
    main()
