# Round 2 review (ICML 2027 reviewer simulation)

Reviewer: claude-fable-5-2, fresh context. Same-family review (Claude reviewing Claude-assisted work); a non-Claude verdict is still needed.
Date: 2026-11-29. Scope: `paper/icml2027/main.tex`, `sections/*.tex`, `paper/shared/appendix_*.tex`, `paper/shared/c27_numbers.tex`, `paper/shared/tables/*.tex`, the compiled `main.pdf` (28 pages, body ends on page 8), checked against `NARRATIVE_REPORT.md`, `refine-logs/CLAIMS_FROM_RESULTS.md`, `results/h27_*_summary.json`, `results/protocol_study.json`, `results/h27_analyses.json`, `results/corner_forecast_eval_h27.json`. No file other than this one was written. Pending macros (Mc*, Sbx*, two AnalogGym rows) are not criticised.

## Summary

SPECTRA is a training-free LLM agent for SKY130 analog sizing and synthesis under 12 model calls and 300 simulation units. It has two parts: (1) corner exchange, which searches on a lazily grown active set of PVT conditions and verifies the rest in early-exit batches, and (2) program actions, where the model writes a gm/Id program whose parameters TPE/CMA-ES search, with a four-channel diagnosis and Edit/Refine repair. On a 59-task held-out suite the results are:

- Corner exchange vs SPECTRA's own fixed-screening and full-grid arms: 51.4% vs 25.7% vs 12.4% PVT closure (both significant, 3 seeds).
- Fixed topology, pre-registered: SPECTRA 61.0%, ADO-LLM-style 63.3%, GLOVA-style 60.5%; superiority met against 3 of 9 rows. All component ablations are null.
- End to end, pre-registered: SPECTRA 37.9% vs 50.8% for a direct generator (p_H 0.015); SPECTRA also loses the co-primary PVT endpoint to two rows.
- The forecast and guard band are null; AnalogGym is mid-pack (48.4% with a post-hoc sandbox fix, 33.3% with the frozen one).

The paper now reports these outcomes in the main text. That is its main strength. What it has left as a positive claim is narrow: one protocol effect, measured cleanly only for SPECTRA (with a disclosed handicap in the comparison arm) and for one external row that is the authors' own adaptive Gaussian search.

## Score and confidence

**Score: 5/10 (borderline, leaning reject).** Confidence: 4/5.

The evaluation hygiene and candour are above the norm for this literature and I found no number in the main text that disagrees with the result files. The score is held down by three things: (a) the headline "exchange doubles PVT closure" compares against a fixed set the authors' own prior ranks as weak, with a handicapped arm; (b) "transfers to other searchers" rests on one of nine external rows; (c) the second titled contribution (design-intent programs) has no measured benefit on the fixed topology and a measured cost end to end, yet still takes half the title, one abstract sentence, one contribution bullet and three method subsections. Fixes 1-6 below would move this to 6 without new matrices.

## What improved since Round 1

| Round 1 item | Status |
|---|---|
| W1 restructure around the exchange; protocol study in main text; full-grid arms for two baselines; corner arms at 3 seeds | Done (Sec. 4.2 first, Tables 1-2, Addendum D) |
| W2 undisclosed asymmetries (shaping term, best-of-batch verification, diagnosis-chosen cards) | Disclosed in Sec. 4.1 and App. B/C. Not ablated or equalised |
| W3 "no code runs on SKY130" | Corrected in App. C and Limitations ("none is calibrated against a number from its paper"). No calibration run; rows not renamed |
| W4 LUT 2x2 | Not run; stated as a limitation ("does not separate the effect of program actions from that of lookup-table access") |
| W5 ML precedents | Cited and positioned (mutapcic2009cutting, bogunovic2018adversarially, ma2024bilevel, shojaee2025llmsr). Propositions still carry contribution 1 |
| W6 corner model | Forecast evaluation added (Table 12: first-batch-differs, all-zero share); design-independence stated. Order still by clipped violation (frozen) |
| W7 statistics | Template-level sign-flip test, rank bootstrap, sensitivity without flagged tasks, 3-seed ablations, "not deposited with a third party", equivalence caveat (App. M). Paired-difference intervals still absent from the main text |
| W8 program vs raw polish | Done: 87% of closures in intent space, 12% after polish, 39% Edit acceptance, 0.6% raw fallback (all match `h27_analyses.json`) |
| Code mismatches 2, 3, 5, 6, 8, 9, 10, 11 | Fixed or disclosed. Item 11 (fixed-three handicap) is disclosed but the main-text sentence about it is wrong (see M1) |
| Tie wording, "held-out means new targets on known topologies", raw-box bias | Done |
| Writing items 1-3, 6-11, 14, 15 | Done |
| Page budget | Body is exactly 8 pages |

