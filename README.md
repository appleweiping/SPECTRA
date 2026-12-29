# SPECTRA: Symbolic Program Execution and Corner-Targeted Robust Analog Optimization

**SPECTRA** is a training-free bilevel analog synthesis and transistor-sizing framework that compiles natural-language circuit specifications into **45-corner PVT-verified** and **Pelgrom-mismatch-checked** SKY130 130 nm BSIM4 netlists under strict SPICE simulation and language-model call budgets. Anonymous artifact repository: <https://github.com/spectra-anon-2027/SPECTRA>.

Alongside the framework, this repository releases **SPECTRA-Bench** and **SPECTRA-Bench-H**: a post-freeze SPICE-certified multi-corner benchmark suite, third-party **AnalogGym** transfer tasks, Croissant 1.0 metadata, and a locked condition-unit evaluation harness covering ten fixed-topology sizers and four open-topology synthesis agents.

---

## Core Architecture

Rather than prompting a language model to guess raw micrometer widths $(W, L)$ or sweeping all 45 PVT corners on every candidate, **SPECTRA** executes three coupled closed-loop stages (`paper/shared/figs/framework.pdf`):

- **Stage 1 — Symbolic $g_m/I_D$ Intent Compilation (`spectra/agent/dsl.py`, `spectra/sim/lut.py`, `spectra/sim/erc.py`)**: Synthesizes a sandboxed Python program over compact physical variables ($g_m/I_D$, channel lengths $L$, branch currents $I_D$, compensation ratios) that enforces differential matching, current-mirror ratios, and pole-zero tracking by construction while emitting analytical metric self-predictions. Pre-characterized 30-table SKY130 BSIM4 lookup tables deterministically invert $(g_m/I_D, L, I_D, V_{DS}, V_{SB})$ into physical device widths, and static ERC rejects floating nets, illegal bulk ties, and geometry violations at zero simulation cost.
- **Stage 2 — Four-Channel Diagnosis & Bilevel Repair (`spectra/agent/diagnose.py`, `spectra/agent/fixed_topology.py`, `spectra/opt/`)**: Evaluates active-set candidates via batched `ngspice-42` DC, AC, transient, and noise testbenches at one condition unit per `(candidate, PVT corner)` pair. Failed incumbents are converted at zero LLM cost into `(C1)` Shortfall, `(C2)` $V_{\text{dsat}}$ / OP headroom, `(C3)` Mismatch, and `(C4)` Sensitivity channels (**91.57% Top-3** root-cause fault localization across 166 injected SKY130 faults), guiding hierarchical repair between parameter-box updates (`REFINE` via TPE + trust-region CMA-ES) and accept-if-better symbolic program rewrites (`EDIT`), followed by bounded local raw-box polish.
- **Stage 3 — Lazy Corner Exchange & 45-PVT Sign-Off (`spectra/opt/pvt.py`, `spectra/sim/verify.py`)**: Optimizes candidates on a compact active corner set ($|A|\le 6$), verifies active-passing candidates across unseen corners via an online ridge corner-shift forecaster in batches of $b=4$ with early exit at the first violation (**3.53** simulations mean rejection cost vs. 44 for full sweeps), promotes violated corners on demand, and certifies final netlists out of loop ($V_{45}(N)=0$) across all 45 corners (`{TT, FF, SS, SF, FS}` $\times$ `{-40, 27, 125 °C}` $\times$ `{1.62, 1.80, 1.98 V}`) and 100 Pelgrom mismatch samples.

---

## Summary of Held-Out Benchmark Results

All numbers in the manuscripts and tables are programmatically generated from raw cell logs in `results/` (`scripts/aggregate_h27.py`, `scripts/c27_numbers.py`):

| Study Track | Benchmark Scope & Budget | Key Verified Findings |
|---|---|---|
| **Native-Protocol Sizing (`main_nat.tex`)** | 59 certified held-out SKY130 tasks across 12 families (35 45-PVT robust + 24 nominal), $B_{\text{sim}}=300$, $B_{\text{LLM}}=12$ | **Highest held-out closure across all quality metrics**: **63.56%** `[50.91, 77.91]` overall closure, **92.37%** TT pass, **51.43%** 45-corner PVT sign-off, **0.2326** worst-corner violation (vs. **0.3948** for Artisan-style and **0.4575** for ADO-LLM-style); statistically outperforms every baseline except ADO-LLM-style under Holm-adjusted Wilcoxon testing ($p_{\text{Holm}} \le 0.0198$), with **87.04%** closed directly in the $g_m/I_D$ intent manifold |
| **Corner Protocols & $2\times 2$ Factorial (`pvt_protocols.tex`, `pvt_factorial.tex`)** | 35 robust held-out tasks across three independent runs | Lazy Corner Exchange (**51.43%**) beats Full 45-Corner Grid (**12.38%**, $p_{\text{Holm}}<0.0001$), TT-Gated Sweep (**23.81%**, $p_{\text{Holm}}=0.0004$), Static 3-Corner (**25.71%**, $p_{\text{Holm}}=0.0009$), and Supply-Extreme 5-Corner (**40.95%**, $p_{\text{Holm}}=0.0313$); $2\times 2$ factorial confirms additive main effects from active-set promotion (**+15.71 pp**, $p=0.0024$) and early exit (**+10.95 pp**, $p=0.0030$) |
| **Cross-Optimizer Protocol Transfer (`protocol_study.tex`)** | 9 inner-loop searchers on 35 robust tasks across two independent runs | Transplanting Lazy Corner Exchange boosts external inner-loop optimizers by up to **+32.86 PVT pp** (`GLOVA-style` `20.00% -> 52.86%`, $p_{\text{Holm}}=0.0001$; `TPE` `+12.86 pp`; `AutoSizer-style` `+10.00 pp`; `CMA-ES` `+8.57 pp`), lifting mean external PVT closure from **27.50%** to **36.43%** |
| **Capability Scaling (`backbone.tex`)** | Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5 on 59 held-out tasks | Monotonic fixed-topology scaling (**52.54% $\to$ 59.32% $\to$ 64.41%**, violation down to **0.1978**); **+40.68 pp** gain in open-topology end-to-end synthesis (**32.20% $\to$ 72.88%** closure, **71.43%** 45-PVT, cutting worst-corner violation to **0.4777** vs. **0.9495** for direct netlist generation) |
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
