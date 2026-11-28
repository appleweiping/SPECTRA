# PAPER_PLAN (ARIS W3 input)

Three 2027 submissions built from one evidence base (the C27/H27 matrices). Each has a distinct
primary contribution so that the submissions do not compete with each other.

| Venue | Deadline | Format | Primary contribution | Framing |
|---|---|---|---|---|
| **ICCAD 2027** (lead) | ~April 2027 (2026 cycle: Apr 14) | ACM sigconf, 8 pages + 1 reference page, double-blind | The SPECTRA system: executable design-intent programs, diagnosis-driven repair, risk-ordered corner exchange; end-to-end and fixed-topology results | EDA method paper |
| **ICML 2027** | 2027-01-22 (abstract 01-14) | icml2027.sty, 8 pages + unlimited refs/appendix; Impact Statement and AI Use Statement required | LLM agents acting through executable, re-executable programs under hard evaluation budgets; budgeted lazy constraint generation with a learned main-effects forecast (cost analysis, ablations, backbone study) | ML method paper on program-structured action spaces for budgeted simulator-in-the-loop design |
| **NeurIPS 2027** (Evaluations & Datasets track, formerly Datasets & Benchmarks) | ~May 2027 (2026 cycle: May 6) | NeurIPS style (2026 kit until the 2027 kit is released), 9 pages + checklist; Croissant metadata with Responsible-AI fields required (`data/bench/croissant.json`) | SPECTRA-Bench and SPECTRA-Bench-H: certified, PVT-verified natural-language analog synthesis tasks, the open evaluation harness, and a nine-framework baseline study | Benchmark paper |

DAC 2027 is not targeted: its manuscript deadline (2026-11-18) passed and it requires the IEEE
template. The archived DAC draft stays in `paper/archive/2026_v1/`.

## Title (all venues; acronym form "MODEL: title")

SPECTRA: Specification-to-PVT-Closed Transistor-Level Analog Synthesis with Executable Design-Intent Programs.
NeurIPS D&B variant: SPECTRA-Bench: Certified Natural-Language Benchmarks for PVT-Robust Transistor-Level Analog Synthesis.

## Claims-evidence matrix (filled from results/h27_*.json once the matrices finish)

| Claim | Evidence | Status | Section |
|---|---|---|---|
| SPECTRA closes more held-out fixed-topology tasks than seven published frameworks and two optimizers under equal budgets | H27_FIX closure, Wilcoxon/Holm per task | pending | Exp. main |
| SPECTRA's PVT success on robust held-out tasks exceeds every baseline | H27_FIX PVT success | pending | Exp. main |
| SPECTRA beats AnalogCoder-style, Gen+TPE and the AMSnet-KG competitor end to end | H27_E2E closure | pending | Exp. main |
| Intent programs, diagnosis, refinement and the corner forecast each contribute | H27 ablations | pending | Ablation |
| Corner exchange cuts verification cost relative to full sweeps and random order | E6 forecast eval + verification logs | pending | Analysis |
| Results hold across backbones | Haiku/Opus backbone study | pending | Analysis |
| Transfer to AnalogGym/Xyce/GF180 | existing receipts (GPT era, labelled) + new AnalogGym run | pending | Analysis |

## Figures

| ID | Type | Description | Data source | Priority |
|---|---|---|---|---|
| F1 | framework | Specification -> intent program -> LUT sizing -> SPICE -> diagnosis -> repair -> corner exchange -> verifier; module names only, white background (drawn by Gemini from `docs/FIGURE_BRIEF.md`) | design | must |
| F2 | line | Anytime closure vs simulations and vs LLM calls, all rows | H27 raw events | must |
| F3 | heatmap | Per-family closure, all rows | aggregate JSON | must |
| F4 | bars | Verification cost per failed check: forecast vs prior vs random vs full sweep | E6 + logs | must |
| F5 | grid | 45-condition failure map of baseline designs vs SPECTRA | verifier records | nice |
| F6 | case study | intent program excerpt and repair trace for one held-out op-amp | raw run | must |

## Citation plan

Verified bibliography in `paper/refs.bib` (101 entries, see `docs/refs/CITATION_VERIFY_2026-11-28.md`).
Every new citation needs a DOI/arXiv/PMLR record checked before use.
