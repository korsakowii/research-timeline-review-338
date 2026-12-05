# research-timeline reproduction evidence

Two synthetic checks for [pyOpenSci submission #338](https://github.com/pyOpenSci/software-submission/issues/338). A01 checks strict JSON and file preservation after a failed write. A02 checks whether a timeline serialized by the Python API can be read by the same release's CLI and Draft-07 schema.

| PyPI wheel | Upstream source | Wheel SHA-256 |
| --- | --- | --- |
| [0.3.2](https://pypi.org/project/research-timeline/0.3.2/) | [6809eaf](https://github.com/Strugiss/research-timeline/tree/6809eafecaf0181e110b38402f4c6adce25a4f26) | `703278be7a15db117dfd554dd77169fd45e853a100d3a62eabfe4fea8a979339` |
| [0.4.0](https://pypi.org/project/research-timeline/0.4.0/) | [9f3dd0a](https://github.com/Strugiss/research-timeline/tree/9f3dd0aef4f4abe25f80c908aa391aeaaa818ef1) | `b9efd86fdc7563603b56e3d59c86ed6fb0a024d79381bc0001589532dd171e0f` |

Version 0.3.2 is the review target. Version 0.4.0 is a separate comparison.

## Run

From the repository root, use Python 3.11. Run the shell block once per release, setting `release` to `0.3.2` or `0.4.0`. The script only writes copies or generated outputs inside a fresh temporary directory. Its JSON Lines report includes individual CLI exit codes.

```sh
shasum -a 256 -c SHA256SUMS
release=0.4.0
python3.11 -m venv ".venv-$release"
python=".venv-$release/bin/python"
"$python" -m pip install -r requirements/runtime.txt
"$python" -m pip install --only-binary=:all: --no-deps --require-hashes -r "requirements/wheel-$release.txt"
"$python" reproduce.py
```

Pass `a01` or `a02` to run one check. The historical runs used Python 3.11.9 on macOS with the listed runtime dependency versions and, for the metric JSON syntax checks, Node.js 24.5.0. The wrapper uses Python's JSON parser with bare NaN/Infinity rejection and decimal parsing. For both wheels the installed schema SHA-256 was `1b9527695637175486fd466ced72a0d67c4b6d0b1e7dc0cdcb4a888d06f393be`.

The tables and machine-readable results below record the actual December 4, 2026 runs. The packaging check verified fixture bytes and wrapper syntax. Running the wrapper produces fresh observations. Date defaults can change output bytes across days, so compare exit codes, parse results and whether the before/after hashes differ within each run. The manifest fixes the distributed bytes.

## A01 · Strict JSON and file preservation

A successful write should leave a strictly parseable timeline. A failed modification should preserve the original bytes. The normal metric control uses `0.5`.

| Wheel | Metric value written by `log` | Historical result |
| --- | --- | --- |
| 0.3.2 | `0.5` | Log 0, validate 0, strict JSON parser accepted |
| 0.3.2 | `NaN` | Log 0, validate 0, strict JSON parser rejected the saved bare `NaN` |
| 0.4.0 | `0.5` | Log 0, strict JSON parser accepted |
| 0.4.0 | `NaN`, `Infinity`, `-Infinity` | Log 1 for each, original SHA-256 preserved |

The v0.4.0 failed-write comparison starts with two complete, strictly parseable synthetic timelines. The JSON number `1e400` is finite in decimal arithmetic and exceeds the range of a Python float. `evidence.quality` is an arbitrary synthetic extension field. Both cases run `validate`, then `remove T2 --yes` on a scratch copy.

| Input | Validate before | Remove | Strict JSON after | Bytes before → after |
| --- | ---: | ---: | --- | ---: |
| [Finite control · 0.5](fixtures/a01/finite.json) | 0 | 0 | Accepted | 641 → 549 |
| [Range boundary · 1e400](fixtures/a01/range-exceeds-float.json) | 0 | 1 | Rejected | 643 → 466 |

The boundary case changes the source SHA-256 despite the failed command. This observation concerns serialization during a local CLI write. See [historical exit codes, sizes and before/after SHA-256](results/a01.json) and the [pinned v0.4.0 write path](https://github.com/Strugiss/research-timeline/blob/9f3dd0aef4f4abe25f80c908aa391aeaaa818ef1/src/research_timeline/cli.py#L455-L467).

## A02 · Python model and persisted JSON

Start with the [complete v0.4.0 baseline](fixtures/a02/minimal.json), load it with `ResearchTimeline.model_validate_json` and write the result of `model.model_dump_json()` to a separate file. The one event changes as follows.

```diff
 {
   "id": "T1",
   "type": "baseline",
   "date": "2026-01-03",
-  "description": "Minimal event"
+  "end_date": null,
+  "description": "Minimal event",
+  "tags": [],
+  "metrics": null,
+  "evidence": null
 }
```

The CLI and Draft-07 schema reject the three nulls. The empty tags array is valid. On both wheels, the original passes, the default dump fails file validation at those three paths and the explicit dump with `by_alias=True, exclude_unset=True` passes and retains the event values. The Python model accepts all three. The [default](fixtures/a02/default.json) and [explicit](fixtures/a02/explicit.json) files capture the historical v0.4.0 outputs. The v0.3.2 run used its [own synthetic baseline](fixtures/a02/v0.3.2/minimal.json). The explicit flags are a working control for the supplied inputs.

| v0.4.0 variant | Model | Draft-07 | CLI exit |
| --- | --- | --- | ---: |
| [Baseline with omitted optionals](fixtures/a02/minimal.json) | Accept | Accept | 0 |
| [Default dump with explicit nulls](fixtures/a02/default.json) | Accept | Reject | 1 |
| [Explicit dump with omitted unset fields](fixtures/a02/explicit.json) | Accept | Accept | 0 |
| [Nested metric](fixtures/a02/nested-metric.json) | Accept | Reject | 1 |
| [Scalar metric](fixtures/a02/scalar-metric.json) | Accept | Accept | 0 |
| [Numeric job ID](fixtures/a02/non-string-job.json) | Accept | Reject | 1 |
| [String job ID](fixtures/a02/string-job.json) | Accept | Accept | 0 |
| [Omitted events](fixtures/a02/missing-events.json) | Accept | Reject | 1 |
| [Empty events](fixtures/a02/empty-events.json) | Accept | Accept | 0 |
| [Integer date · ancillary coercion check](fixtures/a02/integer-date.json) | Accept | Reject | 1 |

The release's file-format documentation describes `events` as optional. Its schema requires the key and allows an empty list. See the [historical validator results](results/a02.json), [v0.4.0 model](https://github.com/Strugiss/research-timeline/blob/9f3dd0aef4f4abe25f80c908aa391aeaaa818ef1/src/research_timeline/models.py#L54-L97), [schema](https://github.com/Strugiss/research-timeline/blob/9f3dd0aef4f4abe25f80c908aa391aeaaa818ef1/schema/timeline.schema.json) and [file format](https://github.com/Strugiss/research-timeline/blob/9f3dd0aef4f4abe25f80c908aa391aeaaa818ef1/docs/file-format.md#L64-L77).

The fixtures are synthetic. AI assistance was used for the historical probes and preparation of this reproduction bundle.
