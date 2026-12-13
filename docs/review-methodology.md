# Reviewing a research-data round trip

## Plan the comparison

1. **Identify the installed artifact.** Start with the [setup commands](../README.md#reproduce-and-verify). Save the wheel digest, source commit, interpreter, installed versions and platform separately. The repository manifest verifies the distributed examples. The wheel hash checks the package used to run them.
2. **Predict the record a consumer needs.** Write down the event ID, field path, allowed type, presence and expected value. For [T10 and T11](../research-provenance-and-exports/fixtures/two-event-timeline.json), track each piece of evidence separately even when multiple fields encode identifiers.
3. **Preserve the original.** Give each operation its own disposable copy. Record before and after digests, exit and any allowed metadata changes such as updated_at. For a read-only operation or rejected write, specify whether bytes must remain unchanged and take snapshots immediately around that operation. The [saved metric observations](../data-integrity-and-contracts/observed/strict-json-results.json) concern successful writes. They leave failed-write preservation unverified.
4. **Use a separate reader.** Follow the [data runner](../data-integrity-and-contracts/reproduce_data_contracts.py) through strict decoding, model construction, Draft 7 errors and CLI exits. Compare serialized bytes with the original by field. Keep model coercion, invalid syntax and schema rejection distinct.
5. **Isolate environment effects.** Hold the wheel and [control input](../dependency-compatibility/fixtures/dependency-control-timeline.json) fixed. Compare the [paired environments](../dependency-compatibility/README.md#reproduce) one pair at a time. Preserve resolution failures, nested exceptions and successful controls with their actual versions.
6. **Record what a later change must preserve.** Keep the first adverse output. If the reader or extraction rule changes, record that separately. A future fix needs its own artifact identity and the same adverse and ordinary controls.

## Worked example

The [saved PROV graph](../research-provenance-and-exports/observed/prov-export.jsonld) parses. Can a reader find the person associated with the activity that generated each evidence entity? The [runner](../research-provenance-and-exports/reproduce_export_integrity.py) asks this question with SPARQL.

```sparql
PREFIX p: <http://www.w3.org/ns/prov#>
SELECT ?e ?a ?who WHERE {
  ?e a p:Entity ; p:wasGeneratedBy ?a .
  ?a a p:Activity ; p:wasAssociatedWith ?who .
  ?who a p:Person .
}
```

| Graph | Rows | What the comparison tells us |
|---|---:|---|
| [Original export](../research-provenance-and-exports/observed/prov-export.jsonld) | 0 | The relationship objects are literals. Their text resembles the resource IDs but cannot join to the typed subjects. |
| [Independently written Turtle](../research-provenance-and-exports/controls/independent-provenance-chain.ttl) | 1 | The same query can traverse one known chain. |
| [Reference encoding control](../research-provenance-and-exports/controls/resource-reference-control.jsonld) | 3 | Encoding generation and association targets as node references connects three evidence entities across two events. |

The [recorded results](../research-provenance-and-exports/observed/export-validation-results.json) count matching chains. Counting timeline events would give the wrong denominator. The runner constructs the last comparison in memory. Both controls are synthetic. The comparison isolates the effect of encoding on this query and leaves broader format conformance and later releases untested.

## Copyable check worksheet

```text
Public contract / version / source revision =
Wheel and digest / interpreter / platform / installed dependencies =
Synthetic fixture and digest / event ID / field path or RDF predicate =
Expected type, presence, value or join cardinality =
Operation / allowed writes / expected exit / protected bytes =
Ordinary control / adverse input / single changed factor =
Independent reader or query / expected failure signal =
Commands / observed exits / before and after digests / saved output =
Parse result / schema paths / model keys / CLI or consumer result =
Observed loss or mismatch / possible confounders =
Unverified paths / correction or later build and matched recheck =
```

[Coverage map](data-integrity-review-guide.md#coverage-map) · [Topic index](../README.md#reproduction-topics)
