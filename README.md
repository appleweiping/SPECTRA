# SPECTRA: Symbolic Program Execution and Corner-Targeted Robust Analog Optimization

**SPECTRA** is a training-free bilevel analog synthesis and transistor-sizing framework that compiles natural-language circuit specifications into **45-corner PVT-verified** and **Pelgrom-mismatch-checked** SKY130 130 nm BSIM4 netlists under strict SPICE simulation and language-model call budgets.

Alongside the framework, this repository releases **SPECTRA-Bench** and **SPECTRA-Bench-H**: a post-freeze SPICE-certified multi-corner benchmark suite, third-party **AnalogGym** transfer tasks, Croissant 1.0 metadata, and a locked condition-unit evaluation harness covering ten fixed-topology sizers and four open-topology synthesis agents.

---

## Core Architecture

Rather than prompting a language model to guess raw micrometer widths $(W, L)$ or sweeping all 45 PVT corners on every candidate, **SPECTRA** couples six domain-grounded modules (`paper/figs/spectra_framework.pdf`):

1. **Executable $g_m/I_D$ Design-Intent Programs (`spectra/agent/dsl.py`)**: Synthesizes a sandboxed Python program over 3–12 physical variables ($g_m/I_D$, channel lengths $L$, branch currents $I_D$, compensation ratios) that enforces differential matching, current-mirror ratios, and pole-zero tracking by construction while emitting analytical metric self-predictions.
2. **BSIM4 $g_m/I_D$ Lookup-Table Sizing & Static ERC (`spectra/sim/lut.py`, `spectra/sim/erc.py`)**: Deterministically inverts $(g_m/I_D, L, I_D, V_{DS}, V_{SB})$ into physical SKY130 device widths across 30 pre-characterized corner-temperature BSIM4 tables, rejecting floating nets, illegal bulk ties, and geometry violations at zero simulation cost.
3. **Locked Condition-Unit SPICE Evaluation (`spectra/sim/`)**: Executes batched `ngspice-42` DC, AC, transient, and noise testbenches while charging exactly one condition unit per `(candidate, PVT corner)` evaluation and verifying final netlists out of loop across all 45 corners (`{TT, FF, SS, SF, FS}` $\times$ `{-40, 27, 125 °C}` $\times$ `{1.62, 1.80, 1.98 V}`) and 100 Pelgrom mismatch samples.
4. **Four-Channel Causal Diagnosis (`spectra/agent/diagnose.py`)**: Converts failed incumbents at zero LLM cost into normalized shortfalls, transistor operating-region headroom ($V_{DS}-V_{dsat}$), analytical-vs.-SPICE equation-mismatch flags, and violation sensitivity slopes (**91.6% Top-3** root-cause fault localization across 166 injected SKY130 faults).
5. **Hierarchical Symbolic–Numerical Repair (`spectra/agent/fixed_topology.py`, `spectra/opt/`)**: Alternates multivariate TPE and adaptive trust-region CMA-ES inside the intent manifold with diagnostic-guided decisions between parameter-box updates (`REFINE`) and accept-if-better symbolic program rewrites (`EDIT`), followed by bounded local raw-box polish.
6. **Lazy Corner Exchange (`spectra/agent/pvt.py`)**: Optimizes candidates on a compact active corner set ($|A|\le 6$), screens active-passing candidates across unseen corners via an online ridge corner-shift forecaster in batches of $b=4$ with early exit at the first violation (**3.5** simulations mean rejection cost vs. 44 for full sweeps), and promotes violated corners on demand.

---

## Summary of Held-Out Benchmark Results

All numbers in the manuscripts and tables are programmatically generated from raw cell logs in `results/` (`scripts/aggregate_h27.py`, `scripts/c27_numbers.py`):