## Remaining critical weaknesses (ranked)

**W1. The headline contrast (exchange vs fixed screening) is confounded twice, and the main text misdescribes one confound.**
(a) SPECTRA's fixed-three arm keeps a candidate that passed screening but failed verification at score 0, so search continues around a known-infeasible incumbent (App. B "Ablation switches"). The external rows' fixed-set path penalises such a candidate. `results.tex:31` says "the protocol study below has no such handicap", but the SPECTRA row of Table 2 (28.6 -> 51.4, p_H 0.041) is that same handicapped arm (`protocol_study.json` note: "SPECTRA: spectra_pvt_fixed3"). The abstract, contribution 3, the Sec. 4.2 summary and the conclusion all say "doubles" on this arm.
(b) The fixed set (TT, SS/125 C/1.8 V, FF/-40 C/1.8 V) contains no 1.62 V condition, while the authors' own prior ranks 1.62 V first (weight 2.0). In `corner_forecast_eval_h27.json`, 45 of 59 failing designs (76%) fail one of the two highest-prior conditions and 48 of 59 (81%) one of the top five. A static set of TT plus the five highest-prior conditions, same capacity as the exchange, is the obvious comparator and is missing. As it stands the result reads "a lazily grown set beats a badly chosen static set".
(c) The fixed-three arm also drops the guard band, so it changes two switches.
*Fix without experiments:* correct the sentence (M1); state in Sec. 4.2 that the fixed set omits low supply by design and that 81% of failing designs fail a top-five prior condition; lead the transfer claim with the non-handicapped contrasts (GLOVA-style +32.9, nine-row mean +6.7) and say "doubles" only with the handicap named. *Unavoidable for a clean claim:* 105 cells of SPECTRA with (i) the verified-violation penalty in the fixed arm and (ii) a static prior-top-five set.

**W2. "Transfers to other searchers" is supported for one of nine external rows.**
Table 2: GLOVA-style +32.9 (p_H 1.5e-4); TPE +12.9, AutoSizer-style +10.0, CMA-ES +8.6, ATLAS-style +7.1 (all n.s. after Holm); ADO-LLM-style +1.4, Artisan-style 0.0, AnaFlow-style -1.4; AnalogCoder-style -11.4. The strongest LLM row under the fixed set (ADO-LLM-style, 45.7%) gains nothing. The one significant row is, per App. C, "an adaptive Gaussian search ... one model call", not GLOVA. The abstract picks that row ("raises an optimizer-centric baseline from 20.0% to 52.9%") without saying it is the maximum of nine, exploratory, and on seeds 0-1.
*Fix:* abstract: "and, in an exploratory study, raises one of nine re-implemented baselines significantly (20.0% to 52.9%; nine-row mean 28.1% to 34.8%)". Replace "transfers to / carries over to other searchers" (intro bullet 3, Sec. 4.2 heading, conclusion) by "helps optimizer-style searchers that simulate many candidates; the three LLM-planned rows are unchanged". Offer the mechanism the data suggest: rows whose fixed-set runs spend most on verification gain (verify units per robust cell 52-62 for fixed-set ADO-LLM/AnaFlow/AutoSizer vs 22-32 with exchange, `h27_analyses.json`).

