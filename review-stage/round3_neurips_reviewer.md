# Round 3 review: NeurIPS 2027 Evaluations & Datasets track

Submission: "SPECTRA-Bench: Certified Held-Out SKY130 Tasks and a Budgeted Harness for PVT-Robust Analog Sizing"
(PDF built 2026-11-29 23:15 UTC, 39 pages; main body pages 1-9, references from page 10).

What I read: the PDF (via `pdftotext -layout`); `paper/neurips2027/main.tex`, every file in `sections/`,
`checklist_filled.tex`; `paper/shared/c27_numbers.tex`, the shared appendices and `tables/`;
`refine-logs/PREREGISTRATION.md` (re-read after it changed on disk at 23:29 UTC; it now has a Correction note and
an Addendum F dated 2026-11-30), `refine-logs/ROUND3_REVISION_BRIEF.md`, `refine-logs/EXPERIMENT_TRACKER.md`,
`review-stage/AUTO_REVIEW.md`, `review-stage/round2_neurips_reviewer.md`; the result files `h27_*_summary.*`,
`protocol_study.json`, `h27_analyses.json`, `h27_compute_totals.json`, `ag_compute_totals.json`,
`h27_fix_mc_yield.json`, `sandbox_secondary.json` and `corner_forecast_eval_h27.json`; the task files, `croissant.json`,
`heldout_manifest.json` and `analoggym_certificates.json`; and `scripts/c27_numbers.py`, `h27_analyses.py`,
`protocol_study.py`, `sandbox_secondary.py`, `run_bench.py` and `spectra/baselines/sizing_rows.py`.

I recomputed some numbers from `results/raw/H27_FIX` and `results/raw/H27_E2E` with a read-only script: closure,
headroom counts, median units to close, the per-seed spread and an approximate minimum detectable difference. I
also checked the Croissant SHA-256 digests, counted the archive lines in `data/explore/` and scanned the
model-response cache. I ran no experiment, ran no git command and edited no file except this report.

---

## 1. Summary

The paper releases a SKY130 analog benchmark and an evaluation harness. Its main suite, SPECTRA-Bench-H, has 59
held-out tasks on 27 development templates, 35 of them robust and checked on 45 conditions. Each task has a
re-simulated reference design. The harness charges simulation in condition units, caps model calls at 12 and
re-simulates every answer outside the budget. A pre-specified study runs 12 methods plus a random-search floor on
two views of the suite and on a 31-task AnalogGym-derived suite. The reference agent does not win. On fixed
topologies it is in an unresolved top three. End to end it loses to a direct netlist generator.

The paper reports five findings:
- the corner protocol changes which row leads on robust tasks;
- model calls do not order the rows;
- the leader changes between suites;
- direct generation leads end to end;
- the suite separates the weakest rows but not the top three.

This round is clearly better. The Addendum E comparators answer the Round 2 complaint that the corner study used
only weak comparators. "Level with" is gone. Unfavourable results each get one sentence in the main text. The
Croissant record covers ten task files, and all ten digests match. Nearly every number I traced matches its source.

Five problems remain:
- The headline finding is exploratory and is worded as if it were settled.
- The suite is small, reuses the development templates and resolves only large differences.
- The release still lacks a hosted URL and a licence file.
- The harness builds in a component of the reference agent.
- There is a concurrent-submission problem (Section 3, W6).

## 2. Score and confidence

**Score: 5 / 10 (borderline reject).**
**Confidence: 4 / 5.**

The evaluation methodology is careful and candid, and it is the paper's real strength. As a dataset contribution,
59 template-derived tasks with 22% flagged and no expert review is thin. The release also does not yet meet the
track's hosting expectations. A 6 is reachable with text changes and a hosted archive. A 7 would need a larger or
designer-reviewed suite, or new topologies.

## 3. Strengths

1. **The feasibility witness is executable.** Every certified task carries a reference design that passed the final
   rendered constraints on re-simulation, on all 45 conditions for robust tasks. I confirmed that the fixed-topology
   files carry no `ref` field. 36 of 59 references were refined and 23 are archive points (`heldout_tasks.jsonl`).
2. **Budget accounting is sound.** Units are charged per condition through one locked evaluator, rule-check
   rejections are refunded, and the out-of-budget verdict alone decides closure. The paper also counts the
   verifier's simulations: 161,078 of 1,306,823 units.
3. **The split post-dates the method, and its weaknesses are disclosed.** The suite was generated after the
   method freeze with seed 2027. The 0.10 distance rule is stated with its history. The 13 flagged tasks are
   named and every comparison is repeated without them. The failed slot is listed.
4. **The analysis is pre-specified and every endpoint is reported.** The paper uses task-level Wilcoxon tests with
   Holm correction, template-bootstrap intervals and a template-level permutation test. It names the estimand
   difference between the two tests, which gives opposite answers in two places. A post hoc all-pairs test
   follows. Every unfavourable result has a main-text sentence. Appendix A.10 lists ten results against the
   reference agent.
