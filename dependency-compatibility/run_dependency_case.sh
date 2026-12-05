#!/usr/bin/env bash
# Run one comparison in a fresh temporary Python 3.11 environment.
set -euo pipefail
cd "$(dirname "$0")"
case_name="${1:-}"
pydantic=2.14.4
schema=4.26.0
typer=0.29.3
click=8.5.1
case "$case_name" in
  pydantic-floor) pydantic=2.5.0; typer=0.28.0; probe=pydantic ;;
  pydantic-control) typer=0.28.0; probe=pydantic ;;
  jsonschema-floor) schema=4.0.0; probe=jsonschema ;;
  jsonschema-control) probe=jsonschema ;;
  typer-click-mismatch) typer=0.9.0; probe=typer-click ;;
  typer-click-control) typer=0.9.0; click=8.1.8; probe=typer-click ;;
  *) echo "Choose pydantic-floor, pydantic-control, jsonschema-floor, jsonschema-control, typer-click-mismatch, or typer-click-control" >&2; exit 2 ;;
esac
scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
python3.11 -m venv "$scratch/env"
python="$scratch/env/bin/python"
"$python" -m pip install "pydantic==$pydantic" "jsonschema==$schema" "typer==$typer" "click==$click" "rich==15.0.0"
"$python" -m pip install --only-binary=:all: --no-deps --require-hashes -r ../requirements/research-timeline-0.3.2-wheel.txt
"$python" -m pip check
"$python" reproduce_dependency_compatibility.py "$probe"
