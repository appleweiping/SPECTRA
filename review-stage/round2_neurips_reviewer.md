# Round 2 review: NeurIPS 2027 Evaluations & Datasets track

Submission: "SPECTRA-Bench: Certified Tasks and a Budgeted Harness for PVT-Robust Analog Circuit Synthesis" (`paper/neurips2027`, PDF built 2026-11-29 19:43 UTC, 35 pages).

Reviewer note. I read `main.tex`, all section files, `checklist_filled.tex`, the six shared appendices that the manuscript inputs, `c27_numbers.tex`, the rendered PDF, the Round 1 review, `NARRATIVE_REPORT.md`, `CLAIMS_FROM_RESULTS.md`, `PREREGISTRATION.md`, the `h27_*_summary` files, `protocol_study.json`, `h27_analyses.json`, `corner_forecast_eval_h27.json`, `heldout_manifest.json`, `croissant.json`, `code_equivalence.md` and the task files. I ran read-only scripts over `results/raw/H27_FIX` and `results/raw/H27_E2E`; numbers marked "reviewer-computed" come from those scripts (per-task rates over seeds; pairwise Wilcoxon with SciPy's default method, so p-values can differ slightly from the authors' exact test). I fetched four arXiv abstract pages to spot-check citations. As agreed, I do not comment on the pending `Mc*` and `Sbx*` macros or on the two incomplete AnalogGym rows; where a statistic needs those two rows I give it with and without the interim values in `NARRATIVE_REPORT.md`. I edited no project file.

## Summary

The paper presents a SKY130 benchmark of certified analog design tasks (59 held-out tasks on 27 templates, 35 robust on a 45-condition grid), a harness that charges simulation per condition and re-simulates every answer, and a study of twelve methods plus a random-search floor. The results are now in. The reference agent does not win: it is in a three-row top group on fixed topologies and loses end to end to a direct netlist generator. The paper reports this in the main text and reorganises Section 5 around five benchmark findings.

The draft is far better than the Round 1 version. Every number I checked against the summary files matches. The remaining problems are of three kinds. First, three of the five headline findings are worded more strongly than the data allow: "the corner protocol decides robust closure", "rankings do not transfer" and "the suite separates a top group". Second, two statements in Section 5.5 contradict the paper's own ablations. Third, the release is still not reviewable: no URL, no `LICENSE` file, a six-file Croissant record without the transfer suite, no maintenance or submission policy, no contamination control.

## Score and confidence

**Score: 5 / 10 (borderline; marginally below acceptance).** Round 1 was 4.
**Confidence: 4 / 5.**

A 6 to 7 is reachable without new experiments: reword the three overclaimed findings to what the data show (fixes 1 to 3 below), correct the two statements that contradict the ablations (fix 4), add the analyses the cells already support (all-pairs separation, headroom counts, rank correlations, crash counts, currency cost), and publish the release with a complete Croissant record and a licence file. The unchanged suite (27 templates reused from development, 13 flagged tasks, no expert review) keeps the ceiling below 8.

## What improved since Round 1

Addressed in full:

1. **Findings section and framing (R1 weakness 7).** Section 5 answers five benchmark questions; the abstract and the conclusion lead with benchmark findings; the contribution list has a findings item; the two propositions and most of the reference-agent appendix are gone.
2. **Unfavourable results in the main text (R1 weakness 5, mismatch 1).** The end-to-end loss is in Section 5.1 and Table 2, and Appendix A.9 lists eight results against the reference agent. The comment "unfavourable results go to the appendix" is gone.
3. **AnalogGym suite re-described (R1 weakness 4, mismatches 2 and 6).** Renamed "AnalogGym-derived"; the 24 of 31 relaxed tasks, the pre-freeze pilots on two topologies, the CMA-ES certificates and the non-comparability with AnalogGym-Opt are stated in Section 3.4; both sandbox variants of the reference agent's row are shown.
4. **Separation analysis (R1 weakness 2).** Nine dominated, five near and four degenerate held-out tasks are identified, listed in Appendix A.8 and removed in a sensitivity column.
5. **Statistics (R1 weakness 6, partly).** A template-level permutation test, mean ranks with a bootstrap probability of ranking first, a random-search floor, anytime curves, three-seed ablations, Holm family sizes and the lack of an alpha allocation are all in the paper.
6. **Wording mismatches.** "Independent verifier" became "out-of-budget verification" and the appendix says it is "not a second implementation"; "builder source" is now placed "in the prompt"; "clean-room" became "control-flow re-implementations"; "no row is calibrated against a published number" is stated; the harness no longer both measures and fixes the corner protocol; frontier refinement is counted (36 moved, 23 archive points); the PDK-sheet error is disclosed; the LLM-usage declaration describes what the coding agents did.
7. **Provenance.** `scripts/check_code_equivalence.py` exists and `results/code_equivalence.md` lists every commit and source digest per matrix. The pre-registration is described as a file in the project repository, not a registry entry.
8. **Writing requirements.** Title follows my Round 1 suggestion; the abstract has six sentences; the conclusion has five; all Round 1 line edits I checked were applied.

Addressed in part:

9. **Corner protocol per baseline (R1 weakness 3c).** An exploratory two-seed study adds a fixed screening set for nine rows and a full grid for two. It is not each paper's own protocol, and the arm a practitioner would run is missing (weakness 1 below).
10. **Suite size (R1 weakness 1).** Table 1 gives 27 templates; the abstract still says "59 tasks over 12 circuit families".