**W3. Program actions: no measured benefit, one measured cost, and two sentences that still attribute the result to them.**
Fixed topology: no-intent arm 57.6% vs 61.0% (delta 3.4, 95% interval [-9.7, +17.3], same PVT closure 51.4%); no arm differs. End to end: disabling `lut.size` raises closure from 32.2% to 50.8% (seed 0). Per family (Table 7) SPECTRA trails GLOVA-style on op-amps (40 vs 53), TIAs (27 vs 67) and LDOs (33 vs 60), the circuits where gm/Id reasoning should matter most, and leads on mirrors, comparators, filters and op-amp applications. Yet `results.tex:53` says "Program actions thus place SPECTRA in a top group" and `results.tex:63` "program actions match the strongest re-implemented frameworks". The no-intent arm (57.6%) would sit in the same group, so the placement cannot be attributed to programs. The intro still motivates challenges (ii) action space and (iii) credit assignment as problems the method addresses, although the diagnosis ablation is -1.1 points.
*Fix:* see M5, M6. Reword challenge (ii)/(iii) as questions the experiments test, add one clause to contribution 2 ("its ablations show no significant effect on closure on a fixed topology and a cost end to end"), and add the per-family sentence to Sec. 4.3. Consider the title "SPECTRA: Lazy Corner Exchange for Budgeted PVT Closure of Analog Circuits" (already the running title).

**W4. The strongest baselines are simple, and the paper does not draw the conclusion.**
The row that ties SPECTRA at 1.0 call and about 5k tokens is a one-call adaptive Gaussian search; SPECTRA uses 3.8 calls and 22k tokens. "at 3.8 model calls per run" in the abstract and conclusion reads as an efficiency claim, but one top-group row uses fewer calls and ADO-LLM-style fewer units (176 vs 197; median units to close 85.5 vs 112, `h27_fix_summary.json`). Claim C15 was decided "report numbers without a cost claim"; median units to close across methods is not in the main text.
*Fix:* abstract and conclusion: "at 3.8 model calls per run (1.0 and 4.5 for the other two)". Sec. 4.3 Cost: add the medians (SPECTRA 112, GLOVA-style 113, ADO-LLM-style 86, AnaFlow-style 76). State the reading plainly: one model call plus a local search reaches the top group. Either rename GLOVA-style to what it is or say "LLM-initialised adaptive Gaussian search (GLOVA-style)" in the abstract.

**W5. The exchange is not shown to help end to end, and the full-grid premise does not hold there.**
`h27_e2eabl_summary.json`: v1 adaptive corners 37.3% vs exchange 32.2% (PVT 37.1 vs 31.4, n.s.). The row with the best end-to-end PVT closure but one (53.3%) checks every TT-passing netlist on the full grid. The abstract's opening premise ("cannot check every candidate everywhere") and "makes robust closure affordable" hold for candidate-rich fixed-topology search only. Sec. 4.4 reports this obliquely ("does not offset the program layer's cost").
*Fix:* say it directly in Sec. 4.4 (M8) and scope the abstract/contribution 1 to "search over many candidates".

**W6. Unfavourable secondary results that are in the appendix only.**
(a) AnalogGym with the frozen method: 33.3%, significantly behind AutoSizer-style (p_H 1.4e-4), ADO-LLM-style (0.046) and Artisan-style (0.046). The main text gives only the post-hoc tree-check number (48.4%, p_H 0.090) and not SPECTRA's rank (fifth of ten). Round 1 asked for both in the main text.
(b) Without the 13 flagged tasks SPECTRA falls from second to third (55.8% vs 60.1% and 58.0%); the main text says "the same top group".
(c) Cross-method median units to close (W4).
None of these is a pre-registered endpoint, so the statement "Every pre-registered endpoint is reported in Sec. 4.3-4.4" is true. They still belong in one clause each.
*Fix:* M9, M10.

**W7. Post-hoc secondary analyses are used only where they favour SPECTRA.**
The template-level sign-flip test (not in the protocol, App. M) is cited on the fixed topology to move from "ahead of three" to "ahead of seven", and end to end to soften a pre-registered loss ("finds no significant difference"). The same analysis family also gives P(rank 1) = 1.1% for SPECTRA end to end vs 66.8% for the generator (`ranking_e2e`), which is not cited.
*Fix:* label the test "post hoc" at each use (Sec. 4.1 says "secondary" only) and add the end-to-end rank probability next to the template-level p.