5. **The corner study is now meaningful.** The industrial five-corner set and TT-gated full verification both
   score verified violations, which removes the Round 2 straw-man objection. The failing-condition profile (median
   20 of 44 conditions fail; ff/125 C/1.98 V fails in 77% of failing designs) explains why verification order
   hardly matters, and the paper reports that its own prior is miscalibrated.
6. **Provenance is reproducible.** Each cell carries an evidence record. The paper generates its numbers with
   macros (I found only two hand-typed constants, both correct), and the model-response cache is released for
   replay.
7. **The documentation is unusually complete for the area.** The datasheet covers motivation, composition,
   certificates, collection, contamination and maintenance. The paper discloses the licences of vendored assets,
   the AnalogGym target relaxation (24 of 31 tasks), the pre-freeze pilots on 2 topologies, and the fact that the
   PDK sheet misstates resistor temperature behaviour.

## 4. Weaknesses that would sink it (ranked)

### W1. The abstract's lead finding rests on an exploratory, low-power study, and the wording outruns it

The abstract's fourth sentence and the first finding of Sections 1, 5.2 and 6 come from Addenda C to E. Addendum C
was written during the runs and Addendum E after the final aggregation. External rows use two seeds and 35 tasks.
The abstract never says "exploratory".

- **"Matches the industrial five-corner set" is read off non-significance.**
  - For external rows the five-corner gaps are +11.4 points (GLOVA-style: 52.9 against 41.4), -5.7 points
    (ADO-LLM-style) and +7.1 points (TPE). The Holm-adjusted p-values are 0.59 to 0.68.
  - On the same two seeds, the paper's own +8.6-point SPECTRA gap is also "not separated" (`p_holm_vs_classic5` =
    0.594 in `protocol_study.json`). It becomes significant only once seed 2 is added (Table 6a: pHolm 0.031).
  - Under the paper's own logic, the external-row "match" is a power statement and not an equivalence result.
    No equivalence margin is given.
