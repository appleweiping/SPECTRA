"""Write Croissant 1.0 metadata (data/bench/croissant.json) for SPECTRA-Bench and SPECTRA-Bench-H."""
from __future__ import annotations

import hashlib
import json

from spectra.paths import ROOT

FILES = [
    ("all_tasks", "all_tasks.jsonl", "SPECTRA-Bench v1 end-to-end tasks (117)"),
    ("designer_tasks", "designer_tasks.jsonl", "Practitioner tasks without certificates (25)"),
    ("sizing36", "paper_sizing_tasks.jsonl", "Fixed-topology view, 36 tasks"),
    ("sizing92", "all_sizing_tasks.jsonl", "Fixed-topology view, 92 tasks"),
    ("heldout", "heldout_tasks.jsonl", "SPECTRA-Bench-H held-out tasks (end-to-end view)"),
    ("heldout_sizing", "heldout_sizing_tasks.jsonl", "SPECTRA-Bench-H held-out tasks (fixed-topology view)"),
]


def main():
    dist, records = [], []
    for fid, name, desc in FILES:
        p = ROOT / "data" / "bench" / name
        if not p.exists():
            continue
        dist.append({"@type": "cr:FileObject", "@id": fid, "name": name, "description": desc,
                     "contentUrl": f"data/bench/{name}", "encodingFormat": "application/jsonlines",
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
        records.append({"@type": "cr:RecordSet", "@id": f"{fid}_records", "name": f"{fid}_records",
                        "field": [
                            {"@type": "cr:Field", "@id": f"{fid}/{k}", "name": k, "dataType": t,
                             "source": {"fileObject": {"@id": fid}, "extract": {"jsonPath": f"$.{k}"}}}
                            for k, t in (("id", "sc:Text"), ("family", "sc:Text"), ("nl_spec", "sc:Text"),
                                         ("robust", "sc:Boolean"), ("specs", "sc:Text"))]})
    meta = {
        "@context": {"@vocab": "https://schema.org/", "sc": "https://schema.org/",
                     "cr": "http://mlcommons.org/croissant/", "dct": "http://purl.org/dc/terms/"},
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "SPECTRA-Bench",
        "description": ("Natural-language transistor-level analog synthesis tasks on the SkyWater SKY130 PDK with "
                        "executable feasibility certificates; robust tasks are certified on 45 process, "
                        "temperature and supply conditions."),
        "license": "https://opensource.org/licenses/MIT",
        "citeAs": "Anonymous. SPECTRA-Bench. 2027.",
        "version": "1.1.0",
        "distribution": dist,
        "recordSet": records,
    }
    out = ROOT / "data" / "bench" / "croissant.json"
    out.write_text(json.dumps(meta, indent=1))
    print("wrote", out, len(dist), "files")


if __name__ == "__main__":
    main()