**W8. "Level with" has no interval behind it in the main text.**
Paired differences with template-bootstrap intervals exist in the summaries: vs ADO-LLM-style -2.3 points [-11.9, +8.3]; vs GLOVA-style +0.6 [-13.3, +17.5]; PVT vs GLOVA-style -1.0 [-20.7, +21.8]. "A top group of three rows that the data do not separate" is compatible with SPECTRA being 13 points behind. The definition of "level with" sits in App. M.
*Fix:* give the two intervals in Sec. 4.3 and move the one-line definition to Sec. 4.1.

**W9. ML content for ICML.**
The only positive result is a counting argument (Prop. 1) plus an engineering protocol. The learned part (ridge forecast, guard band) is null by the paper's own ablations but Eq. (3)-(4) and the "Risk-Ordered" name still take a third of Sec. 3.2. The forecast evaluation explains why: failing designs fail a mean of 19 of 44 conditions (median 18; computed from `corner_forecast_eval_h27.json`), so by Prop. 1 any order finds a failure in the first batch. The paper does not state this number; it is the cleanest explanation it has.
*Fix:* add "|F| has mean 19, so E[r] is about 2-4 under any order"; compress Eq. (3)-(4) to three sentences and move the model to App. B; rename the module "Lazy Corner Exchange" throughout (the title already does); state Prop. 2 as a remark.

**W10. Open from Round 1 and not addressable by wording:** the LUT 2x2 (W4), shaping-term ablation (W2), calibration against official AutoSizer/ATLAS code (W3), a second model vendor. Each is acknowledged in Limitations; keep them there.

## Claim-vs-data mismatches

Numbers in the body were checked macro by macro against the result files; all printed values agree. The mismatches are in wording and attribution.

