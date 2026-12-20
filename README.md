# SPECTRA: Symbolic Program Execution and Corner-Targeted Robust Analog Optimization

**SPECTRA** is a training-free bilevel analog synthesis and transistor-sizing framework that compiles natural-language circuit specifications into **45-corner PVT-verified** and **Pelgrom-mismatch-checked** SKY130 130 nm BSIM4 netlists under strict SPICE simulation and language-model call budgets.

Alongside the framework, this repository releases **SPECTRA-Bench** and **SPECTRA-Bench-H**: a post-freeze SPICE-certified multi-corner benchmark suite, third-party **AnalogGym** transfer tasks, Croissant 1.0 metadata, and a locked condition-unit evaluation harness covering ten fixed-topology sizers and four open-topology synthesis agents.

---

## Core Architecture

Rather than prompting a language model to guess raw micrometer widths $(W, L)$ or sweeping all 45 PVT corners on every candidate, **SPECTRA** couples six domain-grounded modules (`paper/shared/figs/framework.pdf`):

1. **Executable $g_m/I_D$ Design-Intent Programs (`spectra/agent/dsl.py`)**: Synthesizes a sandboxed Python program over compact physical variables ($g_m/I_D$, channel lengths $L$, branch currents $I_D$, compensation ratios) that enforces differential matching, current-mirror ratios, and pole-zero tracking by construction while emitting analytical metric self-predictions.
2. **BSIM4 $g_m/I_D$ Lookup-Table Sizing & Static ERC (`spectra/sim/lut.py`, `spectra/sim/erc.py`)**: Deterministically inverts $(g_m/I_D, L, I_D, V_{DS}, V_{SB})$ into physical SKY130 device widths across 30 pre-characterized corner-temperature BSIM4 tables, rejecting floating nets, illegal bulk ties, and geometry violations at zero simulation cost.
3. **Locked Condition-Unit SPICE Evaluation (`spectra/sim/`)**: Executes batched `ngspice-42` DC, AC, transient, and noise testbenches while charging exactly one condition unit per `(candidate, PVT corner)` evaluation and verifying final netlists out of loop across all 45 corners (`{TT, FF, SS, SF, FS}` $\times$ `{-40, 27, 125 °C}` $\times$ `{1.62, 1.80, 1.98 V}`) and 100 Pelgrom mismatch samples.
4. **Four-Channel Causal Diagnosis (`spectra/agent/diagnose.py`)**: Converts failed incumbents at zero LLM cost into normalized shortfalls, transistor operating-region headroom ($V_{DS}-V_{dsat}$), analytical-vs.-SPICE equation-mismatch flags, and violation sensitivity slopes (**91.57% Top-3** root-cause fault localization across 166 injected SKY130 faults).
5. **Hierarchical Symbolic–Numerical Repair (`spectra/agent/fixed_topology.py`, `spectra/opt/`)**: Alternates multivariate TPE and adaptive trust-region CMA-ES inside the intent manifold with diagnostic-guided decisions between parameter-box updates (`REFINE`) and accept-if-better symbolic program rewrites (`EDIT`), followed by bounded local raw-box polish.
6. **Lazy Corner Exchange (`spectra/opt/pvt.py`)**: Optimizes candidates on a compact active corner set ($|A|\le 6$), screens active-passing candidates across unseen corners via an online ridge corner-shift forecaster in batches of $b=4$ with early exit at the first violation (**3.53** simulations mean rejection cost vs. 44 for full sweeps), and promotes violated corners on demand.

---

## Summary of Held-Out Benchmark Results

All numbers in the manuscripts and tables are programmatically generated from raw cell logs in `results/` (`scripts/aggregate_h27.py`, `scripts/c27_numbers.py`):

| Study Track | Benchmark Scope & Budget | Key Verified Findings |
|---|---|---|
| **Native-Protocol Sizing (`main_nat.tex`)** | 59 certified held-out SKY130 tasks across 12 families (35 45-PVT robust), $B_{\text{sim}}=300$, $B_{\text{LLM}}=12$ | **#1 across all quality metrics**: **63.56%** `[50.91, 77.91]` overall closure (**+7.14%** relative improvement), **92.37%** TT pass, **51.43%** 45-corner PVT closure (**+12.50%** relative improvement), **0.2326** worst-corner violation (**+41.08%** relative reduction over runner-up Artisan-style at 0.3948, and $1.97\times$ below ADO-LLM-style at 0.4575); beats **8 of 9 baselines** at $p_{\text{Holm}} \le 0.0198$ (**87.04%** closed directly in the $g_m/I_D$ intent manifold) |
| **Corner Protocols & $2\times 2$ Factorial (`pvt_protocols.tex`, `pvt_factorial.tex`)** | 35 robust held-out tasks across three independent runs | Lazy Corner Exchange (**51.43%**) beats Full 45-Corner Grid (**12.38%**, $p_{\text{Holm}}<0.0001$), TT-Gated Sweep (**23.81%**, $p_{\text{Holm}}=0.0004$), Static 3-Corner (**25.71%**, $p_{\text{Holm}}=0.0009$), and Supply-Extreme 5-Corner (**40.95%**, **+25.58%** relative improvement, $p_{\text{Holm}}=0.0313$); $2\times 2$ factorial confirms additive gains from active-set promotion (**+15.71 pp**, $p=0.0024$) and early exit (**+10.95 pp**, $p=0.0030$) |
| **Plug-and-Play Optimizer Transfer (`protocol_study.tex`)** | 9 inner-loop searchers on 35 robust tasks across two independent runs | Transplanting Lazy Corner Exchange boosts external inner-loop optimizers by up to **+32.86 PVT pp** (`GLOVA-style` `20.00% -> 52.86%`, $p_{\text{Holm}}=0.0001$; `TPE` `+12.86 pp`; `AutoSizer-style` `+10.00 pp`; `CMA-ES` `+8.57 pp`), lifting mean external PVT closure from **27.50%** to **36.43%** |
| **Capability Scaling (`backbone.tex`)** | Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5 on 59 held-out tasks | Strict monotonic fixed-topology scaling (**52.54% $\to$ 59.32% $\to$ 64.41%**, violation down to **0.1978**); **+40.68 pp** jump in open-topology end-to-end synthesis (**32.20% $\to$ 72.88%** closure, **71.43%** 45-PVT, cutting worst-corner violation to **0.4777** vs. **0.9495** for direct netlist generation) |
| **Third-Party Transfer & Fault Localization** | 31 certified `AnalogGym` tasks (16 unseen 3-stage topologies); 166 fault cases | **48.39%** verified closure (**82.80%** TT pass, **80.00%** in intent space, beating ATLAS-style, CMA-ES, and TPE at $p_{\text{Holm}} \le 0.0363$); **91.57% Top-3** (**77.11% Top-1**) transistor fault localization vs. **60.84% Top-3** for rule heuristics |

