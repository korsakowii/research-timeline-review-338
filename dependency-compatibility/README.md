# Dependency compatibility and reproducibility

These matched comparisons exercise dependency ranges allowed by [the release metadata](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/pyproject.toml#L29-L36). Each pair changes one direct dependency; transitive dependencies may differ. These are targeted smoke probes, not entire test suites on every environment.

[Complete shared input](fixtures/dependency-control-timeline.json) · [Historical versions and observations](observed/dependency-comparison-results.json).

| Pair | Dependency combination | Actual result |
| --- | --- | --- |
| Pydantic floor | 2.5.0; Typer 0.28.0 | Default keys: event_type / event_date |
| Pydantic control | 2.14.4; Typer 0.28.0 | Default keys: type / date |
| jsonschema floor | 4.0.0 | Valid input: exit 1; FORMAT_CHECKER absent |
| jsonschema control | 4.26.0 | Valid input: exit 0; invalid date: exit 1 |
| Typer/Click mismatch | 0.9.0 / 8.5.1 | log --help: exit 1; make_metavar TypeError |
| Typer/Click control | 0.9.0 / 8.1.8 | log --help: exit 0 |

The Pydantic pair uses Typer 0.28.0 because the newer Typer release requires a higher Pydantic minimum. The initial dependency-resolution conflict is distinct from the recorded runtime observations.

## Reproduce

Run from this directory. Each case creates a separate temporary Python 3.11 virtual environment, pins the selected direct dependencies, verifies the published wheel hash and reports the installed versions.

```sh
bash run_dependency_case.sh pydantic-floor
bash run_dependency_case.sh pydantic-control
bash run_dependency_case.sh jsonschema-floor
bash run_dependency_case.sh jsonschema-control
bash run_dependency_case.sh typer-click-mismatch
bash run_dependency_case.sh typer-click-control
```

Historical summaries preserve observed exit codes, key sets and terminal exception messages, while omitting private traceback paths. A December 5, 2026 rerun of all six cases reproduced the recorded versions, exit codes, key sets and exception messages. Fresh runs may differ as environments change.

[Alias configuration](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/src/research_timeline/models.py#L54-L66) · [Validation implementation](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/src/research_timeline/cli.py#L119-L122).