| # | Quote | Location | What the data say |
|---|---|---|---|
| M1 | "the protocol study below has no such handicap" | `sections/results.tex:31` | True for the nine external rows only. The SPECTRA row of Table 2 (28.6 -> 51.4, +22.9, p_H 0.041) is `spectra_pvt_fixed3`, the handicapped arm (`protocol_study.json` note; `appendix_baselines.tex:15`: "the two fixed-screening arms are not the same protocol"). Write: "the external rows of the protocol study below rank such a candidate by its verified violation; the SPECTRA row does not." |
| M2 | "it raises an optimizer-centric baseline from 20.0% to 52.9%" | `sections/abstract.tex:6` | Best of nine external rows, exploratory, seeds 0-1; nine-row mean 28.1 -> 34.8; one row significant; one row -11.4. The 51.4/25.7/12.4 in the same sentence are seeds 0-2. |
| M3 | "it transfers to other searchers" / "The exchange transfers to other searchers" / "carries over to other searchers" | `intro.tex:23`, `results.tex:35`, `conclusion.tex:3` | Significant for GLOVA-style only; ADO-LLM-, Artisan-, AnaFlow-style within +-1.4; AnalogCoder-style -11.4. |
| M4 | "the condition protocol changes robust closure as much as the choice of searcher does" | `results.tex:37` | Searcher range under exchange: 21.4-52.9 (31.5 points). Protocol effect: -11.4 to +32.9, median +7.1; as large as the searcher range for 1 of 10 rows. Write: "for two rows the condition protocol changes robust closure by more than 20 points; for five it changes it by less than 2 or lowers it." |
| M5 | "Program actions thus place SPECTRA in a top group of three rows that the data do not separate." | `results.tex:53` | The no-intent arm closes 57.6% with identical PVT closure (`h27_fixabl_a3_summary.json`), above the fourth row (50.8%). Placement is not attributable to programs. Write: "SPECTRA is in a top group of three rows that the data do not separate." |
| M6 | "program actions match the strongest re-implemented frameworks at a few model calls" | `results.tex:63` | "Match" without an equivalence margin (Round 1 asked to avoid it; App. M says "level with" is not equivalence). GLOVA-style uses 1.0 call. Write: "SPECTRA shows no significant difference from the two strongest rows (paired differences -2.3 [-11.9, 8.3] and +0.6 [-13.3, 17.5] points) at 3.8 calls against 4.5 and 1.0." |
| M7 | "The program machinery costs closure end to end." / "points to the lookup-table program layer as the cause" | `results.tex:71`, `conclusion.tex:3` | The arm keeps the program and removes `lut.size` only. Programs without the tables close 50.8% on seed 0, above the generator on the same seed (44.1%, `h27_bb_e2e_sonnet_summary.json`). p_H is 0.064, which the paper's own rule calls not significant; fixed-topology effects of similar p are described as "cannot be distinguished from zero". Write heading: "Lookup-table sizing costs closure end to end (seed 0)"; conclusion: "a single-seed ablation points to lookup-table sizing (p_H 0.064)". |
| M8 | "The arm that replaces corner exchange by the earlier adaptive loop is also no worse, so end to end the exchange does not offset the program layer's cost." | `results.tex:71` | 37.3% vs 32.2% closure, 37.1% vs 31.4% PVT, n.s. Write: "End to end, corner exchange shows no gain over the earlier full-grid adaptive loop (32.2% against 37.3%, n.s.)." |
| M9 | "On the AnalogGym suite SPECTRA closes 48.4% and AutoSizer-style leads with 64.5% (p_H 0.090)" | `results.tex:61` | With the frozen filter SPECTRA closes 33.3% and AutoSizer-style is significantly ahead (p_H 1.4e-4), as are ADO-LLM- and Artisan-style (0.046) (`h27_ag_fix_regex_summary.json`). 48.4% is fifth of ten. Add: "(fifth of ten; 33.3% with the frozen sandbox filter, where AutoSizer-style is significantly ahead)". |
| M10 | "leaves the same top group (60.1%, 58.0%, 55.8% ...)" | `results.tex:53` | Correct numbers; order changes: SPECTRA moves from second to third and its gap to GLOVA-style from +0.5 to -4.3 points. Add "with SPECTRA third". |
| M11 | "level with AnaFlow- and AutoSizer-style throughout" | `results.tex:61` | haiku 52.5 / 54.2 / 40.7; sonnet 59.3 / 50.8 / 44.1; opus 64.4 / 62.7 / 59.3; all n.s. on one seed (smallest p_H 0.098). Acceptable under the paper's definition, but give the three triples or "numerically ahead of both with sonnet and opus, behind AnaFlow-style with haiku". CLAIMS C13 asks to "state per backbone". |
| M12 | "The gap closes with the largest backbone" / "a gap that closes with the largest backbone" / "closes only with the largest model" | `results.tex:73`, `abstract.tex:7`, `conclusion.tex:3` | 72.9% vs 72.9% on seed 0, 59 tasks, one run each; SPECTRA spends 206 units against 86 for the same closure. Add "(one seed)" in abstract and conclusion. |
| M13 | "On 59 held-out tasks the exchange doubles SPECTRA's PVT closure" | `conclusion.tex:3`; same in `intro.tex:23` | The exchange result is on the 35 robust tasks. |
| M14 | "The forecast and the guard band add nothing measurable." (paragraph covers random order too) | `results.tex:33` | Forecast: +1.9 without it; guard band: -1.0. Random order: -7.6 points, interval [0.0, 16.2], unadjusted p 0.18. The heading is right for forecast and guard band; for prior vs random order say "7.6 points lower, not significant". |
| M15 | "from four observations on, the forecast reaches the first failure earlier than the prior" | `sections/appendix.tex:105` | Also at k=2 (3.21 vs 3.45). No paired test or interval is given for any k. `NARRATIVE_REPORT.md` Sec. 2.2 and CLAIMS C10 still carry the interim "only after 8 observations (2.5 vs 2.9)"; the final file gives 2.09 vs 2.82 at k=8 and 2.65 vs 3.29 at k=4. The paper matches the final file; the two evidence documents are stale. |
| M16 | "PVT closure of each fixed-topology row with every candidate on the full grid (TPE and AnaFlow-style only)" | `results.tex:14` (Table 2 caption) | The table also gives SPECTRA's full-grid value (12.9). |
| M17 | "with 12 model calls and 300 simulation units per run" | `abstract.tex:6` | 600 units on robust end-to-end tasks (`setup.tex:9`); SPECTRA's end-to-end mean is 328. Harmless if the sentence stays about the fixed topology; the next sentence reports end-to-end results under it. |
| M18 | "seed 2 added after the first external review" / "written after the first external review" | `setup.tex:9`, `appendix.tex:152` | The review was an LLM-simulated internal review (`review-stage/round1_icml_reviewer.md`). Write "after an internal pre-submission review". |
| M19 | "or verify every candidate on the full grid~\cite{long2026analogscout}" | `intro.tex:13` | Not checked against the cited paper here; its title is "Simulation-Efficient PVT-Aware Analog Sizing". Confirm the characterisation before submission. |
| M20 | Table 3 caption "Bold: best value" | `results.tex:21`, `tables/main_fix.tex` | Best closure (63.3), best violation (0.208) and best units are not bold in panel (a); 50.8 not bold in (b). |