Not addressed (each reappears below): official baseline code; equal development budget for baselines; neutral baseline system prompt; unrelaxed AnalogGym tier and certificate search budget; third-party registration; all-pairs tests, rank-stability statistics and a power statement; crash and timeout counts in the paper; "no cards" condition for baselines; infeasible controls; benchmark comparison table; suite-statistics table; second-simulator check; expert review; URL, `LICENSE`, complete Croissant, self-contained fixed-topology tasks, certificates separated from task files, maintenance and leaderboard policy, contamination plan.

## Remaining critical weaknesses (ranked)

### 1. "The corner protocol decides robust closure" is supported against two weak alternatives and for two of ten rows

Evidence in the paper's own files:

- Exchange against fixed screening set, nine external rows, seeds 0 to 1 (`results/protocol_study.json`): one row changes significantly (GLOVA-style, +32.9, p_Holm 1.5e-4). Three are flat (ADO-LLM-style +1.4, AnaFlow-style -1.4, Artisan-style 0.0), one moves the other way (AnalogCoder-style -11.4), four gain 7 to 13 points without significance. The median effect over the nine rows is +7.1 points (reviewer-computed). The best row under each protocol differs by 7.2 points (45.7% against 52.9%, 32 against 37 of 70 cells), and that difference is not tested.
- The full-grid arm simulates every candidate on 45 conditions, so 300 units buy six candidates and the reference agent passes even TT in 46.7% of cells. No published system and no practitioner does this. The protocol a practitioner runs is "search at TT, verify TT-passing candidates on the full grid". The study has no such arm on the fixed topology.
- The two places where that practical protocol does run contradict the headline. The end-to-end AnalogCoder-style generator uses it and reaches 53.3% PVT closure with 107 units, level with Gen+TPE under the exchange (55.2%) and above the reference agent under the exchange (37.1%). The reference agent's own end-to-end arm "v1 adaptive corners" (all 45 conditions for every TT-passing design) closes 37.3% against 32.2% for the exchange on seed 0 (`paper/shared/tables/ablation_e2e.tex`).
- The reference agent's fixed-set arm keeps a candidate that failed verification at score 0, "so search continues around a design known to fail" (`appendix_impl.tex:57`). Its 25.7% is therefore partly an implementation effect. Section 5.2 attributes it to the protocol ("its runs pass the screen and then fail conditions they never simulated") and Table 3 prints it in the same "fixed" column as the external rows without a mark.
- "Early exit and the growing active set carry the effect, not the forecast" (`results.tex:30`) rests on three non-significant arms. No arm removes early exit alone or promotion alone. Random order loses 7.6 points with an interval of [-0.0, 16.2].
- The abstract calls the exchange "risk-ordered", the one property the ablations show to be inert (random order and no forecast do not differ).

What the data do support, and what is the stronger benchmark statement: the protocol reorders the rows. Kendall's tau between the fixed-set and exchange orderings is 0.09 over ten rows and 0.14 over the nine external rows (reviewer-computed from Table 3). GLOVA-style is first under one protocol and ninth of ten under the other.

*Fix (text only).* Retitle Section 5.2 "The corner protocol changes which row leads on robust tasks". State: full-grid evaluation of every candidate is not viable at 300 units (three rows, at most 12.9%); replacing the exchange by a fixed set changes one of nine external rows significantly and the row order almost completely (give tau with a template-bootstrap interval); the practical TT-then-full-grid protocol was run only end to end, where it is not worse than the exchange. Mark the reference agent's fixed-set cell in Table 3 and say in Section 5.2 that its arm differs. Replace "carry the effect" by "the forecast and the guard band add nothing measurable; the study does not separate early exit from the growing active set". Replace "risk-ordered" in the abstract. If one new run is possible, a TT-then-full-grid arm for GLOVA-style, ADO-LLM-style and TPE on the 35 robust tasks (210 cells) would settle the question.

### 2. "Rankings do not transfer" is contradicted by a rank correlation of 0.62

Section 5.4 and the abstract say the ranking "does not carry over" and that "a ranking on one suite does not predict the other" (`results.tex:89`). No rank statistic is reported. From Table 3, Spearman's rho between closure on the held-out suite and on the AnalogGym-derived suite is 0.62 over the eight complete rows (tau 0.40) and 0.62 over all ten rows with the interim ADO-LLM- and Artisan-style values (tau 0.43, p 0.055) (reviewer-computed). The bottom of the ranking is stable: ATLAS-style is last on both suites, AnalogCoder-style and TPE are in the bottom four on both. What does not transfer is the leader: AutoSizer-style moves from seventh to first, GLOVA-style from top three to sixth.

Two further points weaken the transfer reading. The statement "the three rows without model calls lose the most" holds only for the repaired reference-agent row; with the frozen filter the reference agent loses 27.7 points, more than ATLAS-style and TPE. And the suite's targets are what CMA-ES found, yet CMA-ES closes 17.2% of it, so the certificate search used far more budget than a row gets; that budget is not reported.