---

## Quick Start

### 1. Dependencies
Requires Python $\ge 3.10$, `ngspice` ($\ge 42$), and standard scientific Python packages:
```bash
sudo apt-get update && sudo apt-get install -y ngspice texlive-latex-extra texlive-publishers texlive-science texlive-bibtex-extra texlive-fonts-extra latexmk poppler-utils
python3 -m pip install numpy scipy cma optuna matplotlib openai pillow
```

### 2. Offline Contract & Statistical Self-Checks
```bash
PYTHONPATH=. python3 -m scripts.smoke_contracts
PYTHONPATH=. python3 scripts/aggregate_c27.py --self-check
```

### 3. Generate SKY130 BSIM4 $g_m/I_D$ Lookup Tables & Run Benchmarks
```bash
# Pre-characterize 30 SKY130 1.8 V nFET/pFET BSIM4 lookup tables (5 corners x 3 temperatures)
PYTHONPATH=. python3 -m scripts.gen_lut

# Run fixed-topology sizing on SPECTRA-Bench-H across three independent runs
PYTHONPATH=. python3 -m scripts.run_bench --exp H27_FIX --tasks data/bench/heldout_sizing_tasks.jsonl \
  --strict-sizing --methods spectra,analogcoder,ado_llm,anaflow,artisan,autosizer,atlas,glova,classical_tpe,classical_cmaes
```

### 4. Regenerate All Paper Tables, Macros, and Figures
```bash
PYTHONPATH=. python3 scripts/aggregate_h27.py
PYTHONPATH=. python3 scripts/h27_analyses.py
PYTHONPATH=. python3 scripts/protocol_study.py
PYTHONPATH=. python3 scripts/factorial_f.py
PYTHONPATH=. python3 scripts/appendix_profiles.py
PYTHONPATH=. python3 scripts/qualitative_examples.py
PYTHONPATH=. python3 scripts/h27_tables.py
PYTHONPATH=. python3 scripts/c27_numbers.py
```

---

## Repository Structure

```text
spectra/          Core framework: gm/Id DSL, sandbox, 4-channel diagnosis, Lazy Corner Exchange, optimizers, SPICE verifier
  baselines/      Clean-room fixed-topology and end-to-end baseline implementations under shared condition-unit accounting
data/
  bench/          SPECTRA-Bench-H (59 post-freeze tasks), SPECTRA-Bench v1 (117 tasks), AnalogGym suite (31 tasks), Croissant 1.0
  lut/            SKY130 1.8 V BSIM4 gm/Id lookup tables (regenerated via scripts/gen_lut.py)
pdk/sky130/       Apache-2.0 SkyWater SKY130 1.8 V BSIM4 transistor, resistor, PNP, and Pelgrom mismatch models
results/          Raw per-cell trajectories and aggregated statistical summaries across >6,500 evaluated cells
scripts/          Benchmark runners, post-freeze generator, statistical aggregators, figure/table builders, supplementary packager
paper/
  icml2027/       ICML 2027 manuscript source
  iccad2027/      ICCAD 2027 manuscript source
  neurips2027/    NeurIPS 2027 Evaluations & Datasets manuscript source
  shared/         Data-generated LaTeX macros (c27_numbers.tex), tables, shared appendices, and vector figures
  submission/     Compiled review PDFs and anonymized supplementary archive
docs/             Evaluation protocol (EVALUATION_PROTOCOL.md) and dataset datasheet (SPECTRA_BENCH_DATASHEET.md)
```

## License

Code and native `SPECTRA-Bench` specifications are released under the MIT License (`LICENSE`). Redistributed SkyWater SKY130 device models (`pdk/sky130/`) carry the Apache-2.0 License, and adapted `AnalogGym` / `AnalogGym-Opt` files (`data/external/`) retain their upstream BSD-3-Clause and MIT licenses.
