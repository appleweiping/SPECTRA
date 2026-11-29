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