*Fix (text only).* Retitle "The leading row does not transfer". Report rho and tau with a bootstrap interval, and the overlap of the top three and of the bottom four. Add "with the syntax-tree check" to the sentence on the rows without model calls. Report the certificate search budget in units next to the 300-unit method budget.

### 3. "The suite separates a top group" is not what the pre-registered test shows, and the secondary test that does show it changes the estimand

- Under the pre-registered task-level test the reference agent is separated from three rows and is not separated from AnaFlow-, Artisan-, AutoSizer-style and CMA-ES (p_Holm 0.09 to 0.23). No test compares GLOVA-style or ADO-LLM-style with the rest. An all-pairs task-level test separates 16 of 45 row pairs after Holm correction; GLOVA-style is separated only from ATLAS-style, AnalogCoder-style and TPE, and ADO-LLM-style from those three and AutoSizer-style (reviewer-computed). The rank intervals in `h27_analyses.json` overlap between the "top group" and the "rest" (GLOVA-style [3.71, 5.03], Artisan-style [4.62, 5.97], AnaFlow-style [4.95, 5.84]); the paper prints mean ranks and P1 but not these intervals.
- The template-level test "separates it from seven". It weights 27 templates equally, so six single-template families with five tasks each count once. This changes the effect, not only the p-value: against GLOVA-style the mean task difference is +0.6 points and the mean template difference +16.8 points; against Artisan-style +10.2 and +27.3; end to end against the generator -13.0 and -5.2 (`h27_fix_summary.md`, `h27_analyses.json`). In both views the reweighting moves the estimate in the reference agent's favour. Section 5.6 explains the disagreement by ties and repeated counting and does not mention the change of estimand.
- Removing the 13 flagged tasks costs the reference agent 5.2 points (61.0 to 55.8) and GLOVA-style 0.4 (60.5 to 60.1). On the op-amp-application family, four of whose five tasks are flagged as degenerate, the reference agent closes 100% and GLOVA-style 26.7%. The paper says "the top group is unchanged"; it does not say that the flagged tasks favour the reference agent and that the order inside the group changes.
- Seed-to-seed stability is modest: per-seed closure moves by up to 15 points for one row (Artisan-style 42.4, 52.5, 57.6; AnaFlow-style 50.8, 44.1, 57.6), and Kendall's tau between per-seed rankings is 0.51 to 0.69 (reviewer-computed). This bears on every single-seed result (backbone study, end-to-end ablations).
- "Level with" is used for every non-significant comparison. Without an equivalence margin or a minimum detectable difference, a non-significant result with intervals such as [-0.13, 0.18] supports "not separated", not "level".
- Headroom is stated as a best-row closure. The cells support more: 4 tasks are closed by no fixed-topology row in any seed (H-amp-02, H-filter-04, H-opamp-00, H-ref-02), 2 by every row in every seed, 55 of 59 by at least one row; end to end 6 tasks are closed by no row and none by every row (reviewer-computed).

*Fix (no new runs).* Replace "separates a top group of sizing methods from the rest" in the abstract-level statements (`intro.tex:56`, `results.tex:109`, `conclusion.tex:4`) by the evidence: "three rows close 60 to 63% and are the only ones that ever rank first under the template bootstrap; an all-pairs task-level test separates 16 of 45 pairs". Add an all-pairs table or critical-difference diagram, the rank intervals, tau across seeds, the per-template and per-task effect sizes side by side, and the none/every-row counts. State the estimand of the template test. Replace "level with" by "not separated from" throughout. Add one sentence giving the difference detectable with 59 tasks and scores in {0, 1/3, 2/3, 1}.

### 4. Section 5.5 contradicts the ablations in two places

- `results.tex:99`: "restricting the model to programs over lookup-table sizing pays off on fixed topologies". The fixed-topology ablation shows no such effect: 57.6% without programs against 61.0%, p_Holm 1.000 (`ablation_3seeds.tex`; `CLAIMS_FROM_RESULTS.md` C4 "not supported").
- `results.tex:95`: "with programs disabled, so that the model writes widths and lengths". Per `appendix_impl.tex:57` and `appendix_limitations.tex:15`, the end-to-end "no intent" arm keeps the program and disables `lut.size`. The ablation therefore points to lookup-table sizing, not to "its program interface". The same sentence says "no other end-to-end arm differs significantly", which implies this one does; its p_Holm is 0.064.
- The section title and contribution 4 generalise from one agent to "program-based agents", and the finding is filed under "findings that hold whichever method wins" although it is a statement about which method wins. Its support is one pre-registered test (p_Holm 0.015). It does not survive the template-level test (p_Holm 0.92) or the removal of flagged tasks (raw Wilcoxon p 0.070, `h27_analyses.json` `sensitivity_e2e`); the paper reports the first and omits the second ("the end-to-end order is unchanged as well").
- "A gap that disappears with the largest backbone" (abstract, conclusion) rests on 59 cells per row on one seed, where the gap is not significant at any backbone (p 0.39, 0.14, 1.0). Two reference-agent cells of that study crashed and count as failures (`h27_analyses.json`, `H27_BB_E2E`), which the paper does not report.
- The generator is the only row with its own corner protocol and the robust end-to-end budget is 600 units against 300 on the fixed topology. Table 2(b) does not mark either.

