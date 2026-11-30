# Claims from results (ARIS result-to-claim map)

Written on 2026-11-29 while the held-out matrices run, before any final aggregation. Each claim names the
evidence that decides it, the rule (from PREREGISTRATION.md where one exists) and the wording to use in
either case. After aggregation, fill the **Outcome** column from `results/h27_*_summary.json`,
`results/protocol_study.json` and `results/corner_forecast_eval_h27.json`; the manuscripts must use the
matching wording. Pre-registered rule: a claim of superiority over a baseline needs a positive point
estimate and Holm-adjusted p < 0.05; a primary endpoint that misses it is reported as such **in the main
text** (PREREGISTRATION.md, "What would count against the method"), with the breakdown in the appendix.

| # | Claim | Evidence | Supported if | Wording if supported | Wording if not | Outcome |
|---|-------|----------|--------------|----------------------|----------------|---------|
| C1 | SPECTRA closes more fixed-topology held-out tasks than every external row | `fix` summary: closure, Wilcoxon per row, Holm over the 9 external rows | every external row: delta > 0 and p_Holm < 0.05 | "closes X% against Y% for the strongest of nine rows (all p_Holm < 0.05)" | name the rows it does not beat: "ahead of k of nine rows; level with R (p_Holm = q)"; main text, not only appendix | |
| C2 | Same, end to end | `e2e` summary, Holm over the 3 external rows (SPECTRA-min separate) | as C1 | as C1 | as C1 | |
| C3 | Co-primary: PVT closure on the 35 robust tasks (fixed topology) | `fix` summary `pvt_tests` | as C1 on robust tasks | "on robust tasks SPECTRA closes X% PVT against Y%" | "PVT closure is level with R" | |
| C4 | Intent programs contribute | `fixabl_a`: spectra vs spectra_nointent (ablation family) | delta > 0, p_Holm < 0.05 | "removing intent programs costs d points (p = q)" | "the intent program changes closure by d (n.s.)"; if negative, report it as an unfavourable result | |
| C5 | Diagnosis contributes | `fixabl_a` spectra_nodiag; `e2eabl` spectra_nodiag | as C4 | as C4 | as C4 | |
| C6 | Knowledge cards contribute | `fixabl_a`/`e2eabl` spectra_noknow | as C4 | as C4 | as C4 | |
| C7 | Refine (trust-region search) contributes | `fixabl_a`/`e2eabl` spectra_norefine | as C4 | as C4 | as C4 | |
| C8 | Raw polish contributes (fixed topology) | `fixabl_a` spectra_nopolish | as C4 | as C4 | as C4 | |
| C9 | Corner exchange beats fixed screening and the full grid at equal budget | `fixabl_p`: spectra vs spectra_pvt_fixed3, spectra_pvt_fullgrid (PVT closure) | delta > 0, p_Holm < 0.05 | "corner exchange closes X% PVT against Y% (fixed set) and Z% (full grid)" | report deltas with p | |
| C10 | The forecast orders verification well (cheap rejections) | E6 `corner_forecast_eval`: first-failure rank under forecast vs prior vs random; Spearman; `fixabl_p` randorder/noforecast | forecast rank < random rank (paired) and closure of randorder/noforecast not higher | "the first failing condition is found after r simulations in forecast order against r' in random order" | "the forecast orders failures no better than the designer prior"; the guard/forecast claim in the abstract is dropped | |
| C11 | Guard band helps | `fixabl_p` spectra_noguard | as C4 | as C4 | as C4; if noguard is better, the abstract no longer credits the guard band | |
| C12 | The shared corner protocol helps the external rows too (exploratory) | `protocol_study.json` | per-row delta > 0, p_Holm < 0.05 | "given the protocol, the external rows gain d points on average; their closure without it is Y%" | "the protocol does not change the external rows' closure" | |
| C13 | Conclusions hold across backbones | `bb_*` summaries (seed 0) | SPECTRA's rank among the backbone rows is the same for haiku, sonnet, opus | "the ordering holds with the smaller and the larger backbone" | state where it flips | |
| C14 | Transfer to third-party topologies | `ag_fix` (SPECTRA with the syntax-tree sandbox, AG_FIX_AST) and `ag_fix_regex` | as C1 on AnalogGym | "on AnalogGym SPECTRA closes X% against Y%" | "on AnalogGym R leads (X% vs Y%)"; give the cause analysis (intent program compresses the 30-variable box) | |
| C15 | Cost: SPECTRA spends fewer units/calls per closure | cost table, `median_sims_success` | lower median units to close than the best external row | "closes with a median of u units against u'" | report the numbers without the claim | |
| C16 | PVT-closed designs survive mismatch | `mc_yield_h27` | yield >= baselines' | "mismatch yield X%" | report | |
| C17 | Proposition 1 holds in practice (rejection costs <= r+3 units) | verify events of `fix` robust cells | no violation | "every recorded rejection respected the bound" | report the violations and their cause | |

