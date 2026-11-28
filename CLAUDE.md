# SPECTRA project notes

SPECTRA (SPECification-to-PVT-closed TRansistor-level Analog synthesis) is a training-free LLM-agent
framework for SKY130 analog synthesis and sizing. Research is organised with the ARIS workflow
(idea-stage/, refine-logs/, review-stage/, findings.md, NARRATIVE_REPORT.md, PAPER_PLAN.md).

## Pipeline Status

```yaml
stage: experiment-bridge
idea: executable gm/Id design-intent programs + four-channel diagnosis + trust-region repair + risk-ordered corner exchange
contract: refine-logs/EXPERIMENT_PLAN.md
baseline: nine clean-room framework rows (AnalogCoder, Gen+TPE, AMSgen/AMSnet-KG, ADO-LLM, AnaFlow, Artisan, AutoSizer, ATLAS, GLOVA)
training_status: training-free; LLM backbone claude-sonnet-5-5 via headless claude CLI
next: pilot v2 fixed-topology adapter, then full 36x3 and 61x3 matrices
last_updated: 2026-11-28
```

## Conventions

- Run experiments with `PYTHONPATH=. python3 -m scripts.run_bench --exp <EXP> ...`; raw cells land in
  `results/raw/<EXP>/<method>@<model>/<task>/s<seed>.json` with an independent verifier record.
- Experiment names must not end in `g` (the `results/raw/*g/` pattern is git-ignored for legacy runs).
- `SPECTRA_GLOBAL_SIM_SLOTS` caps concurrent ngspice processes per machine (set it to the core count).
- Never edit result JSON by hand; aggregate with scripts and regenerate paper macros.