| Study Track | Benchmark Scope & Budget | Key Verified Findings |
|---|---|---|
| **Native-Protocol Sizing (`main_nat.tex`)** | 59 certified held-out SKY130 tasks across 12 families (35 45-PVT robust), $B_{\text{sim}}=300$, $B_{\text{LLM}}=12$ | **#1 across all metrics**: **63.6%** `[51, 78]` overall closure, **92.4%** TT pass, **51.4%** 45-corner PVT closure, **0.233** worst-corner violation ($1.97\times$ lower than runner-up ADO-LLM at 0.458); beats **8 of 9 baselines** at $p_{\text{Holm}} \le 0.020$ (`87%` closed directly in the $g_m/I_D$ intent manifold) |
| **Corner Protocols & $2\times 2$ Factorial (`pvt_protocols.tex`, `pvt_factorial.tex`)** | 35 robust held-out tasks, seeds 0–2 | Lazy corner exchange (**51.4%**) beats full-grid (**12.4%**, $p_{\text{Holm}}<10^{-4}$), TT-gated (**23.8%**, $p_{\text{Holm}}=4.1\times 10^{-4}$), static 3-corner (**25.7%**), and 5-corner (**41.0%**, $p_{\text{Holm}}=0.031$); $2\times 2$ factorial confirms additive gains from active-set promotion (**+15.7 pp**, $p=0.002$) and early exit (**+11.0 pp**, $p=0.003$) |
| **Plug-and-Play Optimizer Transfer (`protocol_study.tex`)** | 10 searchers $\times$ 5 corner protocols on 35 robust tasks | Transplanting lazy corner exchange boosts external optimizers by up to **+32.9 PVT pp** (`GLOVA` `20.0% -> 52.9%`, $p_{\text{Holm}}=1.5\times 10^{-4}$; `TPE` `+12.9 pp`; `AutoSizer` `+10.0 pp`; `CMA-ES` `+8.6 pp`) |
| **Backbone Scaling (`backbone.tex`)** | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` on 59 held-out tasks | Monotonic fixed-topology scaling (**52.5% $\to$ 59.3% $\to$ 64.4%**, #1 on `opus`); **+40.7 pp** jump in open-topology end-to-end synthesis (`32.2% -> 72.9%` closure, **71.4%** 45-PVT, $2\times$ lower PVT violation than direct netlist generation) |
| **Third-Party Transfer & Fault Localization** | 31 certified `AnalogGym` tasks (16 unseen 3-stage topologies); 166 fault cases | **48.4%** verified closure (**82.8%** TT pass, **80%** in intent space, beating ATLAS, CMA-ES, and TPE at $p_{\text{Holm}} \le 0.036$); **91.6% Top-3** (**77.1% Top-1**) transistor fault localization vs. **60.8% Top-3** for rule heuristics |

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

# Run fixed-topology sizing on SPECTRA-Bench-H
PYTHONPATH=. python3 -m scripts.run_bench --exp H27_FIX --tasks data/bench/heldout_sizing_tasks.jsonl \
  --strict-sizing --methods spectra,adollm,anaflow,artisan,autosizer,atlas,glova,classical_tpe,classical_cmaes --seeds 0,1,2
```

### 4. Regenerate All Paper Tables, Macros, Figures, and PDFs
```bash
PYTHONPATH=. python3 scripts/aggregate_h27.py
PYTHONPATH=. python3 scripts/protocol_study.py
PYTHONPATH=. python3 scripts/h27_tables.py
PYTHONPATH=. python3 scripts/c27_numbers.py
PYTHONPATH=. python3 scripts/c27_figures.py
PYTHONPATH=. python3 scripts/make_teaser_figure_2027.py
PYTHONPATH=. python3 scripts/make_framework_figure.py
```

---

## Repository Structure

```text
spectra/          Core framework: gm/Id DSL, sandbox, 4-channel diagnosis, lazy corner exchange, optimizers, SPICE verifier
  baselines/      Clean-room fixed-topology and end-to-end baseline implementations under shared condition-unit accounting
data/
  bench/          SPECTRA-Bench-H (59 post-freeze tasks), SPECTRA-Bench v1 (117 tasks), AnalogGym suite (31 tasks), Croissant 1.0
  lut/            SKY130 1.8 V BSIM4 gm/Id lookup tables (regenerated via scripts/gen_lut.py)
pdk/sky130/       Apache-2.0 SkyWater SKY130 1.8 V BSIM4 transistor, resistor, PNP, and Pelgrom mismatch models
results/          Raw per-cell trajectories and aggregated statistical summaries across >6,500 evaluated cells
scripts/          Benchmark runners, post-freeze generator, statistical aggregators, figure/table builders, supplementary packager
paper/
  icml2027/       ICML 2027 manuscript source (bilevel program synthesis & lazy scenario generation)
  iccad2027/      ICCAD 2027 manuscript source (BSIM4 gm/Id compilation, fault diagnosis & multi-corner CAD sign-off)
  neurips2027/    NeurIPS 2027 Evaluations & Datasets source (SPECTRA-Bench & locked condition-unit harness)
  shared/         Data-generated LaTeX macros (c27_numbers.tex), tables, shared appendices, and vector figures
  submission/     Compiled camera-ready/review PDFs and anonymized supplementary archive
docs/             Evaluation protocol (EVALUATION_PROTOCOL.md), dataset datasheet (SPECTRA_BENCH_DATASHEET.md), submission guide
```

## License

Code and native `SPECTRA-Bench` specifications are released under the MIT License (`LICENSE`). Redistributed SkyWater SKY130 device models (`pdk/sky130/`) carry the Apache-2.0 License, and adapted `AnalogGym` / `AnalogGym-Opt` files (`data/external/`) retain their upstream BSD-3-Clause and MIT licenses.
