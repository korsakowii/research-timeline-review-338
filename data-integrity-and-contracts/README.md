# Data integrity and contract consistency

The examples exercise the published research-timeline 0.3.2 wheel. See the [repository index](../README.md) for installation and artifact identity.

## Strict JSON

[Complete synthetic input](fixtures/metric-baseline.json) · [Historical observations](observed/strict-json-results.json).

| Metric | Log exit | Validate exit | Strict JSON parser |
| --- | ---: | ---: | --- |
| 0.5 | 0 | 0 | Accept |
| NaN | 0 | 0 | Reject |

A successful persisted document should be valid JSON. Unsupported numerical values can be rejected with a clear diagnostic.

## Python API, schema and CLI

[Original document](fixtures/minimal-timeline.json) · [Default API output](observed/default-api-serialization.json) · [Explicit serialization control](observed/explicit-api-serialization.json).

**Original event**

```json
{
  "id": "T4",
  "type": "milestone",
  "date": "2025-10-17",
  "description": "Independent positive control"
}
```

**Default API output**

```json
{
  "id": "T4",
  "type": "milestone",
  "date": "2025-10-17",
  "end_date": null,
  "description": "Independent positive control",
  "tags": [],
  "metrics": null,
  "evidence": null
}
```

The default output adds null fields which are rejected by the [published schema](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/schema/timeline.schema.json). The empty tags list is valid.

| Case | Python model | CLI exit |
| --- | --- | ---: |
| Original | Accept | 0 |
| Default API serialization | Accept | 1 |
| Explicit serialization control | Accept | 0 |

The explicit control uses `model_dump_json(by_alias=True, exclude_unset=True)`. This is a working control for the supplied fixture, not a general repair.

Further examples: [nested metric](fixtures/nested-metric.json), [numeric job ID](fixtures/numeric-job-id.json), [missing events](fixtures/missing-events.json). See the [observed validator results](observed/model-contract-results.json) for exact error paths. Model input coercion may be intentional; the check concerns the persisted-file contract.

## Reproduce

From the repository root, using the environment described in the index:

```sh
.venv/bin/python data-integrity-and-contracts/reproduce_data_contracts.py strict-json
.venv/bin/python data-integrity-and-contracts/reproduce_data_contracts.py round-trip
```

[Model implementation](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/src/research_timeline/models.py#L54-L97) · [File-format documentation](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/docs/file-format.md#L64-L77).

Historical results are release-filtered with paths updated for this layout. Actual values and fixture bytes are preserved. The wrapper generates fresh observations when run. A December 5, 2026 rerun matched all exit codes, parser outcomes and error paths; the archived serializations equal the fresh output formatted with two-space indentation.