## Framing if C1-C3 are ties

The pre-registered comparison is the main table either way. If SPECTRA is level with the strongest row,
the paper's contributions are carried by (i) program actions as an interface that matches strong
optimizer-centric rows while exposing interpretable parameters and diagnosis, (ii) corner exchange,
whose effect is measured for SPECTRA (C9) and for every external row (C12), and (iii) the pre-registered,
certified held-out evaluation and harness (NeurIPS E&D framing). The abstract then reports the tie with its
p-value instead of a superiority claim.

## Outcomes (final aggregation, 2026-11-29 19:30 UTC; details in NARRATIVE_REPORT.md)

| # | Outcome | Wording to use |
|---|---------|----------------|
| C1 | Not supported as stated. SPECTRA 61.0% vs ADO-LLM-style 63.3, GLOVA-style 60.5; ahead of AnalogCoder-style, ATLAS-style, TPE (p_H <= 0.013); n.s. vs the other six; template-level ahead of 7/9 | "in the top group: level with the two strongest rows, ahead of three rows (pre-registered) and of seven rows at template level" |
| C2 | Not supported; AnalogCoder-style ahead (50.8 vs 37.9, p_H 0.015) | "end to end, SPECTRA trails the direct generator (main text)" |
| C3 | Not supported as superiority; PVT 51.4 vs 52.4 (GLOVA-style), 50.5 (ADO-LLM-style) | "PVT closure level with the strongest rows" |
| C4-C8 | Directions mostly positive, none significant (-1 to -4 points) | "removing a component costs at most 4 points; no difference is significant" |
| C9 | Supported: 51.4 vs 25.7 (fixed set, p_H 0.0018) and 12.4 (full grid, p_H 9.5e-5) | as planned |
| C10 | Not supported at closure level: random order 43.8 (n.s.), no forecast 53.3; out of budget the forecast finds the first failure earlier from 4 observed conditions (2.7 vs 3.3). Cause: failing designs fail a median of 20 of 44 conditions, and the designer prior is miscalibrated (ff/125 C/1.98 V fails most, in 77% of failing designs) | "early exit makes rejections cheap; the forecast shortens them a little without changing closure" |
| C11 | Not supported: no guard band 50.5 vs 51.4 | drop the guard-band credit |
| C12 | Supported for GLOVA-style (+32.9, p_H 1.5e-4) and SPECTRA (+22.9, p_H 0.041); mean +6.7 over nine rows | "the exchange transfers to other searchers" (exploratory) |
| C13 | Fixed topology: SPECTRA ahead of AnaFlow-/AutoSizer-style with sonnet and opus, level with haiku; end to end the gap closes with opus (72.9 vs 72.9) | state per backbone |
| C14 | Not supported: AnalogGym SPECTRA 48.4 (5th), AutoSizer-style 64.5 (n.s., p_H 0.09) | "level with most rows, behind AutoSizer-style numerically" |
| C15 | Partly: 197 units/3.8 calls vs 176/4.5 (ADO-LLM-style), 192/1.0 (GLOVA-style) | report numbers without a cost claim |
| C16 | Not supported: mismatch yield of PVT-closed designs 69.3% (SPECTRA, 17 designs) vs 75.9% (ADO-LLM-style), 73.4% (GLOVA-style), 72.8% (AnaFlow-style), 63.5% (AutoSizer-style); 100 samples each | report in the appendix, one main-text sentence |
| C17 | Holds by construction (proof in appendix_proofs). Log check over the 222 verification rounds of the fixed-topology SPECTRA cells: 166 of 170 rejections name a violated condition and stop at a whole batch of 4; the other 4 stopped at the 300-unit budget. The per-condition order is not logged, so the rank r itself cannot be checked from the cells | state as a proposition; no empirical-bound claim in the text |
| C18 (Addendum E) | SPECTRA, 3 seeds: exchange 51.4 vs five-corner set 41.0 (p_H 0.031), TT-gated 23.8, fixed set 25.7, full grid 12.4 (all p_H < 0.001). External rows, seeds 0-1: TT-gated worse for GLOVA-style (14.3 vs 52.9), ADO-LLM-style (32.9 vs 47.1), TPE (7.1 vs 37.1), all p < 0.03 unadjusted and p_Holm < 0.05 over the four rows; five-corner set within noise (41.4, 52.9, 30.0; none significant) | "the exchange matches the best static set without knowing which conditions bind, beats it for SPECTRA, and beats gated and exhaustive checking for every row tested" |
| C19 (Addendum F) | Supported: promotion raises PVT closure with and without early exit (+13.3, p_H 0.031; +18.1, p_H 0.029); early exit raises it without promotion (+13.3, p_H 0.002, 12/0) and adds +8.6 with promotion (p_H 0.100, n.s.); interaction -4.8 n.s. | "both promotion and early exit contribute, roughly additively; promotion is significant in both contexts" |