Checked and consistent: all Table 1-4 cells; Holm values (e.g. 0.0018 x 7 = 0.013 for TPE); template-level p values; rank-first probabilities (47/28/25%); 94/108 and 13/108 closure routes; 34/88 Edits; forecast ranks 3.5/3.8/2.7/3.3; per-family statements of App. G; nine-row protocol means (28.1, 34.8); intro example task (H-opamp-00: 75 dB, 10 MHz, 56 degrees, 290 uW, seven further targets).

Underclaims worth one clause each: (i) SPECTRA without `lut.size` (50.8%, PVT 54.3%, seed 0) is at or above every end-to-end row on that seed, which supports the stated next step; (ii) on AnalogGym SPECTRA is significantly ahead of TPE, CMA-ES and ATLAS-style (appendix only); (iii) the template-bootstrap interval of the difference to AutoSizer-style excludes zero ([2.2, 23.3] points) although p_H is 0.091.

## Writing and tone issues

Checklist against the authors' requirements:

- Title "SPECTRA: ...": pass. It gives design-intent programs equal billing with the one supported result (W3).
- Abstract: seven sentences (challenge; shortfall; "We present"; two module sentences; two result sentences). Order is right. Sentence 7 runs to about 60 words with a parenthesis and a semicolon.
- Introduction: five parts ending with contributions: pass.
- Method by module: pass. Sec. 3.2 spends its longest paragraph on the null component (W9).
- Experiment subsections open with purpose: pass. Per-metric findings with attribution: Sec. 4.2 pass; Sec. 4.3 "Closure" attributes wrongly (M5); "Backbone and transfer" and Sec. 4.4 "The gap closes with the largest backbone" give numbers with no statement of what they show or which component is responsible.
- Conclusion: five sentences (what, how, shown, limitation, next): pass.
- Defensive hedging: none found. AI-sounding phrasing: none of the listed words; no em-dashes; no "In this paper we".
- Citations: all 43 cited keys are in `paper/refs.bib`; no undefined-citation warning in `main.log`. arXiv API confirms titles and authors for 2508.13172, 2512.22435, 2604.07387, 2608.13472, 2610.10985, 2610.21591, 2610.37319, 2611.18995, 2611.22328, 2611.25908, and for the new entries 1810.10775 (Bogunovic et al., NeurIPS 2018) and 2404.18400 (LLM-SR, ICLR 2025). Mutapcic and Boyd (Optim. Methods Softw. 24(3):381-406, 2009) and Ma et al. (ICML 2024, PMLR 235) match the published records as I know them; the PMLR page range of Ma et al. was not checked online.

Specific edits:

