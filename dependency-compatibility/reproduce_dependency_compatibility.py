"""Record fresh dependency observations for the published review wheel."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from research_timeline.models import Event, ResearchTimeline

ROOT = Path(__file__).resolve().parent
CLI = Path(sys.executable).with_name("research-timeline.exe" if os.name == "nt" else "research-timeline")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", choices=("pydantic", "jsonschema", "typer-click"))
    args = parser.parse_args()
    versions = {key: version(key) for key in ("research-timeline", "pydantic", "jsonschema", "typer", "click", "rich")}
    if versions["research-timeline"] != "0.3.2":
        parser.error("Install research-timeline 0.3.2")
    print(json.dumps({"run": "fresh", "probe": args.probe, "python": sys.version.split()[0], "versions": versions}))
    fixture = json.loads((ROOT / "fixtures/dependency-control-timeline.json").read_text())
    event = fixture["events"][0]
    if args.probe == "pydantic":
        single = Event.model_validate(event)
        nested = ResearchTimeline.model_validate(fixture)
        print(json.dumps({"event_default": sorted(single.model_dump()),
                          "timeline_default": sorted(nested.model_dump()["events"][0]),
                          "event_alias": sorted(single.model_dump(by_alias=True)),
                          "timeline_alias": sorted(nested.model_dump(by_alias=True)["events"][0])}))
        return
    with TemporaryDirectory(prefix="timeline-dependencies-") as directory:
        root = Path(directory)
        path = root / "timeline.json"
        def run(*command):
            p = subprocess.run([CLI, *command], cwd=root, capture_output=True,
                               text=True, timeout=30, check=False,
                               env={**os.environ, "NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "400"})
            print(json.dumps({"command": list(command), "exit": p.returncode,
                              "stdout": p.stdout.replace(str(root), "<scratch>"),
                              "error": p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ""}))
        if args.probe == "jsonschema":
            path.write_text(json.dumps(fixture), encoding="utf-8")
            run("validate", "--file", path.name)
            event["date"] = "2025-02-30"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            run("validate", "--file", path.name)
        else:
            run("log", "--help")

if __name__ == "__main__":
    main()
