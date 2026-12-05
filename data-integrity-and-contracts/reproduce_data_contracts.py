"""Fresh strict-JSON and model/file-contract observations for release 0.3.2."""
import argparse
from decimal import Decimal
import hashlib
from importlib.metadata import version
from importlib.resources import files
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from jsonschema import Draft7Validator
from pydantic import ValidationError
from research_timeline.models import ResearchTimeline

ROOT = Path(__file__).resolve().parent
CLI = Path(sys.executable).with_name("research-timeline.exe" if os.name == "nt" else "research-timeline")

def report(**row):
    print(json.dumps(row))

def cli_exit(path, *args):
    return subprocess.run([CLI, *args, "--file", path.name], cwd=path.parent,
                          capture_output=True, timeout=30, check=False).returncode

def reject_constant(value):
    raise ValueError("Non-JSON constant: " + value)

def state(path):
    raw = path.read_bytes()
    try:
        json.loads(raw, parse_float=Decimal, parse_constant=reject_constant)
        strict = True
    except ValueError:
        strict = False
    return {"strict_json": strict, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}

def strict_json_probe(root):
    original = (ROOT / "fixtures/metric-baseline.json").read_bytes()
    path = root / "timeline.json"
    for value in ("0.5", "NaN"):
        path.write_bytes(original)
        before = state(path)
        code = cli_exit(path, "log", "T4", "--type", "milestone", "--date", "2025-10-17",
                        "--desc", "Synthetic measurement", "--z-score=" + value)
        report(check="strict-json", value=value, log_exit=code,
               validate_exit=cli_exit(path, "validate"), before=before, after=state(path))

def round_trip_probe(root):
    schema = files("research_timeline").joinpath("timeline.schema.json").read_bytes()
    validator = Draft7Validator(json.loads(schema), format_checker=Draft7Validator.FORMAT_CHECKER)
    source = (ROOT / "fixtures/minimal-timeline.json").read_bytes()
    model = ResearchTimeline.model_validate_json(source)
    cases = {"original": source,
             "default-api-serialization": model.model_dump_json().encode(),
             "explicit-api-serialization": model.model_dump_json(by_alias=True, exclude_unset=True).encode()}
    for name in ("nested-metric", "numeric-job-id", "missing-events"):
        cases[name] = (ROOT / "fixtures" / (name + ".json")).read_bytes()
    for name, raw in cases.items():
        path = root / (name + ".json")
        path.write_bytes(raw)
        try:
            reloaded = ResearchTimeline.model_validate_json(raw)
        except ValidationError:
            reloaded = None
        report(check="model-file-contract", case=name, cli_exit=cli_exit(path, "validate"),
               model_accepts=reloaded is not None,
               same_event_values=reloaded is not None and reloaded.events == model.events,
               schema_errors=[list(e.absolute_path) for e in validator.iter_errors(json.loads(raw))])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", nargs="?", choices=("strict-json", "round-trip", "all"), default="all")
    args = parser.parse_args()
    if version("research-timeline") != "0.3.2":
        parser.error("Install research-timeline 0.3.2")
    report(run="fresh", python=sys.version.split()[0],
           versions={n: version(n) for n in ("research-timeline", "pydantic", "jsonschema", "typer", "rich")})
    with TemporaryDirectory(prefix="timeline-contracts-") as directory:
        root = Path(directory)
        if args.check in ("strict-json", "all"):
            strict_json_probe(root)
        if args.check in ("round-trip", "all"):
            round_trip_probe(root)

if __name__ == "__main__":
    main()