*Fix (text only).* Reword `results.tex:99` to "on fixed topologies the program interface does not change closure measurably (57.6% against 61.0%)". Reword `results.tex:95` to "with lookup-table sizing disabled, so that the program sets widths and lengths directly, it closes 50.8% against 32.2% on seed 0 (p = 0.013 uncorrected, p_Holm = 0.064); no end-to-end arm differs after correction". Say "our program-based reference agent" everywhere. Add the flagged-task p-value. Change the backbone clause to "on one seed both rows close 72.9% with the largest backbone". Add a footnote to Table 2(b) for the generator's protocol.

### 5. The release cannot be reviewed and falls short of the track's hosting and documentation requirements

- `main.tex:57` still prints "[anonymized URL]"; the checklist answers Yes to open access (`checklist_filled.tex`, item 5).
- The repository has no `LICENSE` file. MIT is "recorded in the Croissant metadata" only.
- `data/bench/croissant.json` lists six files with repository-relative `contentUrl` values and no dataset URL. It omits the AnalogGym-derived tasks, `analoggym_certificates.json`, `heldout_sizing_robust.jsonl`, the development split and the manifest. Section 3.5 concedes this ("document the native suites").
- Fixed-topology task files still point to `spectra.bench.templates` plus a digest; the netlist template is not in the task.
- `heldout_tasks.jsonl` still carries `ref` and `ref_metrics`, and the runner hands the whole record to every method (`appendix_repro.tex:20`). "Hidden reference" is a convention, not a property of the files.
- No maintainer role, issue process, versioning or deprecation rule, submission protocol or leaderboard. The datasheet's maintenance paragraph is two sentences.
- No contamination analysis or plan: certificates will be public, there is no canary string, no private split, no schedule for new seeds, and no check of whether the backbone has seen the v1 templates, AnalogGym netlists or the textbook topologies the templates encode.

*Fix (no experiments).* Publish an anonymized archive on a persistent host and put the URL in the PDF. Add `LICENSE` and per-directory notices for the vendored AnalogGym and SKY130 files. Regenerate the Croissant record to cover every released file with resolvable URLs and checksums, and validate it. Move certificates to a separate file that the runner does not load, and emit the template netlist text into each fixed-topology task. Add a canary string to every task file. Add a half-page "Maintenance and submission" paragraph: who maintains, how a result is submitted (cell files plus evidence records, re-verified), how suites are versioned and retired, when the next seed is generated. Add a "Contamination" paragraph stating what is public, what the backbone could have seen, and how a refreshed suite is produced.

### 6. The suite itself is unchanged: 27 development templates, 13 of 59 tasks flagged, no expert review

Thirty of 59 tasks sit on six templates with five tasks each; design spaces have 3 to 12 variables (18 tasks have five). All 27 templates were used in development. Nine tasks are dominated by a development task, four ask for closed-loop gains no designer would specify, and the specification text still contains generator artefacts ("correct output polarity (1 = yes) of at least 1"; "VDD = 1.8 V" next to "supply 1.62-1.98 V"). No designer has rated a task or a certificate. The paper is candid about most of this, which I credit, but candour does not enlarge the suite.

The repository holds a result that would show why the post-freeze split matters and the paper does not use it: on the development suite the reference agent closes 92.4% of 105 end-to-end cells, the AnalogCoder-style generator 83.2% and SPECTRA-min 83.2% (`c27_numbers.tex:1866-1877`); on the held-out suite the same rows close 37.9%, 50.8% and 9.6%. The order reverses.

*Fix.* Report the suite as "59 tasks on 27 templates" in the abstract. Add a suite-statistics table (tasks per template, variables, constraints, refined or not, both distances to v1). Make the 46-task subset the headline of a second column in Table 2, not only of Table 3. Add the development-versus-held-out comparison as a short paragraph in Section 5.6 with its caveats (different task sets and cell counts). Remove the polarity pseudo-constraint from the rendered text in the next suite version. An expert plausibility rating of the 59 specifications needs no simulation and would answer the most likely reviewer objection.

### 7. Baselines are still the authors' re-implementations with unequal tuning and a different system prompt

No official code runs, although the paper says AutoSizer and ATLAS release SKY130 code. No row is calibrated. Baseline hyperparameters were set after the freeze without a development pass, while the reference agent was tuned on v1. The baseline system prompt still opens "You are an expert analog IC designer reproducing a published sizing framework on a frozen topology" (`spectra/baselines/sizing_rows.py:39`), unlike the agent's prompt, and the paper does not say so. GLOVA-style, the best-ranked row, is "an adaptive Gaussian search" with one model call, so the paper's strongest row is closer to a classical optimizer than to GLOVA.

*Fix (text only, short of running official code).* State the tuning asymmetry and the prompt difference in Appendix F. In Section 5.3, describe GLOVA-style as what it is when using it as evidence about model calls. Name the rows by mechanism in one table column (for example "LLM seed + adaptive Gaussian search").

### 8. "Closure does not track model calls" is observational, and one sentence about it is wrong

Spearman's rho between mean calls and closure is 0.41 over the ten rows and -0.04 over the seven rows that call a model (reviewer-computed), so the title is fair as a description. Three limits should be stated. Call counts are chosen by each row, not assigned. The three rows with zero calls are in the bottom half on the held-out suite and collapse on the AnalogGym-derived suite (6.5%, 17.2%, 23.7%), and the backbone study moves closure by 12 to 19 points, so "the search that spends the simulation budget decides closure" (`results.tex:74`) is too strong. And `results.tex:68` says GLOVA-style "reaches its final closure right after" its single call: the right panel of Figure 2 plots closure against calls made, so a one-call row is a step by construction; its closures accrue over about 190 units after that call.

