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
    ("heldout_robust", "heldout_sizing_robust.jsonl", "SPECTRA-Bench-H robust subset (fixed-topology view, 45 conditions)"),
    ("analoggym_sizing", "analoggym_sizing_tasks.jsonl",
     "AnalogGym-derived fixed-topology tasks (third-party testbenches and topologies, BSD-3-Clause; built after the "
     "method freeze)"),
    ("dev24_sizing", "dev24_sizing_tasks.jsonl", "Development split used for variant selection (fixed-topology view)"),
    ("dev12_e2e", "dev12_e2e_tasks.jsonl", "Development split used for variant selection (end-to-end view)"),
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
                     "cr": "http://mlcommons.org/croissant/", "dct": "http://purl.org/dc/terms/",
                     "rai": "http://mlcommons.org/croissant/RAI/"},
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "SPECTRA-Bench",
        "description": ("Natural-language transistor-level analog synthesis tasks on the SkyWater SKY130 PDK with "
                        "executable feasibility certificates; robust tasks are certified on 45 process, "
                        "temperature and supply conditions."),
        "license": "https://opensource.org/licenses/MIT",
        "citeAs": "Anonymous. SPECTRA-Bench. 2027.",
        "version": "1.1.0",
        "rai:dataCollection": ("Synthetic engineering tasks: parametric SKY130 reference circuits explored by "
                               "random-scalarization CMA-ES with ngspice; specifications derived from re-simulated "
                               "reference designs with tiered margins; 25 practitioner tasks written from textbook "
                               "specifications."),
        "rai:dataCollectionType": ["Simulation", "Manual Human Curation"],
        "rai:dataPreprocessingProtocol": ("Reference designs are refined toward the Pareto front and re-verified at TT "
                                          "or on all 45 process/temperature/supply conditions; tasks whose reference "
                                          "fails its derived specifications are discarded."),
        "rai:dataLimitations": ("Pre-layout simulation only (no parasitic extraction); one open PDK (SKY130) and one "
                                "simulator family (ngspice); feasibility is certified for 92 template-derived tasks "
                                "and the held-out suite, not for the 25 practitioner tasks."),
        "rai:dataBiases": ("Topologies come from 28 textbook templates and 12 families; specifications near each "
                           "template's frontier favour designs of that template family."),
        "rai:personalSensitiveInformation": "None. The dataset contains no personal or sensitive data.",
        "rai:dataUseCases": ("Benchmarking language-model agents, optimizers and hybrid methods for analog synthesis "
                             "and sizing under explicit simulation and model-call budgets. Not for certifying silicon."),
        "rai:dataSocialImpact": ("Lowers the cost of analog design exploration; results are simulator-specific and "
                                 "require foundry sign-off before fabrication."),
        "rai:dataReleaseMaintenancePlan": ("Content-addressed task files with manifests; new held-out suites use new "
                                           "seeds and never overwrite earlier files."),
        "distribution": dist,
        "recordSet": records,
    }
    out = ROOT / "data" / "bench" / "croissant.json"
    out.write_text(json.dumps(meta, indent=1))
    print("wrote", out, len(dist), "files")


if __name__ == "__main__":
    main()
