# Research-timeline 0.3.2 review reproductions

Can another tool read the timeline you just saved? In one synthetic case, both logging a NaN metric and validating the file succeeded. A strict JSON reader rejected the result. In another, a provenance export parsed successfully but returned no linked evidence in an RDF query.

For developers maintaining research tools and researchers exchanging records, these examples trace a field from input through persistence to a downstream reader.

- [Data integrity guide](docs/data-integrity-review-guide.md) and [coverage map](docs/data-integrity-review-guide.md#coverage-map) connect each example to its inputs, controls and observations.
- [Review methodology and worksheet](docs/review-methodology.md) show how to test a round trip and interpret a provenance query.

The [published follow-up](https://github.com/pyOpenSci/software-submission/issues/338#issuecomment-7435359425) belongs to [pyOpenSci submission #338](https://github.com/pyOpenSci/software-submission/issues/338). The public replay covers only the [author-designated 0.3.2 release](https://github.com/pyOpenSci/software-submission/issues/338#issuecomment-7420417877). Use the [wheel requirement](requirements/research-timeline-0.3.2-wheel.txt) for execution and the source revision for inspection.

| Release | Upstream source | Published wheel SHA-256 |
| --- | --- | --- |
| [0.3.2](https://pypi.org/project/research-timeline/0.3.2/) | [6809eaf](https://github.com/Strugiss/research-timeline/tree/6809eafecaf0181e110b38402f4c6adce25a4f26) | `703278be7a15db117dfd554dd77169fd45e853a100d3a62eabfe4fea8a979339` |

## Reproduction topics

| Topic | Examples | Instructions and observations |
| --- | --- | --- |
| Data integrity and contract consistency | Strict JSON; Python API / schema / CLI round trip | [Data integrity](data-integrity-and-contracts/README.md) |
| Dependency compatibility and reproducibility | Pydantic, jsonschema, Typer/Click paired environments | [Dependency compatibility](dependency-compatibility/README.md) |
| Research provenance and export integrity | DOI retention; PROV-O resource relationships | [Research provenance](research-provenance-and-exports/README.md) |

Each topic contains its own README, complete synthetic input files, relevant observed results, and a reproduction entry point. The two export checks share a single two-event timeline.

## Reproduce and verify

From the repository root, using Python 3.11 and a POSIX shell:

```sh
shasum -a 256 -c SHA256SUMS
python3.11 -m venv .venv
python=.venv/bin/python
"$python" -m pip install -r requirements/modern-runtime.txt
"$python" -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements/research-timeline-0.3.2-wheel.txt
"$python" -m pip check
"$python" data-integrity-and-contracts/reproduce_data_contracts.py
"$python" -m pip install "rdflib==7.6.0" "pyparsing==3.3.3"
"$python" research-provenance-and-exports/reproduce_export_integrity.py
```

Inspect the printed observations, including the CLI exit of 1 for default serialization and the 0 / 1 / 3 query rows for the original graph and two controls. The dependency comparisons use separate environments; follow their [instructions](dependency-compatibility/README.md). The wheel hash pins the reviewed artifact. The [runtime requirements](requirements/modern-runtime.txt) preserve recorded runtime pins; unpinned transitive dependencies may resolve differently. Fresh probes report their installed versions.

## Evidence conventions

- `fixtures/`: complete synthetic inputs.
- `observed/`: archived outputs or explicitly described summaries of actual observations.
- `controls/`: comparison artifacts, not outputs from a repaired upstream release.
- `reproduce_*.py`: fresh observation runners using temporary copies.
- `SHA256SUMS`: checksums of the distributed files.

The observed results derive from December 4, 2026 experiments on the published wheel with CPython 3.11.9 on macOS. Reorganization preserves the relevant archived fixture and output bytes; results tables are release-filtered or sanitized as identified. On December 5, 2026 the runners were rerun from a clean checkout following these instructions (CPython 3.11.9, macOS); exit codes and semantic observations matched the historical results, and fresh exports were byte-identical. Hashes of files written by `log` differ only through the `updated_at` date. Coverage excludes later releases and unlisted platform and dependency combinations.

All research examples are synthetic. AI assistance was used for technical probes and preparation of these reproduction materials. This repository contains supporting technical evidence, not the formal peer-review recommendation.
