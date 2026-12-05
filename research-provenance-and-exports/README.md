# Research provenance and export integrity

Both checks use [one complete two-event timeline](fixtures/two-event-timeline.json). The DOI values are synthetic identifiers and are not intended to resolve to publications.

## DOI retention

[Author's stated evidence-export behavior](https://github.com/pyOpenSci/software-submission/issues/338#issuecomment-7420417877) · [JSON-LD implementation](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/src/research_timeline/cli.py#L813-L825).

| Event evidence | JSON-LD | Markdown |
| --- | --- | --- |
| T10 — standalone evidence.doi | Omitted | Retained |
| T11 — DOI URL in data_links | Retained | Retained |
| T11 — job_ids | Retained | Retained |

Inspect the [actual JSON-LD output](observed/jsonld-export.jsonld), [Markdown output](observed/markdown-export.md) and [recorded results](observed/export-validation-results.json).

## PROV-O resource references

In the exported prefix-only context, the first form creates an RDF literal rather than a resource reference. The second form is one possible explicit resource encoding.

```json
"prov:wasGeneratedBy": "urn:research-timeline:synthetic-replay:event:T10"
```

```json
"prov:wasGeneratedBy": {"@id": "urn:research-timeline:synthetic-replay:event:T10"}
```

The association relationships require the same resource semantics. A standard SPARQL join follows evidence → activity → person.

| Graph | Observed query rows |
| --- | ---: |
| [Actual PROV export](observed/prov-export.jsonld) | 0 |
| [Independent one-chain Turtle control](controls/independent-provenance-chain.ttl) | 1 |
| [Copy with only reference encoding changed](controls/resource-reference-control.jsonld) | 3 |

The controls isolate the encoding issue; they are not outputs from a patched upstream release. Three evidence entities occur across the two events. Parsing the original document succeeds, but the resource relationships do not connect as intended.

## Reproduce

From the repository root, after following the [installation instructions](../README.md):

```sh
.venv/bin/python -m pip install "rdflib==7.6.0" "pyparsing==3.3.3"
.venv/bin/python research-provenance-and-exports/reproduce_export_integrity.py
```

[Observed environment](requirements/observed-export-environment.txt) · [PROV implementation](https://github.com/Strugiss/research-timeline/blob/6809eafecaf0181e110b38402f4c6adce25a4f26/src/research_timeline/cli.py#L831-L916) · [PROV-O](https://www.w3.org/TR/prov-o/) · [JSON-LD](https://www.w3.org/TR/json-ld11/).

The checked-in exports and controls are byte-preserved historical artifacts. The runner prints fresh observations in a scratch directory. A December 5, 2026 rerun reproduced byte-identical JSON-LD, Markdown and PROV exports and query rows 0 / 1 / 3.
