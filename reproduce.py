"""Print fresh A01 and A02 observations from an installed release wheel."""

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
FIXTURES = ROOT / "fixtures"
CLI = Path(sys.executable).with_name(
    "research-timeline.exe" if os.name == "nt" else "research-timeline"
)
RELEASE = version("research-timeline")


def emit(**record):
    print(json.dumps(record))


def cli_exit(path, *args):
    result = subprocess.run(
        [CLI, *args, "--file", path.name],
        cwd=path.parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
        check=False,
    )
    return result.returncode


def reject_constant(token):
    raise ValueError(f"Non-JSON constant {token}")


def state(path):
    raw = path.read_bytes()
    try:
        json.loads(raw, parse_float=Decimal, parse_constant=reject_constant)
        strict_json = True
    except ValueError:
        strict_json = False
    return {"length": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "strict_json": strict_json}


def check_a01(scratch):
    baseline = (FIXTURES / "a01" / f"metric-v{RELEASE}.json").read_bytes()
    metrics = [("--z-score", "0.5"), ("--z-score", "NaN")]
    if RELEASE == "0.3.2":
        event = ("log", "T4", "--type", "milestone", "--date", "2025-10-17",
                 "--desc", "Synthetic measurement")
    else:
        event = ("log", "T2", "--type", "control", "--desc", "New event")
        metrics += [("--z-score", "Infinity"), ("--z-combined", "-Infinity")]
    path = scratch / "metric.json"
    for option, value in metrics:
        path.write_bytes(baseline)
        before = state(path)
        code = cli_exit(path, *event, f"{option}={value}")
        emit(case="A01a", option=option, value=value, log_exit=code,
             validate_after_exit=cli_exit(path, "validate"), before=before, after=state(path))

    if RELEASE == "0.4.0":
        for label in ("finite", "range-exceeds-float"):
            path = scratch / f"{label}.json"
            path.write_bytes((FIXTURES / "a01" / path.name).read_bytes())
            before = state(path)
            validate = cli_exit(path, "validate")
            remove = cli_exit(path, "remove", "T2", "--yes")
            emit(case="A01b", fixture=path.name, validate_before_exit=validate,
                 remove_exit=remove, before=before, after=state(path))


def check_a02(scratch):
    schema = files("research_timeline").joinpath("timeline.schema.json").read_bytes()
    validator = Draft7Validator(json.loads(schema), format_checker=Draft7Validator.FORMAT_CHECKER)
    emit(schema_sha256=hashlib.sha256(schema).hexdigest())
    fixtures = FIXTURES / "a02"
    if RELEASE == "0.3.2":
        fixtures /= "v0.3.2"

    baseline = (fixtures / "minimal.json").read_bytes()
    model = ResearchTimeline.model_validate_json(baseline)
    default = model.model_dump_json().encode()
    explicit = model.model_dump_json(by_alias=True, exclude_unset=True).encode()
    cases = {"minimal": baseline, "default": default, "explicit": explicit}
    for sample in sorted(fixtures.glob("*.json")):
        if sample.stem not in cases:
            cases[sample.stem] = sample.read_bytes()

    for label, raw in cases.items():
        path = scratch / f"{label}.json"
        path.write_bytes(raw)
        errors = [list(error.absolute_path) for error in validator.iter_errors(json.loads(raw))]
        try:
            loaded = ResearchTimeline.model_validate_json(raw)
        except ValidationError:
            loaded = None
        emit(case="A02", fixture=path.name, cli_exit=cli_exit(path, "validate"),
             draft7_error_paths=errors, model_accepts=loaded is not None,
             same_event_values=loaded is not None and loaded.events == model.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=("a01", "a02", "all"), default="all")
    args = parser.parse_args()
    if RELEASE not in {"0.3.2", "0.4.0"}:
        parser.error(f"Expected research-timeline 0.3.2 or 0.4.0, found {RELEASE}")

    packages = ("research-timeline", "jsonschema", "pydantic", "typer", "rich")
    emit(run="fresh", python=sys.version.split()[0],
         packages={name: version(name) for name in packages})
    with TemporaryDirectory(prefix="research-timeline-repro-") as temp:
        scratch = Path(temp)
        if args.case in ("a01", "all"):
            check_a01(scratch)
        if args.case in ("a02", "all"):
            check_a02(scratch)


if __name__ == "__main__":
    main()