- **"For every method tested" is contradicted by the end-to-end view.**
  - The AnalogCoder-style generator checks each TT-passing netlist on the full grid, which is TT-gated full
    verification. It reaches 53.3% PVT closure and leads that view.
  - The reference agent's own end-to-end "v1 adaptive corners" arm checks all 45 conditions for every TT-passing
    design. It closes 37.1% PVT against 31.4% for the exchange on seed 0 (Table 7c).
  - Appendix I concedes the point ("an agent that proposes one netlist per model call ... can afford to check each
    on the full grid"). The abstract should say "for every fixed-topology method tested".
- **"Changes which method leads" compares leaders that are not separated.**
  - Under the exchange, GLOVA-style (52.9%), SPECTRA (51.4%) and ADO-LLM-style (47.1%) are within 6 points of
    each other, and nothing tests them against one another.
  - Against the fixed set, one of nine external rows changes significantly.
  - The ten-row ranking under the fixed set includes SPECTRA's fixed-set arm, which the caption itself says is a
    different, handicapped protocol.
- **The transfer correlation is weaker than "the rankings correlate" implies.**
  - Spearman 0.64 has p = 0.047 and Kendall 0.46 has p = 0.070 (`h27_analyses.json`). Neither p-value is printed.
  - The correlation is driven by the three zero-call rows and AnalogCoder-style at the bottom. Over the seven
    model-based rows, Spearman is 0.21 (p = 0.65, reviewer-computed).
  - It uses the post hoc syntax-tree SPECTRA row. With the pre-specified frozen-filter row, rho = 0.61 (p = 0.061)
    and tau = 0.39 (p = 0.13).
- **The protocol under study is part of the reference agent.** The "shared lazy corner exchange" is the generic part
  of the reference agent's own module, and the harness imposes it on every fixed-topology row. A benchmark finding
  that "the protocol decides the leader" is then partly a statement about the authors' module. That module also
  appears as the headline of a concurrent method paper (W6).

*What would fix it:*
- Label the finding "exploratory, two seeds" in the abstract.
- Replace "matches" with "is not separated from", and restrict "every method" to the fixed topology.
- Print the p-values of the correlation, and the correlation over model-based rows.
- Planned Addendum F (a 2x2 of early exit against promotion, three seeds) would identify the mechanism. Add the
  same arms for at least two external rows on three seeds.

### W2. The suite is small, reuses development templates, is calibrated by CMA-ES, and resolves only large differences

Composition:
- 59 tasks sit on 27 templates, and all of them come from development.
- Six templates hold 30 tasks (5 each), eight hold 2, and thirteen hold 1.
- Design spaces have 3 to 12 variables (median 6) and 3 to 11 constraints (`heldout_sizing_tasks.jsonl`).
- 13 tasks (22%) are flagged. All five op-amp-application tasks are flagged, and on that family SPECTRA closes 100%
  against 26.7% for GLOVA-style.

Generator artefacts are more common than "some specification texts" suggests:
- 20 of 59 texts render a pass/fail check as "correct output polarity (1 = yes) of at least 1". This covers every
  op-amp, reference, comparator and latch task.
- All 35 robust texts say "VDD = 1.8 V" next to "supply 1.62-1.98 V".

No designer has reviewed a target or certificate. The suite contains no infeasible controls, although
`data/bench/control_tasks.jsonl` already holds six.

Targets are calibrated by CMA-ES:
- Native targets come from CMA-ES archives (17,390 evaluations; I confirmed the count in `data/explore/`) plus
  short CMA-ES refinements, with tier-3 margins of 1 dB, 2 degrees or a factor of 0.95.
- The AnalogGym certificates used 143 to 612 TT evaluations per nominal task, and robust certificates added about
  300 condition evaluations (`analoggym_certificates.json`). That is two to three times a row's 300 units.
- The paper flags the CMA-ES bias only for the AnalogGym-derived suite. The same sentence applies to the native
  suite.

Discriminative power:
- The paired-difference standard deviations against SPECTRA are 0.35 to 0.46. With 59 tasks this gives a minimum
  detectable difference of about 13 to 17 points at alpha = 0.05 and 17 to 21 points at the first Holm step
  (80% power, normal approximation, reviewer-computed).
- Per-seed closure moves by up to 15 points for one row (Artisan-style: 42.4, 52.5 and 57.6).
- This is why only 16 of 45 pairs separate and why the top three are unresolved.
- Every single-seed analysis (backbone study, end-to-end ablations) sits inside this noise.

For a benchmark paper, this is the deciding weakness. The candour is welcome, but it does not add tasks.

*What would fix it:*
- Print the minimum detectable difference.
- Release the six control tasks as an infeasible-control split.
- Remove the polarity pseudo-constraint and the duplicate VDD from the rendered text in the next suite version.
- Have even one designer rate the 59 specifications for plausibility.
- Add at least a handful of tasks on topologies not used in development.

### W3. The release and documentation do not yet meet the track

- **No hosted dataset and no URL.** The paper relies on "an anonymized archive in the supplementary material", and
  `review-stage/AUTO_REVIEW.md` lists "upload of the anonymized archive" as open. Recent D&B/E&D calls expect a
  reviewer-accessible hosted dataset with Croissant metadata at submission. A supplementary archive alone risks a
  desk issue. Checklist items 5 and 13 answer [Yes] on the strength of an artefact that does not yet exist.
- **No root `LICENSE`.** MIT is "recorded in the Croissant metadata" only. The vendored AnalogGym (BSD-3) and
  SKY130 (Apache-2.0) licence files are present.
- **The Croissant record has gaps.**
  - It has no dataset-level `url`, and its `contentUrl` values are repository-relative.
  - `rai:dataCollectionType` includes "Manual Human Curation", while the datasheet says no designer reviewed the
    held-out specifications or certificates. This presumably refers to the 25 practitioner tasks; say so.
  - `analoggym_certificates.json` and `heldout_manifest.json` are not listed.
  - `dev12_e2e_tasks.jsonl` is listed but appears nowhere in the paper. Table 1 shows only the 24-task split.
- **The reference designs are not hidden.** `heldout_tasks.jsonl` carries `ref` and `ref_metrics` for all 59 tasks,
  and the runner passes the whole record to the method. The abstract's "hidden reference design" is therefore a
  harness convention. For a public leaderboard it cannot be enforced, because the maintainers cannot detect a
  method that reads the fields. Move certificates to a separate file that the runner never loads.
- **The fixed-topology tasks are not self-contained.** Each task points to `topology_source:
  spectra.bench.templates` plus a digest, so a user needs the harness code to know the circuit.
- **The reproduction commands are broken in the PDF.** `\path{--baseline-pvt fixed3}` renders as
  `--baseline-pvtfixed3`, and `--sandbox-check ast` renders as `--sandbox-checkast` (PDF lines 761-767). The
  runner (`scripts/run_bench.py`, l. 318 and 324) needs the space.
- **The experiment tracker is stale.** The paper sends readers to `refine-logs/EXPERIMENT_TRACKER.md` for
  experiment names, but that file still says "running" and "held-out 60".
- **The data directory needs pruning.** `data/bench/` holds 50 files, including `.partial.jsonl` copies and legacy
  subsets. Release only the files named in the Croissant record.

### W4. The harness and baselines entangle the benchmark with the reference agent

- **Fixed protocol.** All fixed-topology rows run SPECTRA's corner protocol (W1), and the end-to-end AnalogCoder-style
  generator runs a different one. The end-to-end comparison therefore confounds strategy and protocol, and Table 2b
  says so only in a footnote.
- **The verifier is not independent.** It calls the same evaluation function with the same testbenches and deck
  cache (Appendix D). A measurement bug would pass unnoticed through both. Certificates were checked with ngspice
  only. The repository holds Xyce work from development that could cross-check a subset.
- **Re-implementations named after published systems.** No released code runs and no row is calibrated.
  - The best-ranked fixed-topology row, "GLOVA-style", is a (1+1) evolution strategy with an LLM-chosen start
    (`sizing_rows.py`, l. 671-702: sigma 0.25, x1.1 on success, x0.7 after six failures). GLOVA's RL policy is not
    reproduced.
  - Readers will cite "GLOVA-style leads" as a result about GLOVA. Name rows by mechanism in the main tables, and
    keep the framework name as an attribution.
  - Add a box-centre-start control for the GLOVA-style search. It costs no model calls and shows whether the one
    LLM call or the step-size rule produces the 12-point gap over CMA-ES.
- **Tuning and prompt asymmetry.** SPECTRA was tuned on v1 tasks built on the same templates. The baselines were not
  tuned and share a "reproducing a published framework" system prompt. This is disclosed, but it biases every
  comparison in the reference agent's favour. The end-to-end loss makes this less worrying, but the fixed-topology
  tie is harder to interpret because of it.
- **The call cap shapes one finding.** AnalogCoder-style proposes one point per call, so the 12-call cap limits it to
  about 30 units of 300. "Closure does not track model calls" is partly a property of the harness's two caps, not
  of the methods.

### W5. The pre-registration is a mutable file in the repository

The paper is honest that the plan "was not deposited with a third party". The file itself shows why that matters:
- Addendum A contains an in-place correction ("an earlier note said 0.14").
- A "Correction note (2026-11-30)" and an "Addendum F (2026-11-30, before any run of these arms)" now appear in a
  file last modified at 2026-11-29 23:29 UTC, with no time zone given.
- Addendum E was designed after the final aggregation. Its comparators were chosen after the failure frequencies
  were known, and a `prior5` arm was coded and then dropped.

This is not misconduct, and choosing comparators after seeing the data helps the comparator, not the exchange. But
the "dated addenda" offer no third-party timestamp. The paper now says "Addenda A-E" while the file has A-F.

*What would fix it:* deposit the plan and its addenda on OSF or a similar service before the camera-ready,
timestamp each addendum with a time zone, and keep later corrections out of earlier addenda.

### W6. Concurrent submission risk (policy, outside the score)

`paper/icml2027/` holds "SPECTRA: Lazy Corner Exchange for Budgeted PVT Closure of Analog Circuits". Its abstract
headlines the same held-out comparison with the same macros: SPECTRA exchange
`\PvtAblESpectraPvtsuccess` = 51.4%, against the five-corner set at 41.0% and TT-gated verification at 23.8%. That
is Section 5.2 and Table 6a of this paper. `AUTO_REVIEW.md` lists "Concurrent submission: ICML and ICCAD now share
the headline claim" as open. If these overlap in review periods, NeurIPS' dual-submission policy is at risk. The
authors must either separate the claims or sequence the submissions.

## 5. Minor issues

1. The page-1 footer reads "Submitted to 40th Conference ... (NeurIPS 2026)", from the 2026 kit.
2. Figures 4 and 5 label the axis "Condition evaluations", and the caption apologizes for it. Relabel the figure as
   "condition units".
3. The paper uses an ASCII hyphen as a minus sign ("-2.3 points [-11.9, +8.3]", Table 3 Delta). Use `$-$`.
4. Table 3 mixes the seeds 0-1 SPECTRA row (TT-gated 27.1, five-corner 42.9) with text that immediately quotes the
   seeds 0-2 values (23.8 and 41.0). Say "seeds 0-1" in the row label, or give the three-seed values.
5. The same comparison has two Holm-adjusted p-values: exchange against the fixed set for SPECTRA, seeds 0-1, is
   0.041 in Table 3 and 0.018 in Table 6b, because the families differ (see the mismatches in Section 6).
6. "TT success exceeds closure for every row" holds by construction, since a robust closure requires a TT pass.
   Drop it as a finding.
7. The "within 15%" set is a subset of the "dominated" set (9/5/4 gives a union of 13). Say so, or readers will
   add 9 + 5 + 4.
8. Calling a unity-gain follower "degenerate" (H-opamp_app-00) is odd, because a follower is a standard
   specification. The degenerate cases are the gains of 0.001 to 0.03 V/V.
9. "Industrial five-corner set" needs a citation or a neutral name ("supply-extreme five-corner set").
10. The title says "Analog Sizing" while half the study is end-to-end synthesis.
11. `scripts/c27_numbers.py` hard-codes `NTemplates` (28) and `NExploreEvals` (17,390). Both are correct, but
    "the manuscript contains no hand-copied results" is not literally true.
12. The compute paragraphs omit the 177 cell-hours of the AnalogGym matrices (`ag_compute_totals.json`).
13. The end-to-end headroom counts (6 tasks closed by no row, 2 by every row) exclude SPECTRA-min. With it, no task
    is closed by every row. State the row set.
14. Only 3 of the 31,193 cached responses contain tool-call markup, but two Opus responses try to
    `apt-get install ngspice`, `pip install volare` and write files into a CLI scratchpad path
    (`data/llm_cache/44/44ba7674...json`, 692 s and 44.7k output tokens, `data/llm_cache/6c/6ce433a7...json`). Nothing
    shows these ran. However, the model saw a scratchpad path, which sits poorly with "the default system prompt
    replaced". State the count and confirm that tools cannot execute.
15. "Row" is used as a noun for a method configuration throughout. Define it once in Section 4.

## 6. Spot-checks of numbers and dataset claims (20 traced)

| # | Claim (location) | Traced to | Result |
|---|---|---|---|
| 1 | Table 2a: SPECTRA 61.0 [49,75]; ADO-LLM 63.3; GLOVA 60.5; pHolm 0.091-0.233 for the rest; TPE 0.013 | `h27_fix_summary.md`; closure recomputed from raw cells (0.6102, 0.6328, 0.6045) | Match |
| 2 | Table 2b: 37.9 / 50.8 / 48.0 / 43.5 / 9.6; difference -13.0 [-23.3, -2.1]; pHolm 0.015; PVT 0.042 and 0.035 | `h27_e2e_summary.md`; raw cells | Match |
| 3 | Table 3 cells, Delta, W/T/L | `protocol_study.json` | Values match |
| 3a | Table 3 caption: "Holm over the nine external rows; SPECTRA within its arm family" | `scripts/protocol_study.py` l. 31-32, 108-110: Holm over PAIRS = SPECTRA plus 9 rows (m = 10). GLOVA's 1.53e-4 = 10 x 1.53e-5, and SPECTRA's 0.041 = 9 x 0.0045 | **Mismatch**: the family is ten rows including SPECTRA. Within its own arm family SPECTRA has pHolm 0.018 (Table 6b) |
| 4 | Section 5.2: TT-gated worse, pHolm < 1e-4 / 3.7e-4 / 0.027; five-corner 0.594-0.680 | `protocol_study.json` (3.05e-5, 3.66e-4, 0.0273; 0.594, 0.680, 0.680) | Match |
| 4a | Section 5.2: "For the three rows run under every static protocol" | Table 3 and `protocol_study.json`: GLOVA-style and ADO-LLM-style have no full-grid arm; only TPE ran all four static protocols | **Mismatch** in wording |
| 5 | Spearman 0.64, Kendall 0.46 | `h27_analyses.json` `suite_rank_correlation` | Match. Unreported: p = 0.047 and 0.070; rho = 0.21 over the 7 model-based rows; 0.61 with the frozen-filter row (reviewer-computed) |
| 6 | All-pairs: 16 of 45 and 1 of 6 | `h27_analyses.json` | Match |
| 6a | Section 5.6: "the task-level test does not separate them [top three] from the next four" | `all_pairs_fix.detail`: `ado_llm|autosizer` p_holm = 0.031. AutoSizer-style is 7th by mean rank, inside the "next four" (ranks 4-7) | **Mismatch**. The text two sentences earlier says ADO-LLM is separated from AutoSizer-style |
| 7 | 4 tasks closed by no row (H-amp-02, H-filter-04, H-opamp-00, H-ref-02), 2 by every row; end to end 6 and 2 | Recomputed from raw cells | Match. The end-to-end figure of 2 holds only without SPECTRA-min (0 with it) |
| 8 | 590 failing designs, median 20 of 44, ff/125 C/1.98 V in 77% | `h27_analyses.json` `failing_conditions_fix` | Match |
| 8a | Appendix J: "the nominal supply fails least at every temperature" | `tables/failing_conditions.tex`: for FF at 27 C, 1.62 V = 30 vs 1.8 V = 31; for FF at 125 C, 52 vs 58 | **Partial mismatch**: true on corner averages, not for every corner |
| 9 | Template test: 7 of 9 rows (pHolm <= 0.018), 2 without flagged tasks; end-to-end template p 0.921; end-to-end flagged-out pHolm 0.209 | `h27_analyses.json` (0.0698 x 3 = 0.209) | Match |
| 10 | 59 / 35 / 24 tasks, 27 templates, 36 / 23 refined, distance minimum 0.105 and median 0.20, failed slot amp:1 | `heldout_tasks.jsonl`, `heldout_manifest.json` (0.1048, 0.2021) | Match |
| 11 | 28 templates, 17,390 SPICE evaluations | `data/explore/` (28 templates, 17,390 lines) | Match (hard-coded in `c27_numbers.py`) |
| 12 | AnalogGym suite: 31 / 15 / 16; 24 relaxed (15 robust, 9 nominal) | `analoggym_sizing_tasks.jsonl`, `analoggym_certificates.json` | Match |
| 13 | 5,337 cells, 21,726 calls, 153 M tokens, 1,306,823 units, 580 h; 857 USD (125 + 228 for the main matrices) | `h27_compute_totals.json`; sum of `h27_analyses.json` `usd` over H27_* = 857.38 | Match |
| 14 | 87% of closures in the intent space, 12% after polish, 39% of EDITs accepted, 0.6% fallback, 80% on AnalogGym | `h27_analyses.json` `closure_route_*` (94/108, 13/108, 34/88, 1/177, 36/45) | Match |
| 15 | Sandbox re-run: 253 cells, 227 diverged, 17 gained, 16 lost | `sandbox_secondary.json` (sums match) | Numbers match |
| 15a | Section 5.1: "cells whose programs the frozen word filter had rejected or repaired" | `scripts/sandbox_secondary.py` docstring: fixed-topology candidates are "every cell with a program-repair call ... or a fallback ... a superset of the affected cells" | **Mismatch** in wording |
| 16 | Mismatch yields 69.3 / 75.9 / 73.4; paired gaps within 3 points | `h27_fix_mc_yield.json` | Match |
| 16a | "Latches reach a mean yield of 8.3% for every row" | Per-row latch means 7.7, 7.7, 9.0, 9.3 and 7.7%; 8.3% is the pooled mean (`c27_numbers.py` l. 411) | **Mismatch** |
| 17 | Median units to close: 112 against 86 | Raw cells: 112.0 and 85.5 | Match |
| 18 | Per-family claims (trails on op-amp, TIA, LDO, reference, VCO and Schmitt; end to end leads only on op-amps) | `h27_fix_summary.md` and `h27_e2e_summary.md` family tables | Match |
| 19 | Croissant lists 10 files with SHA-256 digests | Recomputed: all 10 match | Match. No dataset `url`; "Manual Human Curation" conflicts with the datasheet |
| 20 | Appendix D commands | PDF renders `--baseline-pvtfixed3` and `--sandbox-checkast`; the runner expects `--baseline-pvt fixed3` | **Mismatch** in the rendered command |

## 7. Checklist audit

| Item | Answer | Assessment |
|---|---|---|
| 1 Claims | Yes | Mostly supported. Four claims in the abstract and introduction need edits: "existing benchmarks check the typical condition only" conflicts with Section 2; "hidden reference" conflicts with the end-to-end files; "matches the five-corner set" reads non-significance as equivalence; "for every method tested" fails in the end-to-end view. The abstract does not carry the justification's "exploratory, two seeds" label. |
| 2 Limitations | Yes | Supported |
| 3 Theory | N/A | Correct |
| 4 Reproducibility | Yes | Supported in substance. The PDF prints wrong flags (W3), and the tracker it cites is stale |
| 5 Open access | Yes | **Not supported by the current repository state**: no URL, no root `LICENSE`, archive upload pending (`AUTO_REVIEW.md`). Answer Yes only once the archive is hosted |
| 6 Settings | Yes | Supported |
| 7 Significance | Yes | Supported. The Table 3 caption misstates the Holm family |
| 8 Compute | Yes | The numbers match. The AnalogGym wall-hours and the protocol-study cells (H27_NAT*: 1,190 cells) are not totalled; the latter exclusion is acknowledged |
| 9 Ethics | Yes | Fine |
| 10 Impacts | Yes | Fine. "Open evaluation" is not actually named in Appendix I |
| 11 Safeguards | N/A | Fine |
| 12 Licences | Yes | Supported. Vendored licence files are present |
| 13 New assets | Yes | **Partly**: the Croissant record has no URL, its curation field contradicts the datasheet, certificates and manifest are missing, and the dev12 split is undocumented |
| 14-15 Human subjects | N/A | Correct |
| 16 LLM usage | Yes | Supported, and candid |

## 8. Overclaims

1. Abstract S1, "existing benchmarks check the typical condition only, use idealized device models or do not show
   that their targets are reachable". Section 2 describes a SKY130 bench whose tasks mostly declare PVT checks, and
   AnalogPortBench, whose references are checked at five corners.
2. Abstract S2, "a hidden reference design". It is present in `heldout_tasks.jsonl`.
3. Abstract S4, Introduction and Conclusion, "matches the industrial five-corner set" / "matching the best static
   corner set". This is non-significance on two seeds (W1).
4. Abstract S4, "for every method tested". This fails in the end-to-end view (W1).
5. "The corner protocol changes which method leads". The leaders under each protocol are not separated, and one of
   nine rows changes significantly.
6. "The rankings correlate (Spearman 0.64)". p = 0.047, driven by the zero-call rows, and computed with a post hoc
   variant of the reference agent.
7. Introduction bullet, "A pre-specified study ... and a study of five corner protocols". The corner study is
   exploratory.
8. Section 5.3, "which demonstrates that the search mechanism decides what the units buy". A random-search floor
   shows that units alone are not enough. It does not show that the mechanism "decides".
9. Section 5.5, "programs determine where closures happen". This is descriptive: closures end where the search runs.
10. Section 5.3, "a larger backbone raises closure". One seed; AnaFlow-style is non-monotone; and in the end-to-end
    view the effect is the gap closing, not a ranking.

## 9. Text that reads machine-written

- **Formula openings and closings.** All six result subsections open "This analysis/comparison ..." and close with
  "**What this shows.**". The template is useful once, but six times it reads generated. Keep the purpose sentence
  and vary its form, or vary the closings.
- **Repeated negations.** "Closure does not follow the number of model calls" (abstract), "Model calls do not order
  the rows" (Section 1), "Closure does not track model calls" (Section 5.3 title), "The number of calls does not
  order the rows" (Section 5.3), "Units do not track closure" (Section 5.1). That is five near-identical negations
  for one finding.
- **"X, yet Y" five times.** "yet existing benchmarks", "yet it reorders the rows", "yet random order ...", "yet the
  best row closes", "yet the task-level test does not separate".
- **Stock phrases.** "The suite is neither saturated nor solved by chance"; "Early exit and the lazily grown active
  set carry the exchange"; "without knowing which conditions bind"; "the bottom of the ranking transfers and the
  leader does not" (a chiasmus); "Analog circuit design has become a test bed for language-model agents";
  "Language-model agents are now asked to ...".
- **Dense sentences.** Several sentences stack four to six numbers in nested clauses. The worst is Section 5.4,
  "The rows without model calls lose the most, ..., when SPECTRA runs with the syntax-tree check; it then closes
  ...". There the condition attaches to the wrong subject.
- **What is fine.** I found no em-dash chains and almost no hedging boilerplate. "X, not Y" appears twice in the main
  body, which is within the authors' own rule.

## 10. Structure check

| Requirement | Status |
|---|---|
| Title "NAME: title" | Yes: "SPECTRA-Bench: Certified Held-Out SKY130 Tasks and a Budgeted Harness for PVT-Robust Analog Sizing" |
| Abstract is 6 sentences | Yes: 6 sentences of 44, 41, 37, 44, 34 and 26 words (226 in all). S5 joins two findings with "and" |
| Each experiment opens with its purpose | Yes, 6 of 6 (Sections 5.1-5.6) |
| Conclusion is 4-6 sentences | Yes: 5 sentences |
| Main body fits 9 pages | Yes: Section 6 ends on page 9 and references start on page 10. The log has no overfull boxes and no "??" |

## 11. Concrete text edits (old phrase, then replacement)

Each line quotes the LaTeX source exactly.

1. `abstract.tex`
   - Old: `yet existing benchmarks check the typical condition only, use idealized device models or do not show that their targets are reachable`
   - New: `yet most existing benchmarks check the typical condition only, use idealized device models or do not show that their targets are reachable on a full corner grid`
2. `abstract.tex`
   - Old: `each task with a hidden reference design that meets every target`
   - New: `each task with a reference design, never shown to a method, that meets every target`
3. `abstract.tex`
   - Old: `The corner protocol changes which method leads on robust tasks: a shared lazy corner exchange matches the industrial five-corner set and beats TT-gated and full-grid checking for every method tested`
   - New: `In an exploratory two-seed study the corner protocol changes which method leads on robust tasks: a shared lazy corner exchange is not separated from the industrial five-corner set and beats TT-gated and full-grid checking for every fixed-topology method tested`
4. `abstract.tex`
   - Old: `on an AnalogGym-derived suite the leader changes although the rankings correlate (Spearman \SuiteSpearman{})`
   - New: `on an AnalogGym-derived suite the leader changes and the rankings agree mainly at the bottom (Spearman \SuiteSpearman{}, $p=0.047$)`
5. `intro.tex`
   - Old: `and a study of five corner protocols.`
   - New: `and an exploratory study of five corner protocols.`
6. `intro.tex`
   - Old: `the shared lazy exchange matches the best static corner set and beats TT-gated and full-grid checking for every row tested`
   - New: `the shared lazy exchange is not separated from the best static corner set and beats TT-gated and full-grid checking for every fixed-topology row tested`
7. `results.tex`, Table 3 caption
   - Old: `(Holm over the nine external rows; \sys within its arm family)`
   - New: `(Holm over all ten rows, \sys included; within its own arm family \sys has $p_\mathrm{Holm}=0.018$, Table~\ref{tab:app-pvt})`
8. `results.tex`
   - Old: `For the three rows run under every static protocol, TT-gated verification is worse than the exchange`
   - New: `For the three rows run under both Addendum~E protocols, TT-gated verification is worse than the exchange`
9. `results.tex`
   - Old: `The exchange thus matches the best static set without knowing which conditions bind.`
   - New: `The exchange is thus not separated from the best static set, which was chosen after the failing conditions were known; two seeds cannot show that the two are equivalent.`
10. `results.tex`
    - Old: `Early exit and the lazily grown active set carry the exchange; the arms do not separate the two.`
    - New: `The forecast and the guard band add nothing measurable; these arms do not separate early exit from the lazily grown active set.`
11. `results.tex`
    - Old: `which demonstrates that the search mechanism decides what the units buy`
    - New: `so the units alone do not produce closure`
12. `results.tex`
    - Old: `\textbf{What this shows.} The number of calls does not order the rows.`
    - New: `\textbf{What this shows.} Rows with similar call counts differ widely in closure, and rows with very different counts tie.`
13. `results.tex`
    - Old: `The rows without model calls lose the most, CMA-ES from \FixCmaesClosure{} to \GymCmaesClosure{}, ATLAS-style from \FixAtlasClosure{} to \GymAtlasClosure{} and TPE from \FixTpeClosure{} to \GymTpeClosure{}, when \sys runs with the syntax-tree check; it then closes`
    - New: `The rows without model calls lose the most: CMA-ES falls from \FixCmaesClosure{} to \GymCmaesClosure{}, ATLAS-style from \FixAtlasClosure{} to \GymAtlasClosure{} and TPE from \FixTpeClosure{} to \GymTpeClosure{}. With the syntax-tree check \sys closes`
14. `results.tex`
    - Old: `The two rankings correlate (Spearman \SuiteSpearman{}, Kendall \SuiteKendall{} over the ten rows)`
    - New: `The two rankings correlate weakly (Spearman \SuiteSpearman{}, $p=0.047$; Kendall \SuiteKendall{}, $p=0.07$; over the seven model-based rows Spearman is 0.21)`
15. `results.tex`
    - Old: `yet the task-level test does not separate them from the next four.`
    - New: `and of their twelve pairs with the next four rows the task-level test separates only ADO-LLM-style from AutoSizer-style.`
16. `results.tex`
    - Old: `end to end the counts are \EteClosedByNone{} and \EteClosedByAll{}.`
    - New: `end to end, over the four compared rows (\sys-min excluded), the counts are \EteClosedByNone{} and \EteClosedByAll{}.`
17. `results.tex`
    - Old: `The suite is neither saturated nor solved by chance.`
    - New: `No row saturates the suite, and random search closes few of its tasks.`
18. `results.tex`
    - Old: `TT success exceeds closure for every row (\FixSpectraTtsuccess{} against \FixSpectraClosure{} for \sys), so typical-condition scoring overstates all of them.`
    - New: `Scoring robust tasks at TT alone would credit \sys with \FixSpectraTtsuccess{} instead of \FixSpectraClosure{}.`
19. `results.tex`
    - Old: `Re-running with a syntax-tree sandbox check the \SbxCells{} held-out cells whose programs the frozen word filter had rejected or repaired`
    - New: `Re-running with a syntax-tree sandbox check the \SbxCells{} held-out cells that logged a sandbox rejection, a program repair or a raw fallback (a superset of the cells the frozen word filter affected)`
20. `results.tex`
    - Old: `programs determine where closures happen, as \SpectraClosedIntentPct{} of its closed cells end inside the intent space, and leave a readable record of each design.`
    - New: `\SpectraClosedIntentPct{} of its closed cells end inside the intent space, and each program leaves a readable record of its design.`
21. `conclusion.tex`
    - Old: `with the shared exchange matching the best static corner set and beating gated and exhaustive checking`
    - New: `with the shared exchange not separated from the best static corner set and ahead of gated and exhaustive checking (exploratory; two seeds for external rows)`
22. `benchmark.tex`
    - Old: `with its own budget rather than a row's \BudgetSims{} units`
    - New: `with its own budget (143 to 612 TT evaluations per nominal certificate and about 300 more condition units per robust one, against a row's \BudgetSims{} units)`
23. `benchmark.tex`
    - Old: `explored with random-scalarization CMA-ES~\cite{hansen2016cma} (\NExploreEvals{} SPICE evaluations).`
    - New: `explored with random-scalarization CMA-ES~\cite{hansen2016cma} (\NExploreEvals{} SPICE evaluations), so the native targets, like the AnalogGym-derived ones, reflect what CMA-ES reached.`
24. `appendix_datasheet.tex`
    - Old: `Some specification texts keep generator artefacts, such as a polarity check rendered as a numeric target and the nominal supply named next to the supply range.`
    - New: `Generator artefacts remain in the specification texts: 20 of the 59 held-out tasks render a pass/fail check as a numeric target ``of at least 1'', and all 35 robust tasks name VDD = 1.8 V next to the 1.62--1.98 V supply range.`
25. `appendix.tex`
    - Old: `Latches reach a mean yield of \McLatchYield{} for every row`
    - New: `Latches reach a mean yield of 8 to 9\% for every row (\McLatchYield{} pooled)`
26. `appendix_profiles.tex`
    - Old: `The StrongARM latches have a mean yield of \McLatchYield{} for every row`
    - New: `The StrongARM latches have a mean yield of 8 to 9\% for every row (\McLatchYield{} pooled)`
27. `appendix_profiles.tex`
    - Old: `and the nominal supply fails least at every temperature`
    - New: `and, averaged over process corners, the nominal supply fails least at every temperature`
28. `appendix_repro.tex`
    - Replace each `\path{--baseline-pvt fixed3}` with `\texttt{-{}-baseline-pvt fixed3}`.
    - Do the same for `fullgrid`, `classic5`, `ttgate` and `\path{--sandbox-check ast}`.
29. `harness.tex`, if Addendum F stays in the plan
    - Old: `has dated Addenda A--E and was not deposited with a third party`
    - New: `has dated Addenda A--F and was not deposited with a third party`
30. `intro.tex`, optional
    - Old: `Analog circuit design has become a test bed for language-model agents.`
    - New: `Language-model agents are increasingly evaluated on analog circuit design.`

## 12. What would move the score

- **To 6, with text changes and one upload:**
  - Edits 1-21.
  - A hosted anonymized archive with its URL in the PDF.
  - A root `LICENSE`.
  - A Croissant record with a `url`, and certificates and manifest added.
  - Certificates moved out of the end-to-end task files.
  - A printed minimum detectable difference.
  - Rows named by mechanism.
  - The concurrent-submission overlap resolved.
- **To 7:**
  - Addendum F run on SPECTRA and on two external rows with three seeds.
  - A designer plausibility rating of the 59 specifications.
  - The six control tasks released as an infeasible-control split.
  - A small set of tasks on topologies not used in development.