*Fix.* Replace `results.tex:68` and `:74` (replacements below). Either drop the right panel of Figure 2 or caption it as "closure attributed to the number of calls made before the closing simulation".

### 9. Reporting gaps that the existing cells can fill

- Crash and timeout counts per row exist in `h27_analyses.json` (`failures_and_verification`) and are not in the paper.
- Cost in currency: the cells record `cost_usd` (about 125 USD for `H27_FIX` and 228 USD for `H27_E2E`, reviewer-computed). The pre-registration lists "USD-equivalent cost" as a secondary endpoint; the paper omits it.
- Compute totals exclude the 770 protocol-study cells and the sandbox re-runs; `appendix_repro.tex:28` lists what is excluded and does not name them.
- The whole held-out evaluation ran within about 17 hours of the suite freeze (freeze 03:07 UTC, final aggregation 19:30 UTC), with Addenda B to D written during the runs. The paper should give this timeline in one sentence so that readers can judge "pre-registered".
- Verifier determinism and pass tolerance at the boundary are still not stated.
- No benchmark comparison table, no infeasible controls (six control tasks exist in `data/bench/control_tasks.jsonl`), no second-simulator check of certificates.
- Related work on PVT-robust sizing is still thin: `kim2025ppaas`, `tu2025rsizing`, `jung2025hr2` and `ahmadzadeh2026anacraft` are in `refs.bib` and not cited.

### 10. Checklist answers that do not match the paper

- Item 5 (open access): Yes, with a placeholder URL.
- Item 13 (new assets): Yes, while the Croissant record covers the native suites only and no licence file exists.
- Item 1 (claims): Yes; holds only after fixes 1 to 4.
- Item 8 (compute): says development, pilot, certification and Monte Carlo runs are excluded; add the protocol study and sandbox re-runs, and state whether the full project used more compute.
- Item 7 (significance): accurate, but it should add that rank intervals and all-pairs tests are not reported, or the paper should report them.

## Claim-vs-data mismatches

Every numeric macro I checked reproduces the summary files. The mismatches are in wording.

| # | Quote | File:line | What the data say |
|---|---|---|---|
| 1 | "Rankings measured on the test suite do not carry over"; "a ranking on one suite does not predict the other" | `abstract.tex:1`; `results.tex:83,89`; `conclusion.tex:4` | Spearman rho 0.62, Kendall tau 0.40 to 0.43 between the two suites (Table 3 values). The leader changes; ATLAS-style is last on both suites and TPE and AnalogCoder-style stay in the bottom four |
| 2 | "restricting the model to programs over lookup-table sizing pays off on fixed topologies" | `results.tex:99` | Fixed-topology closure without programs 57.6% against 61.0%, p_Holm 1.000 (`h27_fixabl_a3_summary`) |
| 3 | "with programs disabled, so that the model writes widths and lengths" | `results.tex:95` | The end-to-end arm keeps the program and disables `lut.size` (`appendix_impl.tex:57`, `appendix_limitations.tex:15`) |
| 4 | "no other end-to-end arm differs significantly" | `results.tex:95` | No arm differs after correction; the named arm has p_Holm 0.064 |
| 5 | "At a fixed budget the corner protocol decides robust closure" | `abstract.tex:1`; `intro.tex:56`; `results.tex:26` | 1 of 9 external rows changes significantly between fixed set and exchange; median effect +7.1 points; best-versus-best 45.7% against 52.9%, untested; no TT-then-full-grid arm |
| 6 | "The protocol moves a row's robust closure by as much as the choice of row does ... GLOVA-style alone moves by +32.9 points" | `results.tex:34` | GLOVA-style is the maximum of nine effects (-11.4, -1.4, 0.0, +1.4, +7.1, +8.6, +10.0, +12.9, +32.9) |
| 7 | "a shared risk-ordered exchange" | `abstract.tex:1` | Random order 43.8% and no forecast 53.3% against 51.4%, neither significant; the paper itself says the forecast does not carry the effect |
| 8 | "early exit and the growing active set carry the effect, not the forecast" | `results.tex:30` | No arm isolates early exit or promotion; the conclusion is drawn from three non-significant arms |
| 9 | "its runs pass the screen and then fail conditions they never simulated" | `results.tex:30` | The arm also keeps a verified-failing candidate at score 0 (`appendix_impl.tex:57`); 25.7% mixes protocol and implementation |
| 10 | "checking every candidate on the full grid closed at most 12.9% of robust tasks" | `abstract.tex:1` | 12.9% of robust cells, three rows only (SPECTRA, TPE, AnaFlow-style), seeds 0 to 1; with three seeds the same arm closes 12.4% (`results.tex:30`) |
| 11 | "separates a top group of sizing methods from the rest" | `intro.tex:56`; `results.tex:109`; `conclusion.tex:4` | Pre-registered test: SPECTRA not separated from four of the "rest"; all-pairs: 16 of 45 pairs; rank intervals overlap |
| 12 | "the template-level test ... separates it from seven" explained by ties and repeated counting | `results.tex:111` | The template test changes the effect size (+0.6 to +16.8 points against GLOVA-style; -13.0 to -5.2 against the generator) |
| 13 | "the end-to-end order is unchanged as well" | `results.tex:107` | Order unchanged, but the generator's lead is no longer significant (raw p 0.070 on 46 tasks) |
| 14 | "the fixed-topology top group is unchanged" | `results.tex:107` | Membership unchanged; SPECTRA drops 5.2 points, GLOVA-style 0.4, and the order inside the group changes |
| 15 | "a gap that disappears with the largest backbone"; "a gap that closed" | `abstract.tex:1`; `conclusion.tex:4` | Seed 0, 59 cells per row; gap not significant at any backbone (p 0.39, 0.14, 1.0); two crashed reference-agent cells counted as failures |
| 16 | "From Haiku to Opus ... closure rises" | `results.tex:72` | AnaFlow-style: 54.2, 50.8, 62.7 (Haiku, Sonnet, Opus); not monotone |
| 17 | "GLOVA-style makes a single call and reaches its final closure right after it" | `results.tex:68` | Closure accrues over about 192 units after the call; the step is an artefact of the calls axis |
| 18 | "The three rows without model calls lose the most" | `results.tex:87` | True with the repaired SPECTRA row (-12.6); with the frozen filter SPECTRA loses 27.7, more than ATLAS-style (-21.7) and TPE (-18.1) |
| 19 | "direct netlist generation beats program-based agents" | `intro.tex:56` | One program-based agent; Gen+TPE against it is p_Holm 0.098 on closure |
| 20 | "on robust tasks both are ahead (... p_Holm = 0.042 and 0.035)" presented with the pre-registered endpoints | `results.tex:24`; Table 2 caption | End-to-end PVT closure is a secondary endpoint (`PREREGISTRATION.md:17-24`; `h27_e2e_summary.md` labels it "secondary") |
| 21 | "we run twelve methods with three seeds on the test suite and on an AnalogGym-derived transfer suite"; "Across twelve methods and three seeds, the corner protocol decided robust closure" | `abstract.tex:1`; `conclusion.tex:4` | Ten rows run on the AnalogGym-derived suite; the protocol study has ten rows and two seeds and is exploratory |
| 22 | "The held-out matrices used ... 1,243,314 condition units" directly after "Units are budget-charged condition units without the verifier's simulations" | `appendix.tex:142` | The total includes 151,418 verifier units (`h27_compute_totals.json`) |
| 23 | "This datasheet covers ... the AnalogGym transfer suite" | `appendix_datasheet.tex:7,11,19` | Main text calls it "AnalogGym-derived"; the datasheet keeps the old name four times |
| 24 | Open access: Yes | `checklist_filled.tex` item 5 | `main.tex:57` placeholder URL; no `LICENSE` file |
| 25 | Development split "12 families" | `benchmark.tex` Table 1 | 24 tasks on 17 templates (Round 1 minor 3, not changed) |

