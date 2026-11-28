# SPECTRA 2027 experiment plan (ARIS W1.5 input)

Date: 2026-11-28. Pipeline stage: `experiment-bridge`. This plan supersedes the GPT-6.1-sol-era
matrices, whose gateway is no longer reachable. Every LLM-in-the-loop row is re-run on one shared
Claude backbone, so all methods in a table see the same model, task text, simulator, PDK, budget
and verifier.

## 0. What a paper of this kind needs (answered before running anything)

The answers come from the venue-calibrated references in `docs/TOPCONF_LITERATURE_AUDIT.md`
(AnalogCoder AAAI'25, AnalogGym ICCAD'24, AutoSizer ICML'26, AnaFlow ICCAD'25, AnalogScout,
LOADBench MLCAD'26, Long-Horizon Analog Design Bench) and from the named competitor AMSnet-KG
(arXiv 2411.13560 / TODAES 2025), which reports two case studies, no baselines and no PVT.

| Question | Answer for SPECTRA |
|---|---|
| How many benchmarks, of what quality? | Three. (B1) SPECTRA-Bench end-to-end synthesis: 117 tasks, 12 SKY130 families, executable feasibility certificates, 45-condition PVT and Pelgrom mismatch; 61 primary tasks (39 near-frontier T3 + 22 PVT-robust). (B2) Fixed-topology sizing: 36 tasks / 6 families (primary, 24 nominal + 12 robust) and the 92-task / 12-family expansion. (B3) Third-party public suite run source-native: AnalogGym three-stage amplifiers (ICCAD'24) on SKY130 with its own netlists, plus the existing cross-simulator (Xyce-7.10) and cross-PDK (GF180MCU, PTM180, ASAP7, SGAnalog tapeouts) receipts. |
| How many external baselines? | Nine published frameworks: AnalogCoder (AAAI'25), AnalogCoder-Pro-style Gen+TPE (TCAD'26), AMSnet-KG/AMSgen (TODAES'25, the named competitor), ADO-LLM (ICCAD'24), AnaFlow (ICCAD'25), Artisan (DAC'24), AutoSizer (ICML'26), ATLAS (ICCAD'26), GLOVA (DAC'25); plus classical TPE/CMA-ES/random controls. All rows are clean-room adapters on the frozen interface; implementation status is recorded per row. |
| How many components, of what quality? | Four, each a removable mechanism with a matched ablation arm: (C1) executable g_m/I_D design-intent programs (end-to-end) and intent lifting (fixed topology); (C2) four-channel causal diagnosis; (C3) hierarchical repair with trust-region intent refinement; (C4) risk-ordered corner exchange for PVT closure with a factorized corner-shift model. |
| Which metrics? | TT success and 45-condition PVT success (out-of-loop verifier), Pass@k, mean/median and worst-corner normalized violation, simulations and LLM calls to first success, tokens, USD cost, wall time, 100-sample Pelgrom mismatch yield, per-task W/L/T with exact sign tests (Holm) and task-clustered bootstrap 95% CIs. |
| Which experiments besides main comparison and ablation? | (E3) budget/anytime curves over simulations and calls; (E4) LLM-backbone generalization (Haiku 5.5, Sonnet 5.5, Opus 5.5, historical GPT-6.1-sol); (E5) PVT-policy study (exchange vs full grid vs fixed 3 corners vs v1 adaptive) with verification-cost accounting; (E6) corner-shift forecast accuracy; (E7) hyperparameter sensitivity (active-set capacity, oracle batch, trust radius, call budget); (E8) cross-simulator / cross-PDK / tapeout transfer; (E9) self-prediction fidelity and failure taxonomy; (E10) mismatch Monte Carlo yield; (E11) qualitative case study and failure cases. |

## 1. Claim map

| Claim | Why it matters | Minimum convincing evidence | Blocks |
|---|---|---|---|
| C-main: SPECTRA closes more near-frontier and 45-corner PVT specifications than published LLM and BO frameworks under an equal 12-call / 300-600-simulation budget | Primary contribution | B1 and B2 success rates with paired Holm-corrected tests, three seeds | E1, E2 |
| C-pvt: risk-ordered corner exchange turns a 45x per-candidate PVT cost into a few active corners without losing verifier fidelity | Addresses the dominant cost identified by AnalogScout and PVTSizing 2.0 | E5 policy study at matched budget, E6 forecast accuracy, verification cost per round | E5, E6 |
| C-intent: executable intent programs (and intent lifting) beat raw-variable search with the same LLM | Novel action space | ablation (no intent) on B1 and B2 | E2-abl |
| Anti-claim ruled out: gains come from more LLM calls or more simulations | Fairness | equal caps, budget curves | E3 |

## 2. Blocks

### E1 End-to-end synthesis (B1), MUST-RUN
- Tasks: `data/bench/E1_primary.jsonl` (61) for the primary endpoint; the remaining 56 for coverage.
- Systems: `spectra`, `direct` (AnalogCoder-style), `genbo` (AnalogCoder-Pro-style Gen+TPE), `amsgen` (AMSnet-KG-style), `spectra_min`.
- Setup: Claude Sonnet 5.5, B_LLM = 12, B_sim = 300 nominal / 600 robust, seeds 0/1/2.
- Success criterion: SPECTRA primary success above every baseline with Holm p < 0.05 against the strongest.
- Failure interpretation: if amsgen (privileged template retrieval) leads, report it as a retrieval upper bound and analyse the gap per family.
- Target: Table 1, Figure families heatmap.

### E2 Fixed-topology sizing (B2), MUST-RUN
- Tasks: `data/bench/paper_sizing_tasks.jsonl` (36), then `all_sizing_tasks.jsonl` (92).
- Systems: `spectra` (v2: lifting + diagnosis + trust region + corner exchange) and the seven paper rows; classical TPE/CMA-ES controls.
- Setup: Claude Sonnet 5.5, 300 condition units, 12 calls, seeds 0/1/2, independent 45-condition verifier.
- Success criterion: SPECTRA leads TT and PVT success and mean PVT violation.
- Target: Table 2.

### E2-abl Component ablations, MUST-RUN
- Fixed-topology: `spectra_nointent`, `spectra_nodiag`, `spectra_norefine`, `spectra_noknow`, `spectra_pvt_fullgrid`, `spectra_pvt_fixed3`, `spectra_nopolish` on the 36 tasks x 3 seeds.
- End-to-end: `spectra_nointent`, `spectra_nodiag`, `spectra_norefine`, `spectra_noknow`, `spectra_pvt_adaptive`, `spectra_pvt_all`, `spectra_min` on the 34-task stratified subset x 2 seeds.
- Each arm: what it tests, expected effect if the component matters, recorded even when null.

### E3 Budget curves, MUST-RUN (from E1/E2 event logs, no extra runs)
### E4 Backbone generalization, MUST-RUN
- Haiku 5.5 and Opus 5.5 on the 36-task fixed track (spectra, anaflow, autosizer) and 34-task E1 subset (spectra, direct), one seed.
### E5/E6 PVT policy and forecast accuracy, MUST-RUN (from E2-abl robust cells + logged forecasts)
### E7 Sensitivity, NICE-TO-HAVE: capacity {3,6,9}, batch {2,4,8}, call cap {4,8,12} on the 12 robust fixed tasks.
### E8 Transfer, MUST-RUN subset: AnalogGym HoiLee/Leung on SKY130 (ngspice) with the new spectra arm and AnaFlow; existing Xyce/GF180/PTM/SGAnalog receipts retained and labelled with their backbone.
### E9-E11 analyses from logged artifacts.

## 3. Run order and milestones

1. Sanity: pilot 6 fixed tasks (spectra v2 vs AnaFlow), 4 E1 tasks; kill criterion: v2 below AnaFlow on both nominal and robust pilots.
2. Main: E2 36x3 all rows; E1 61x3 all rows.
3. Decision ablations: E2-abl.
4. Expansion and backbone: E2 92-task, E4.
5. Polish: E7, E8.

## 4. Compute budget

Measured cost: 0.3-2.7 s per condition evaluation per core; 45-condition sweep about 19 s on 4 cores.
E2 36x3x8 rows is about 260k condition evaluations upper bound (about 18 h on 4 cores without early
stopping). E1 is about 85k. Shards run on sibling cloud containers when wall time exceeds one day.

## 5. Final checklist

- [ ] Main paper tables are covered
- [ ] Novelty is isolated
- [ ] Simplicity is defended
- [ ] Frontier contribution is justified or explicitly not claimed
- [ ] Nice-to-have runs are separated from must-run runs
