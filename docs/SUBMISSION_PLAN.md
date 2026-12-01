# 2027 Conference Submission Packages

The `paper/` directory provides three differentiated, double-anonymous 2027 top-conference manuscript packages sharing one verified experimental record (`results/`, `paper/shared/c27_numbers.tex`, and `paper/shared/tables/*.tex`). To respect conference dual-submission policies, each venue package targets a distinct primary contribution and community, and concurrent method submissions must not overlap in active review windows.

## Target Manuscripts

1. **ICML 2027 — Machine Learning & Bilevel Program Synthesis (`paper/icml2027/`, `paper/submission/spectra_icml2027.pdf`)**
   - **Title**: *SPECTRA: Symbolic Program Execution and Corner-Targeted Robust Analog Optimization*
   - **Primary focus**: Training-free bilevel program-lifted optimization (`gm/Id` design-intent programs + trust-region numerical search) coupled with lazy scenario generation under a charged batch early-exit separation oracle (Propositions 1–2, $2\times 2$ mechanistic factorial, native-protocol SOTA, plug-and-play optimizer transfer, and cross-tier scaling).
   - **Format**: Official `icml2027` two-column format (`<= 8` pages main body + Impact Statement + References + comprehensive Appendix A–M).

2. **ICCAD 2027 — Electronic Design Automation & Analog CAD (`paper/iccad2027/`, `paper/submission/spectra_iccad2027.pdf`)**
   - **Title**: *SPECTRA: Symbolic Program Execution and Corner-Targeted Robust Analog Sizing*
   - **Primary focus**: Foundry-level SKY130 BSIM4 `gm/Id` LUT compilation, static ERC, deterministic 4-channel transistor operating-point & sensitivity fault localization (91.6% Top-3 across 166 injected faults), physical SKY130 multi-corner failure laws (`ff/125C/1.98V` dominance), 45-corner PVT sign-off, and Pelgrom local-mismatch verification.
   - **Format**: ACM `acmart` (`sigconf, anonymous, review`), **7 pages** total (`<= 8` pages limit) built with `-usepretex="\def\SPECTRASUBMISSION{}"`, paired with the 21-page full technical version (`paper/submission/spectra_iccad2027_full_with_appendix.pdf`).

3. **NeurIPS 2027 Evaluations & Datasets Track — Benchmark & Locked Harness (`paper/neurips2027/`, `paper/submission/spectra_bench_neurips2027_ed.pdf`)**
   - **Title**: *SPECTRA-Bench: Specification-to-PVT Evaluation of Circuit Topology and Robust Analog Sizing*
   - **Primary focus**: Post-freeze SPICE-certified benchmark construction (`SPECTRA-Bench-H` + 31-task `AnalogGym` transfer suite + Croissant 1.0 metadata), locked condition-unit accounting, out-of-loop 45-corner PVT and Pelgrom mismatch verification, and empirical scaling/protocol laws across >6,500 evaluated cells (citing `SPECTRA` as the anonymized companion reference agent).
   - **Format**: Official `neurips_2027` Datasets & Benchmarks format (`<= 9` pages main body + References + Appendix + NeurIPS Paper Checklist).

## Rebuilding Deliverables

```bash
# Regenerate all aggregations, tables, macros, and plots
PYTHONPATH=. python3 scripts/aggregate_h27.py
PYTHONPATH=. python3 scripts/protocol_study.py
PYTHONPATH=. python3 scripts/h27_tables.py
PYTHONPATH=. python3 scripts/c27_numbers.py
PYTHONPATH=. python3 scripts/c27_figures.py

# Build anonymized review supplementary archive (< 35 MB)
bash scripts/make_supplementary.sh paper/submission/spectra_supplementary.tar.gz --review
```