Underclaims the authors could state:

- The protocol reorders rows (tau about 0.1 between fixed-set and exchange orderings).
- The development-to-held-out reversal end to end (92.4% to 37.9% for the reference agent, 83.2% to 50.8% for the generator).
- Typical-condition scoring overstates every row: Table 2 already has TT and closure for all ten rows; `results.tex:22` gives the reference agent only.
- Four fixed-topology and six end-to-end tasks are closed by no method; these are the suite's open problems and deserve a sentence each.

## Writing and tone issues

**Requirements check.**

- Title "NAME: ...": met.
- Abstract about six sentences: six by count, about 215 words. Sentences 3 and 4 each join two sentences with a semicolon, and sentence 5 has more than 60 words. Split or cut (replacement below).
- Introduction in five parts ending with contributions that include findings: met.
- Each experiment subsection opens with its purpose: met for 5.1 to 5.4 and 5.6. Section 5.5 opens "This part explains the end-to-end endpoint", which names no measurement. Sections 5.1 and 5.6 have no closing statement of what the results demonstrate; 5.2 to 5.5 have one.
- Per-metric findings: Sections 5.2 to 5.5 are organised by analysis (arms, calls, units, backbone), which reads well. Section 5.1 reports closure and PVT closure; violation, units and calls are in Table 2 and not discussed.
- Conclusion four to six sentences: five. Met.
- Defensive hedging: little. Three passages remain (below).
- AI-sounding phrasing: none found in the main text.
- Citations: all 28 cited keys exist in `refs.bib`. Spot-check of four 2026 arXiv entries against the abstract pages: `long2026analogscout` (2610.37319; title, authors and "16k simulations" confirmed), `rajabi2026analogportbench` (2610.33088; five process corners and infeasible tasks confirmed), `zhang2026razavibench` (2611.20935; title and authors confirmed), `adbench2026longhorizon` (2609.33356; title, corporate author and 50 tasks confirmed; the abstract does not state SKY130, 30 PVT conditions, 20 mismatch samples or an isolated verifier, so check those four claims in `related.tex:6` against the full text). `results/citation_arxiv_check.json` covers ten of the cited keys by title. Still to confirm by hand: the page ranges of `yu2026autosizer` (151161 to 151186) and `bao2026analogagent` (10419 to 10429), the DOI of `li2026analoggymopt`, and the "300 samples" and "1000 optimizer trials" figures in `intro.tex:6`.
- Anonymity: author block and PDF metadata are clean. The appendix cites repository paths (`refine-logs/EXPERIMENT_TRACKER.md`, `spectra/baselines/`), and `PREREGISTRATION.md` Addendum D cites `review-stage/round1_*_reviewer.md`; scrub the release, including `CLAUDE.md` and `README.md`, which still describe earlier matrices.
- Nine-page limit: met. The conclusion ends and the references begin on page 9.
- Checklist consistency: see weakness 10.

