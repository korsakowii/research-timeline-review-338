"""Fresh DOI-retention and RDF-query observations for the same synthetic timeline."""
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parent
CLI = Path(sys.executable).with_name("research-timeline.exe" if os.name == "nt" else "research-timeline")
PROV = Namespace("http://www.w3.org/ns/prov#")
QUERY = """
PREFIX p: <http://www.w3.org/ns/prov#>
SELECT ?e ?a ?who WHERE {
  ?e a p:Entity ; p:wasGeneratedBy ?a .
  ?a a p:Activity ; p:wasAssociatedWith ?who .
  ?who a p:Person .
}
"""

def main():
    if version("research-timeline") != "0.3.2":
        sys.exit("Install research-timeline 0.3.2")
    print(json.dumps({"run": "fresh", "release": version("research-timeline"),
                      "python": sys.version.split()[0], "rdflib": version("rdflib")}))
    raw_input = (ROOT / "fixtures/two-event-timeline.json").read_bytes()
    data = json.loads(raw_input)
    doi = data["events"][0]["evidence"]["doi"]
    link = data["events"][1]["evidence"]["data_links"][0]
    with TemporaryDirectory(prefix="timeline-exports-") as directory:
        root = Path(directory)
        (root / "timeline.json").write_bytes(raw_input)
        def cli(*args):
            p = subprocess.run([CLI, *args], cwd=root, capture_output=True,
                               text=True, timeout=30, check=False)
            print(json.dumps({"command": list(args), "exit": p.returncode}))
            if p.returncode:
                raise SystemExit("CLI failed; inspect installed environment")
        cli("validate", "--file", "timeline.json")
        for name in ("jsonld", "markdown", "prov"):
            cli("export", "--file", "timeline.json", "--format", name, "--output", name + ".txt")
        raw = (root / "jsonld.txt").read_text()
        markdown = (root / "markdown.txt").read_text()
        prov = (root / "prov.txt").read_text()
        events = {item["identifier"]: item for item in json.loads(raw)["hasPart"]}
        print(json.dumps({"finding": "doi-retention",
                          "T10": events["T10"].get("subjectOf"),
                          "T11": events["T11"].get("subjectOf"),
                          "structured_doi_in_jsonld": doi in raw,
                          "structured_doi_in_markdown": doi in markdown,
                          "control_link_in_jsonld": link in raw}, indent=2))
        graph = Graph().parse(data=prov, format="json-ld")
        control = Graph().parse(data=(ROOT / "controls/independent-provenance-chain.ttl").read_text(), format="turtle")
        corrected = json.loads(prov)
        for node in corrected["@graph"]:
            if isinstance(node.get("prov:wasGeneratedBy"), str):
                node["prov:wasGeneratedBy"] = {"@id": node["prov:wasGeneratedBy"]}
            if "prov:wasAssociatedWith" in node:
                node["prov:wasAssociatedWith"] = [
                    {"@id": item} if isinstance(item, str) else item
                    for item in node["prov:wasAssociatedWith"]
                ]
        encoded = Graph().parse(data=json.dumps(corrected), format="json-ld")
        print(json.dumps({"finding": "prov-resource-references",
                          "generated_target_types": sorted({type(x).__name__ for x in graph.objects(predicate=PROV.wasGeneratedBy)}),
                          "association_target_types": sorted({type(x).__name__ for x in graph.objects(predicate=PROV.wasAssociatedWith)}),
                          "original_query_rows": len(graph.query(QUERY)),
                          "independent_control_rows": len(control.query(QUERY)),
                          "reference_encoding_control_rows": len(encoded.query(QUERY))}, indent=2))

if __name__ == "__main__":
    main()
