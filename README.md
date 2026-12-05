# research-timeline 0.3.2 — reproduction evidence

Synthetic reproduction materials for [pyOpenSci software submission #338](https://github.com/pyOpenSci/software-submission/issues/338), organized around data validation and reproducibility. The [author-designated final-check release](https://github.com/pyOpenSci/software-submission/issues/338#issuecomment-7420417877) is the sole target of this index.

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

The dependency comparisons use separate environments; follow their [instructions](dependency-compatibility/README.md). The wheel hash pins the reviewed artifact. The [runtime requirements](requirements/modern-runtime.txt) preserve recorded runtime pins; unpinned transitive dependencies may resolve differently. Fresh probes report their installed versions.

## Evidence conventions

- `fixtures/`: complete synthetic inputs.
- `observed/`: archived outputs or explicitly described summaries of actual observations.
- `controls/`: comparison artifacts, not outputs from a repaired upstream release.
- `reproduce_*.py`: fresh observation runners using temporary copies.
- `SHA256SUMS`: checksums of the distributed files.

The observed results derive from December 4, 2026 experiments on the published wheel with CPython 3.11.9 on macOS. Reorganization preserves the relevant archived fixture and output bytes; results tables are release-filtered or sanitized as identified. On December 5, 2026 the runners were rerun from a clean checkout following these instructions (CPython 3.11.9, macOS); exit codes and semantic observations matched the historical results, and fresh exports were byte-identical. Hashes of files written by `log` differ only through the `updated_at` date. These probes do not establish exhaustive platform or dependency coverage.

All research examples are synthetic. AI assistance was used for technical probes and preparation of these reproduction materials. This repository contains supporting technical evidence, not the formal peer-review recommendation.