**Abstract, sentences 5 and 6 (replace).**
> At a fixed budget of 300 units the corner protocol changes which sizing method leads on robust tasks: one method closes 52.9% of robust runs with a shared early-exit exchange and 20.0% with a fixed screening set, and simulating every candidate on the full grid closes at most 12.9%. Closure is not ordered by the number of model calls (the two best-ranked sizing methods make 1.0 and 4.5 per run), and the leading method changes on the AnalogGym-derived suite although the two rankings correlate (Spearman 0.62). End to end, a direct netlist generator closes more tasks than our program-based reference agent (50.8% against 37.9%).

This makes seven sentences; merge the first two sentences of the abstract to return to six ("Language-model agents are now asked to turn an analog specification into a sized circuit that holds across process, temperature and supply (PVT), but existing benchmarks check the typical condition only, use idealized device models or do not show that their targets are reachable, at budgets that differ by more than an order of magnitude.").

**Line edits.**

1. `results.tex:26` "The corner protocol decides robust closure"
   Replace: "The corner protocol changes which row leads on robust tasks".
2. `results.tex:30` "its runs pass the screen and then fail conditions they never simulated"
   Replace: "its runs pass the screen and then fail other conditions, and this arm keeps searching around a candidate that failed verification (Appendix H)".
3. `results.tex:30` "early exit and the growing active set carry the effect, not the forecast."
   Replace: "the forecast and the guard band add nothing measurable; the arms do not separate early exit from the growing active set."
4. `results.tex:34` "The protocol moves a row's robust closure by as much as the choice of row does: under the exchange the external rows span ... and GLOVA-style alone moves by +32.9 points between two protocols."
   Replace: "The protocol changes the order of the rows: the fixed-set and exchange rankings of the ten rows have a Kendall correlation of 0.09, and the largest single change, for GLOVA-style, is 32.9 points, as large as the spread between rows under the exchange. One of the nine external rows changes significantly."
5. `results.tex:68` "GLOVA-style makes a single call and reaches its final closure right after it."
   Replace: "GLOVA-style makes a single call and then searches without the model."
6. `results.tex:74` "On fixed topologies the model contributes a starting region or a handful of proposals, and the search that spends the simulation budget decides closure."
   Replace: "On fixed topologies the number of model calls does not order the rows. A few calls help: the three rows without any call are in the lower half on both suites, and a larger backbone adds 12 to 19 points on one seed."
7. `results.tex:72` "closure rises from 52.5% to 64.4% for SPECTRA, 54.2% to 62.7% for AnaFlow-style"
   Add: "(AnaFlow-style closes 50.8% with Sonnet, so the trend is not monotone)".
8. `results.tex:83` "Rankings do not transfer between suites"
   Replace: "The leading row does not transfer between suites".
9. `results.tex:89` "so the change has no single cause, but a ranking on one suite does not predict the other."
   Replace: "so the change has no single cause. The two rankings correlate (Spearman 0.62) and ATLAS-style is last on both, but the leader differs."
10. `results.tex:93` "This part explains the end-to-end endpoint"
    Replace: "This analysis compares cost and ablations of the two end-to-end rows to locate where the reference agent loses closure".
11. `results.tex:95` and `:99`: replacements given under weakness 4.
12. `results.tex:105` "the suite is neither saturated nor solved by chance."
    Replace: "four fixed-topology tasks are closed by no row and two by every row, so the suite is neither saturated nor solved by chance."
13. `results.tex:109` "The suite separates a top group but does not order it."
    Replace: "Three rows are the only ones that rank first under resampling; the task-level test does not separate them from the next four rows."
14. `results.tex:111` "The Wilcoxon test drops the many tied tasks, while a task-level test counts a difference concentrated on a few templates several times; users of the benchmark should report both."
    Replace: "The two tests estimate different quantities: the task-level mean weights the six single-template families five times, the template-level mean once. Against GLOVA-style the two estimates are +0.6 and +16.8 points. Users of the benchmark should report both with their effect sizes."
15. `results.tex:4` "answer five benchmark questions whose answers hold whichever method wins"
    Replace: "answer five questions about the benchmark". (Section 5.5 is about which method wins.)
16. `intro.tex:56` "\textbf{Findings that hold whichever method wins}"
    Replace: "\textbf{Findings about the benchmark}", and reword the five clauses as in the abstract replacement.
17. `conclusion.tex:4` sentences 2 to 4: align with the reworded findings; replace "Across twelve methods and three seeds, the corner protocol decided robust closure at a fixed budget" by "At a fixed budget the corner protocol changed which sizing row led on robust tasks", and "a gap that closed with the largest backbone" by "on one seed the two rows tied with the largest backbone".
18. `appendix.tex:131` "which we checked task by task" (defensive aside).
    Replace: end the sentence at "unchanged" and cite the script that performs the check.
