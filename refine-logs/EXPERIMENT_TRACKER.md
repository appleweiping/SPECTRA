# EXPERIMENT_TRACKER

| Run ID | Milestone | Purpose | System / Variant | Split | Metrics | Priority | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| DEV24_LHS / DEV24_TPE | Sanity | global-stage variant selection | spectra (lhs vs tpe) | dev24 | closure, PVT | MUST | done | TPE selected |
| H27_FIX | Main | C-main-FT | spectra + 7 "-style" rows + TPE + CMA-ES, 3 seeds | held-out 60 | closure, TT, PVT, viol., sims, calls | MUST | running (6 worker shards) | protocol v2 |
| H27_E2E | Main | C-main-E2E | spectra, AnalogCoder-style, Gen+TPE, AMSnet-KG-style, SPECTRA-min, 3 seeds | held-out 60 | closure, TT, PVT | MUST | running (3 worker shards) | 300/600 units |
| H27_FIXABL_A | Decision ablations | component contribution | no intent / no diag / no cards / no refine / no polish, seeds 0-1 | held-out 60 | closure, sims | MUST | running (3 worker shards) | |
| H27_FIXABL_P | Decision ablations | corner-exchange mechanism | no guard / random order / no forecast / fixed-3 / full grid, seeds 0-1 | held-out robust 35 | PVT success, verification cost | MUST | running (3 worker shards) | |
| H27_E2EABL | Decision ablations | end-to-end components | no intent / no diag / no refine / no cards / v1 adaptive PVT, seed 0 | held-out 60 | closure | MUST | running (2 worker shards) | |
| H27_BB | Polish | backbone generalization | spectra, anaflow, autosizer (FT); spectra, direct (E2E) with haiku-5-5 and opus-5-5, seed 0 | held-out 60 | closure | MUST | running (4 workers: H27_BB_FT, H27_BB_E2E x 2 models) | |
| H27_E6 | Analysis | corner-shift forecast accuracy and oracle cost | forecast vs prior vs random order | TT-passing robust designs from H27_FIX | Spearman, top-3 recall, first-fail rank | MUST | after H27_FIX | scripts/corner_forecast_eval.py |
| H27_MC | Analysis | mismatch yield | PVT-closed designs, 100 Pelgrom samples | held-out robust | yield | MUST | after H27_FIX | scripts/mc_yield_h27.py |
| AG_FIX | Transfer | third-party benchmark | all 10 fixed-topology rows, 3 seeds | AnalogGym amplifiers (31 certified tasks over 16 topologies, 15 robust) | closure, PVT | MUST | running (6 worker shards) | post-freeze addition, native paths verified unchanged |
| AG_FIX_AST | Transfer | third-party benchmark | SPECTRA with the syntax-tree sandbox check, 3 seeds | AnalogGym amplifiers (same 31 tasks) | closure, PVT | MUST | running | replaces the AG_FIX SPECTRA row in the table (Addendum B); frozen row in the appendix |
| H27_NATPVT | Analysis | corner protocol | 9 external fixed-topology rows with the fixed screening set, seeds 0-1 | 35 robust held-out tasks | PVT closure, units | SHOULD | starting | exploratory (Addendum C); paired with H27_FIX and spectra_pvt_fixed3 |
| H27_FIXABL_A s2 | Ablation | components | same 5 arms, seed 2 | 59 held-out sizing tasks | closure | SHOULD | starting | Addendum D: ablations at 3 seeds |
| H27_FIXABL_P s2 | Ablation | corner mechanism | same 5 arms, seed 2 | 35 robust tasks | PVT closure, units | SHOULD | starting | Addendum D |
| H27_FIX classical_random | Floor | difficulty floor | uniform random search, seeds 0-2 | 59 held-out sizing tasks | closure | SHOULD | starting | Addendum D; outside Holm family |
| H27_NATFULL | Analysis | corner protocol | TPE and AnaFlow-style, full grid, seeds 0-1 | 35 robust tasks | PVT closure | SHOULD | starting | Addendum D, completes Addendum C |
| H27_FIXABL_P classic5/ttgate, H27_NATCLASSIC, H27_NATTTGATE | Analysis | stronger corner comparators | SPECTRA (3 seeds) and GLOVA-, ADO-LLM-style, TPE (seeds 0-1) with the industrial five-corner set and with TT-gated full verification | 35 robust tasks | PVT closure | MUST | starting | Addendum E |
