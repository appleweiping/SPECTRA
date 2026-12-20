# Datasheet: SPECTRA-Bench and SPECTRA-Bench-H

Format follows "Datasheets for Datasets" (Gebru et al.). Machine-readable metadata:
`data/bench/croissant.json` (Croissant 1.0).

## Motivation

- **Purpose.** Evaluate systems that turn a natural-language analog specification into a
  transistor-level SKY130 netlist that meets quantitative targets at the typical corner and, for
  robust tasks, on all 45 process/temperature/supply conditions. Existing LLM analog benchmarks use
  level-1 device models, functional pass/fail checks or nominal-only targets; sizing suites fix the
  topology and do not provide natural-language tasks with proven feasibility.
- **Creators / funding.** Withheld for double-blind review.

## Composition

- **Instances.** Each task is one JSON object: family, natural-language specification, port
  interface (implicit in the family), testbench constants, constraint list (metric, comparator,
  value), robust flag, tier, and for the fixed-topology track the template name and raw variable box.
- **SPECTRA-Bench (v1).** 117 tasks over 12 families: 92 certified tasks derived from 28 parametric
  reference templates (tiers 1-3, 19 robust) and 25 practitioner tasks written from textbook
  specifications. Fixed-topology views: 36 tasks (6 families) and 92 tasks (12 families).
- **SPECTRA-Bench-H (held-out).** 60 slots over the same 12 families: three 45-condition robust
  tasks and two near-frontier (tier-3) nominal tasks per family, generated under a fixed post-freeze random state after the
  method freeze from archive points not used by v1 (`data/bench/heldout_manifest.json` lists the
  frozen source tree digests and any slot that failed certification).
- **Held-out construction rules.** Every held-out reference lies at least 0.1000 (RMS distance in
  normalised variable space) from every v1 reference of the same template; every task constrains
  its family's defining metric; uncertifiable slots are listed in `slots_failed`, never replaced.
  Application-circuit archives concentrate at small closed-loop gains, which the targets inherit.
- **Labels / certificates.** Each certified task has an executable reference design (hidden from
  agents) that passes every constraint on TT or on all 45 conditions when re-simulated with
  ngspice-42 and the SKY130 BSIM4 models shipped in `pdk/sky130`.
- **Missing information.** Practitioner tasks have no certificate; they test generalization beyond
  the templates. No layout or parasitic extraction is included.
- **Sensitive data.** None (synthetic engineering specifications).

## Collection process

- Template exploration: random-scalarization CMA-ES over each template (17,390 SPICE evaluations),
  archives in `data/explore/`.
- Task derivation: random-utility pick of a near-Pareto archive point, frontier refinement by
  CMA-ES on worst-case conditions, tiered margins (tier 3: 1 dB gain, 0.95x bandwidth, 1.05x power),
  rounding, rendering to text (`spectra/bench/nl.py`), and re-verification of the reference.
- Simulator and models: ngspice-42 (KLU), SKY130 1.8 V BSIM4 FET, PNP, poly resistor and mismatch
  models (Apache-2.0).

## Uses

- Intended: benchmarking LLM agents, optimizers and hybrid systems for analog synthesis and sizing
  under explicit LLM-call and simulation budgets; studying PVT closure strategies.
- Not intended: certifying silicon. Results are pre-layout and simulator-specific.

## Distribution and maintenance

- License: code MIT-compatible repository license; PDK model files Apache-2.0 (SkyWater); task files
  released with the repository under the same license as the code.
- Evaluation harness: `scripts/run_bench.py` with the independent verifier; aggregation and
  pre-registered statistics in `scripts/aggregate_c27.py`.
- Versioning: task files are content-addressed in `data/bench/*_manifest.json`; new held-out suites
  are generated with new seeds and never overwrite earlier files.