19. `appendix_impl.tex:63` "We did not change the frozen method for the pre-registered matrices. Instead, ..."
    Replace: "The pre-registered matrices keep the frozen filter. The SPECTRA row of the AnalogGym-derived suite was re-run in full with the syntax-tree check, ..."
20. `appendix.tex:124` "For readers who use SPECTRA as a reference point, these results go against it."
    Replace: "Results against the reference agent:".
21. Number formats: "p_Holm = 1.5e-04" (`results.tex:32`, from `\ProtoGlovaPHolm`) next to "$<10^{-3}$" elsewhere; "moves by +32.9 points"; "48.6% and 48.6%" (write "48.6% each"). Use one p-value format.
22. "Level with" (five occurrences in `results.tex` and `appendix.tex`): replace by "not separated from".

## Minor

1. Footer reads "Submitted to 40th Conference on Neural Information Processing Systems (NeurIPS 2026)"; expected with the 2026 style file, note it in the cover letter.
2. Figure 2: axis labels say "Condition evaluations" and "LLM calls" while the text says "condition units" and "model calls"; the legend covers the early part of the curves; "CMA- ES" has a stray space.
3. Table 3 mixes three seed sets (closure and ranks on seeds 0 to 2, protocol columns on seeds 0 to 1) and two SPECTRA numbers for the same arm appear in the paper (fixed set 28.6% in Table 3, 25.7% in Section 5.2; full grid 12.9% in the abstract, 12.4% in Section 5.2). Put the seed set in the column header and use the same seed set in the abstract and the section.
4. Table 2 bolds the highest PVT closure but not the lowest violation; the caption should say which direction is better for "Viol.".
5. `results.tex:22`: "Typical-condition scoring would overstate every row" cites one row. Give the range over the ten rows.
6. Appendix A.2 "Verification cost" says the generator "is not shown" in Figure 4; say why in the caption.
7. The mismatch Monte Carlo, when it lands, should be reported per family and not only as a mean per row: closure on a latch or comparator task says little if mismatch yield there is low, and a mean hides that.
8. `appendix_repro.tex:26`: replay "can diverge in its final steps"; still not quantified (Round 1 minor 8).
9. `scripts/build_heldout.py:7-8` still says "60 tasks in total" and "archive rows already used ... are excluded" (Round 1 mismatch 15).
10. `main.log` reports "Float too large for page by 3.2pt" for the hyperparameter table of `appendix_impl.tex`; shorten it by one row.
11. Section 4 "Methods under study" is one 330-word paragraph; split after the list of rows and after the reference-agent description.
12. Section 3.5 says tasks are "content-addressed"; give the digests' location (manifest) in the same sentence, and add them for the AnalogGym-derived files.
13. While rendering pages for this review I wrote `main.txt`, `fixany-1.png` and `pg-01.png` to `pg-09.png` into the shared scratchpad directory; files of the same names there may have been overwritten. No project file was touched.

## Top 10 fixes

1. Reword finding 1 to "the corner protocol changes which row leads" and support it with the rank correlation between protocols; mark the reference agent's fixed-set arm as a different protocol; drop "risk-ordered"; note that the practical TT-then-full-grid protocol ran only end to end, where it is not worse.
2. Reword finding 3 to "the leading row does not transfer" and report Spearman 0.62 and Kendall 0.4 between the suites; report the AnalogGym certificate search budget.
3. Replace "separates a top group" by the evidence: add all-pairs separation (16 of 45), rank intervals, tau across seeds, none/every-row task counts, and both effect sizes for the task-level and template-level tests; replace "level with" by "not separated from".
4. Correct Section 5.5: programs do not "pay off" on fixed topologies (57.6% against 61.0%, p_Holm 1.0); the end-to-end arm disables lookup-table sizing, not programs; say "our reference agent", not "program-based agents"; report that the end-to-end lead loses significance without the flagged tasks; state the backbone tie as a one-seed observation.
5. Publish the release: anonymized persistent URL, `LICENSE` file, Croissant record covering every file including the AnalogGym-derived suite, certificates separated from task files, template netlist text in fixed-topology tasks, canary string.
6. Add maintenance, submission and contamination paragraphs (maintainer, versioning, re-verification of submitted cells, seed refresh schedule, what the backbone may have seen).
7. Report what the cells already hold: crashes and timeouts per row, cost in USD, the excluded protocol-study and sandbox cells in the compute totals, and the one-day timeline of freeze, runs and addenda.
8. State the suite as "59 tasks on 27 development templates" in the abstract; add a suite-statistics table; give closure without the 13 flagged tasks in Table 2; add the development-versus-held-out reversal (92.4% to 37.9% against 83.2% to 50.8%) as evidence for the post-freeze split.
9. Disclose the baseline tuning asymmetry and the different baseline system prompt; describe GLOVA-style by its mechanism where it is used as evidence about model calls; fix `results.tex:68` and the right panel of Figure 2.
10. Align the checklist (items 1, 5, 8, 13), rename "AnalogGym transfer suite" in the datasheet, fix the compute sentence in `appendix.tex:142`, label end-to-end PVT tests as secondary, unify seed sets and p-value formats, and verify the four claims about the long-horizon bench plus the two suspicious page ranges in `refs.bib`.