1. `abstract.tex:7`: "With the exchange protocol shared by all ten fixed-topology methods, SPECTRA is in the top group (61.0% against 63.3% and 60.5% for the two strongest baselines, no significant difference) at 3.8 model calls per run; end to end it trails a direct netlist generator (37.9% against 50.8%), a gap that closes with the largest backbone." -> "With the exchange shared by all ten fixed-topology methods, SPECTRA closes 61.0% of runs, with no significant difference from the two strongest baselines (63.3% and 60.5%). End to end it trails a direct netlist generator (37.9% against 50.8%); the gap closes with the largest backbone on one seed."
2. `abstract.tex:4`: "Risk-ordered corner exchange searches on a small active set" -> "Corner exchange searches on a small active set" (the risk order is null in Table 1).
3. `intro.tex:21`: "Risk-ordered corner exchange treats robustness conditions as constraints generated on demand by an early-exit verification oracle, so that a rejection costs at most one batch beyond the first violated condition (Prop. 1)." -> "Corner exchange treats robustness conditions as constraints generated on demand by an early-exit verification oracle. A rejection costs at most one batch beyond the first violated condition."
4. `intro.tex:23`: "and it transfers to other searchers" -> "and in an exploratory study it raises one of nine other searchers significantly".
5. `results.tex:33`: "the forecast reaches the first failure somewhat earlier than the prior" -> "the forecast reaches the first failure 0.6 conditions earlier than the prior".
6. `results.tex:31`: "only 46.7% of these runs find a design that even passes c_TT" -> "only 46.7% of these runs find a design that passes c_TT".
7. `results.tex:31`: "the search affords a handful of candidates" -> "the search affords six candidates".
8. `results.tex:55`: "so on a fixed topology more calls do not buy more closure" -> "so among the top three rows closure does not rise with model calls".
9. `results.tex:59`: "what the program adds is an interpretable search space of a few physical parameters in which most closures end" -> "the program gives a search space of three to eight physical parameters in which 87% of closures end". ("Interpretable" is not evaluated.)
10. "In short," opens the last paragraph of Sec. 4.2, 4.3 and 4.4 (`results.tex:37, 63, 75`). Keep the summaries, drop the phrase.
11. `results.tex:73`: add the reading: "With opus both agents close 72.9%, so the deficit of lookup-table sizing depends on the backbone's ability to write a working program."
12. `conclusion.tex:3`, sentence 4 joins the end-to-end result and the limitation with a semicolon. Split: "...and the gap closes with the largest model on one seed. All evidence is pre-layout, on one process and one simulator."
13. Notation: `p_H` in text, `p_Holm` in tables; "units", "simulation units", "condition units", "condition evaluations" for one quantity (abstract, Sec. 4.1, Table 9, Fig. 2 caption). Pick one of each.
14. Semicolons: 15 in `results.tex`, 21 in `method.tex`. Several join a result and its interpretation (`results.tex:35, 53, 59, 69`); split the longest.
15. `related.tex:4`: "Both find the violated scenario by an inner solve or on a surrogate." -> "These methods find the violated scenario by an inner solve or on a surrogate." ("Both" follows three items.)

## Minor

- Scientific notation: "p_H 1.5e-04" (`\ProtoGlovaPHolm`) next to "$<10^{-6}$" in the same section; negative numbers print with a text hyphen ("-11.4", table deltas). Typeset as math.
- `\PvtAblThreePvtFullP` prints "$<10^{-3}$" for 9.5e-5; "$<10^{-4}$" is available.
- Table 4(a) and (b) both label the arm "w/o intent programs" although they remove different things; the caption explains (b) only. Rename (b) "w/o lut.size".
- The corner-forecast sample has 3 SPECTRA designs out of 100 (12 each from TPE, CMA-ES, AnalogCoder-style); App. J should say the sample is pooled over rows.
- Verification share of budget is in the result files (32 of 227 units per robust SPECTRA run) but not in the paper; Round 1 asked for it.
- The acronym SPECTRA is never expanded.
- Sec. 4.1 calls the protocol "pre-registered" and discloses it was not deposited externally. Keep the disclosure; consider "pre-specified" in the abstract-level text.
- App. N: v1 cell counts differ by row (105, 101, 90, 95); say the matrix was incomplete.
- `NARRATIVE_REPORT.md` Sec. 2.2 and `CLAIMS_FROM_RESULTS.md` C10 should be regenerated from the final `corner_forecast_eval_h27.json` (100 designs, not 80).
