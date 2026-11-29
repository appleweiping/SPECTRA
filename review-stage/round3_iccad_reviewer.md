# Round 3 review: ICCAD 2027 program-committee simulation

Paper: "SPECTRA: Budgeted PVT Closure for Analog Circuit Sizing with Design-Intent Programs and Lazy Corner Exchange" (anonymous).
Reviewed artefacts: `scratchpad/r3/iccad2027_out/main.pdf` (25 pp., read with `pdftotext -layout` and rendered pages 1-8),
`paper/iccad2027/sections/*.tex`, `paper/shared/c27_numbers.tex`, `scripts/c27_numbers.py`, `scripts/aggregate_c27.py`,
`results/*.json`, `results/raw/H27_*`, `refine-logs/PREREGISTRATION.md`. No file other than this one was edited; no git command and no experiment was run.
Raw-cell recomputations below were read-only Python over `results/raw/`.

## Summary

SPECTRA is a training-free LLM sizing agent for SKY130. The model writes a gm/Id "design-intent program" whose few parameters a TPE/CMA-ES
search fits through lookup tables, with a four-channel diagnosis and a three-level repair loop. Robust tasks (45 PVT conditions) are handled by
"lazy corner exchange": search on an active set that starts at TT and grows by conditions that a verified candidate fails, with
verification in batches of 4 that stop at the first failure. On 35 robust held-out tasks, exchange closes 51.4% of SPECTRA's runs, against 41.0% for
a static five-corner set, 23.8% for TT-gated full verification, 25.7% for a fixed three-corner set and 12.4% for the full grid. Against nine
re-implemented baselines on the fixed topology, SPECTRA ties the two strongest (61.0% vs 63.3% and 60.5%). End to end, it loses to a direct netlist
generator (37.9% vs 50.8%, p_H = 0.015). No component ablation is significant.

## 1. Score and confidence

**Score: 4/10 (weak reject).** **Confidence: 4/5.**

The evaluation is unusually careful and honest, and every number I traced is reproduced by the result files. The contribution that survives is
thin, though. The parts that work (a lazily grown active set plus an early-exit check) are the classical exchange/cutting-plane scheme plus
PPAAS-style early exit. The new parts (risk-ordered forecast, guard band, programs, diagnosis, repair) have no measurable effect. The headline
comparison against the five-corner and TT-gated protocols was added after the final aggregation, and its significance depends on a post hoc
Holm family.

## 2. Strengths

1. **Transparent, reproducible evaluation.** The protocol was written before the suite was generated, and changes are dated addenda. The held-out
   suite was generated after the method freeze. The paper reports paired per-task Wilcoxon tests with Holm correction, template-bootstrap intervals and
   a template-level sign-flip test. Every number comes from `c27_numbers.tex`, which is generated from result JSON. Each cell keeps an evidence
   record. All 15 numbers I spot-checked match (Section 5).
2. **Negative results are reported plainly.** These include the end-to-end loss, the fixed-topology tie, the non-significant ablations, the
   AnalogGym deficit, the absent mismatch advantage, the miscalibrated designer prior, and frozen-filter numbers shown next to re-run ones. Few
   LLM-for-EDA submissions do this.
3. **Corner exchange is simple, works with any searcher and is analysed.** Proposition 3.1 (cost of a rejection under an order) and the failure
   profile (590 TT-pass/PVT-fail designs, median 20 of 44 conditions failing) explain together why the order hardly matters on this suite. The
   "Regime of validity" paragraph states when the method should and should not help.
4. **Exchange beats TT-gated and full-grid checking across fixed-topology searchers.** TT-gated is worse for all four rows tested (p_H <= 0.027).
   The full grid is worse for all three rows tested (p_H <= 1.2e-4).
5. **Broad, budget-matched baseline set.** It has nine fixed-topology rows, three end-to-end rows and a random-search floor. All rows share the
   backbone, the budget, the verifier and the circuit context, and the remaining asymmetries are disclosed.
6. **A useful benchmark artefact.** The 45-condition certificates are re-simulated, the release has a datasheet and Croissant metadata, and the
   construction biases are stated.

## 3. Weaknesses that would sink it (ranked)

**W1. The headline result was added after the analysis, and its significance depends on how the test family is defined.**
The abstract, introduction and conclusion lead with "51.4% vs 41.0% for the industrial five-corner set (p_H = 0.031)" and the TT-gated arm. Both
arms come from Addendum E, which `PREREGISTRATION.md` dates "after the final aggregation" and attributes to "internal review (LLM reviewers)". The
main text (setup.tex) lists Addendum E but does not say that it followed the aggregation; only Appendix H does. Contribution 3 still sells "a
pre-specified evaluation ... with every endpoint reported".
- The five-corner comparison rests on 10 discordant tasks (W/T/L 8/25/2). The exact sign test gives p = 0.109.
  Source: `results/h27_fixabl_pE_summary.json`; I recomputed the Wilcoxon p from raw cells with the repository's own
  `wilcoxon_signed_rank` and got 0.03125.
- p_H = 0.031 comes from a new four-arm Holm family {fixed3, classic5, ttgate, fullgrid}, and two of those arms were already tested in the
  pre-registered five-arm corner family (Table 8). If the two new arms join that family (seven arms), Holm gives
  p_H = 4 x 0.03125 = **0.125** for the five-corner comparison. The same fixed3 cells already carry two p values (8.9e-4 in Table 1, 0.002 in Table 8).
- For the other searchers the five-corner set is within noise of exchange on two seeds (p_H >= 0.594). It is numerically better for ADO-LLM-style
  (52.9% vs 47.1%). "Exchange beats the best static protocol" therefore holds for SPECTRA only, on three seeds, and only after the change of family.

**W2. The pre-specified endpoints fail, and the method-specific components show no measurable value.**
- Fixed-topology superiority holds for 3 of 9 rows (AnalogCoder-, ATLAS-style, TPE), and the end-to-end endpoint is lost (p_H = 0.015 against
  the generator).
- Every fixed-topology ablation is non-significant. Removing knowledge cards raises closure (62.1% vs 61.0%). End to end, every ablation arm closes
  more than the full method, and disabling `lut.size` gives 50.8% vs 32.2%.
- A one-call adaptive Gaussian search ("GLOVA-style", with GLOVA's RL policy removed) ties SPECTRA on closure (60.5% vs 61.0%) and on PVT closure
  (52.4% vs 51.4%), with a lower returned violation (0.208 vs 0.304).
- Problems (2) and (3) of the introduction (an unstructured action space and opaque feedback) motivate modules whose removal changes nothing.
- The new parts of corner exchange (forecast order and guard band) also do nothing measurable. What remains is the Blankenship-Falk exchange plus
  early exit, which PPAAS already uses. For ICCAD this is a small algorithmic delta, wrapped in a large agent that the data do not support.

**W3. The data do not identify which part of exchange produces the gain, and the claim that order has no effect is stronger than the data.**
- The abstract says "what pays is early exit and promoting failed conditions into the search rather than ordering them". But the arms confound three
  factors: lazy TT start, early exit and promotion.
  - The five-corner arm drops the lazy start and promotion.
  - The TT-gated arm drops early exit and promotion.
  - No arm keeps TT-only search with early exit and drops only promotion.
  The paper concedes this ("which no arm removes alone") and still attributes the gain to both factors.
- Random verification order loses **7.6 points, 95% interval [-0.0, +16.2]** (`h27_fixabl_p3_summary.json`). That is close to the 10.5-point
  five-corner gap that the paper calls significant. The text nevertheless says "finds no effect of the verification order" (intro) and "add nothing
  measurable" (conclusion).
- The order also decides *which* failing conditions are found and promoted. Proposition 3.1 models only the cost of a rejection, not the quality
  of what gets promoted.
- The natural classical comparator is missing on the fixed topology: worst-case-corner iteration, where the search runs on the incumbent's current
  worst k conditions, re-swept after convergence (Antreich/Graeb, Fast-PVT style). It exists only as the seed-0 end-to-end "v1 adaptive" ablation.

**W4. The scarce-budget premise is not tested where it matters, and one counter-example sits in the paper.**
- Every unit is a short pre-layout ngspice run, and a SPECTRA cell takes 4.6 min of wall time. The settings that motivate a hard condition budget
  (post-layout, long transients, Monte Carlo per corner) are not tested. All results come from one budget point (300 units), one PDK, one simulator
  and global corners only.
- End to end, the AnalogCoder-style generator verifies every TT-passing netlist on the full grid with no exchange. It reaches 53.3% PVT closure
  against SPECTRA's 37.1% with exchange, using a third of the units (107 vs 328). This contradicts the unqualified "for every searcher tested".
- "Industrial five-corner set" has no citation. In industry, "five corners" usually means TT/FF/SS/FS/SF. This set leaves out the skewed corners,
  which are the 2nd and 3rd most frequent failures (fs/125/1.98 in 72% and sf/125/1.98 in 68% of failing designs).

**W5. The tasks and baselines do not support "generalization" or "nine frameworks".**
- **Tasks.** The held-out tasks are new targets on 27 of the 28 development templates. Every target is reachable in the raw box by construction.
  13 of 59 tasks are flagged, and 3 of the 5 op-amp-application tasks ask for gains of 0.001-0.03 V/V. No designer reviewed the tasks.
- **Baselines.** The baselines are untuned author re-implementations, while SPECTRA was tuned on development tasks from the same templates.
  "GLOVA-style" without its RL policy is not GLOVA, and three of the nine rows make no model calls. Learned PVT sizers (PVTSizing, PPAAS,
  RobustAnalog) are excluded.
- **AnalogGym.** The main AnalogGym number uses a sandbox fix made after the freeze. With the frozen method SPECTRA closes 33.3%, and three rows are
  significantly ahead of it. The targets were relaxed on 24 of the 31 tasks to match a CMA-ES certificate.

## 4. Minor issues

1. **USD wording.** setup.tex says "857 USD for all held-out matrices". The 857 USD is the sum over nine experiments in
   `h27_analyses.json["usd"]` (857.38). It excludes H27_NATCLASSIC (9.90 USD), H27_NATTTGATE (8.14 USD), H27_SBX_FT/E2E (45.90 USD) and
   AG_FIX/AG_FIX_AST (213.03 USD). Appendix E defines a narrower set, so the main-text wording is wrong.
2. **Latch yield.** "StrongARM latches yield 8.3% for every row": 8.3% is the mean pooled over 15 latch designs. Table 7 shows 8-9% per row.
3. **Family summary.** 4.3 says SPECTRA "trails the best row on op-amps, TIAs, LDOs and Schmitt triggers". It omits references (33% vs 53% for
   Artisan-style) and VCOs (67% vs 73% for ADO-LLM-style) (Table 12).
4. **Rounding.** Medians of 146.5 and 85.5 print as 146 and 86 (Python rounds half to even). Use round-half-up or print one decimal.
5. **Missing interval.** The 95% interval for random order ([-0.0, +16.2]) is not in the main text, even though the five-corner interval is.
   Report both, or neither.
6. **Proposition 3.1 regime sentence.** "Near closure, where a design fails one or two conditions, a random order needs about (n+1)/2 simulations"
   holds for one failing condition. For two it is (n+1)/3.
7. **Proposition 3.2.** It is textbook, and its assumptions (uncapped A, lambda = 0, exact inner solver) do not hold for the deployed loop. Move it
   to the appendix and use the space for the missing promotion-only arm or the worst-case-iteration arm.
8. **Notation.** V is defined on netlists (Eq. 3) and then applied to theta. V_{{c}} and V_c are used for the same thing.
9. **Figure 2.** It is a trimmed two-panel PDF (`trim=0 0 250 0,clip`), so the clipped right panel stays in the text layer: pdftotext mixes its
   "LLM calls" tick labels into the Section 4.3 text. Export a single-panel figure. The left column of p. 7 also has a large blank gap under the
   figure.
10. **Figure 1.** The inner text (program, gm/Id plot axes, netlist) cannot be read at print size.
11. **Table 3.** The two sub-tables have different widths. "Viol." mixes TT violation (nominal tasks) and grid violation (robust tasks); say so in
    the caption.
12. **Introduction claims.**
    - "the usual heuristic ... rank[s] low supply riskiest" has no citation.
    - The Razavi/Allen textbook citations do not support "still sized largely by hand" as a statement about current practice.
    - "report predictive device models" is unclear; it presumably means PTM.
13. **Fixed-three arm.** The introduction puts the 25.7% of the handicapped fixed-three arm next to the fair arms ("about half as many") without
    naming the handicap.
14. **Related work.** "In all of them the optimizer moves the template's raw variables independently" is too broad: AutoSizer reshapes the search
    space.
15. **Submission build.** The submitted PDF is 25 pages because `\withappendixtrue` is set. For a page-limited submission, build with
    `\withappendixfalse`. The main text points to "Appendix H" for core evidence (Table 8, the order and guard-band arms), and that table is lost
    if the appendix becomes supplementary material.
16. **Small sample.** "Rank correlation of 0.64 across rows" is computed over n = 10 rows and has no interval.
17. **Backbone study.** It uses seed 0 and three rows, yet supports "the comparison does not hinge on the backbone". End to end, the ranking
    changes with Opus (tie at 72.9%).

## 5. Number spot-checks (paper -> `c27_numbers.tex` -> result file -> raw recomputation)

| # | Paper text | Macro (value) | Source | Recomputed | Status |
|---|---|---|---|---|---|
| 1 | Exchange PVT closure 51.4% (abstract, Table 1) | `\PvtAblESpectraPvtsuccess` 51.4% | `h27_fixabl_pE_summary.json` rows.spectra.pvt_success 0.5143 | 54/105 robust cells in `raw/H27_FIX/spectra@...` | match |
| 2 | Five-corner 41.0%, p_H = 0.031 | `\PvtAblEPvtClassicPvtsuccess` 41.0%, `\PvtAblEPvtClassicP` 0.031 | same file: 0.4095; holm_p 0.03125 (family of 4) | exact Wilcoxon from raw cells (`aggregate_c27.wilcoxon_signed_rank`) 0.03125 | match (family caveat, W1) |
| 3 | Exchange minus five-corner +10.5 [+3.6, +17.9] | `\PvtAblEPvtClassicDiff/DiffCI` | mean_task_diff 0.1048, diff_ci [0.036, 0.1789] | - | match |
| 4 | TT-gated 23.8%, p_H = 4.1e-04 | `\PvtAblEPvtTTGatePvtsuccess`, `\PvtAblEPvtTTGateP` | 0.2381; holm_p 4.12e-4 | raw Wilcoxon 1.37e-4 x 3 | match |
| 5 | Verification 199 units (TT-gated) vs 32 (exchange) | `\VerUnitsPvtArmPvtTTGate` 199, `\VerUnitsFixSpectra` 32 | `h27_analyses.json` failures_and_verification: 199.05, 32.06 | - | match |
| 6 | 590 failing designs, median 20 of 44, ff/125 C/1.98 V in 77% | `\NFailDesigns`, `\MedianFailingConds`, `\TopFailCondPct` | `h27_extra_numbers.json`; `h27_analyses.json` failing_conditions_fix (456/590) | recomputed from `verify.pvt_fail_conds` over 10 rows: 590, 20, 0.773 | match |
| 7 | Fixed topology closure 61.0 / 63.3 / 60.5; TT 89.8; PVT 51.4 / 50.5 / 52.4 | `\FixSpectraClosure` etc. | `h27_fix_summary.json` | raw: 0.6102 / 0.6328 / 0.6045; PVT 0.5143 / 0.5048 / 0.5238 | match |
| 8 | ADO-LLM diff -2.3 [-11.9, +8.3]; median units to close 112 vs 86 | `\FixAdoLlmDiff/CI`, `\FixSpectraSimsSucc`, `\FixAdoLlmSimsSucc` | -0.0226 [-0.1187, 0.0833]; 112.0, 85.5 | - | match (85.5 printed 86, half-even) |
| 9 | End to end 37.9 vs 50.8, -13.0 [-23.3, -2.1], p_H = 0.015 | `\EteSpectraClosure`, `\EteDirectClosure`, `\EteDirectDiff/CI`, `\EteDirectP` | `h27_e2e_summary.json`: 0.379, 0.508, -0.130 [-0.233, -0.021], holm 0.015 | - | match |
| 10 | GLOVA-style 20.0% -> 52.9% (p_H 1.5e-4); external mean 28.1% -> 34.8% | `\ProtoGlova*`, `\ProtoExtMean*` | `protocol_study.json` | means recomputed: 28.1 / 34.8 | match |
| 11 | Random order 43.8% (p_H = 0.551) | `\PvtAblThreeRandOrderPvtsuccess`, `\PvtAblThreeRandOrderP` | `h27_fixabl_p3_summary.json`: 0.438, holm 0.551, diff +0.076 [-0.000, +0.162] | raw Wilcoxon 0.1836 | match (interval not reported in text) |
| 12 | 87% intent, 12% after polish, 39% Edits accepted, 0.6% raw fallback | `\SpectraClosedIntentPct` etc. | `h27_analyses.json` closure_route_fix: 94/108, 13/108, 34/88, 1/177 | - | match |
| 13 | Mismatch yield 69.3 / 75.9 / 73.4; paired 67.8 vs 69.1; latch 8.3% | `\Mc*` | `h27_fix_mc_yield.json` | recomputed paired means 0.6775 / 0.6908; latch pooled 0.0827 | match ("for every row" wording: per row 8-9%) |
| 14 | First failure 3.5 (prior) / 3.8 (random); 2.7 vs 3.3 after 4 conditions | `\CxPriorFirstFail` etc. | `corner_forecast_eval_h27.json`: 3.525 / 3.823 / 2.654 / 3.295 | - | match |
| 15 | "857 USD for all held-out matrices" | `\UsdHeldOut` 857 | `h27_analyses.json` usd, 9 experiments, 857.38 | raw cost_usd: NATCLASSIC 9.90, NATTTGATE 8.14, SBX 45.90 not included | **wording mismatch** |

**Mismatches.** Numerically, none: every macro equals its source JSON, and the raw recomputations agree. There are three wording-level
discrepancies: the USD scope (#15), "8.3% for every row" (#13), and medians rounded half-to-even (#8, Table 1's 146.5 printed as 146). There is
also one inference-level issue: the five-corner p_H = 0.031 holds only in the post hoc four-arm family. With the seven-arm corner family it
becomes 0.125.

## 6. Overclaims

| Location | Sentence | Why it says more than the tests support |
|---|---|---|
| Abstract, sentence 6 | "what pays is early exit and promoting failed conditions into the search rather than ordering them" | Early exit and promotion are never separated (W3). Random order costs 7.6 points [-0.0, +16.2]. |
| Abstract, conclusion | "beats TT-gated and full-grid checking for every searcher tested" | TT-gated was tested on 4 rows over 2 seeds, full grid on 3 rows. The end-to-end generator with TT-gated full verification reaches higher PVT closure than SPECTRA (53.3% vs 37.1%). |
| Abstract | "exchange closes 51.4% ... against 41.0% with the industrial five-corner set" | Post hoc (Addendum E), SPECTRA only. Significant only in a post hoc Holm family. "Industrial" has no citation. |
| Intro | "finds no effect of the verification order" | Not significant, but the point estimate is 7.6 points and the interval reaches +16.2. |
| Intro | "matches the five-corner set without knowing which conditions bind" | For ADO-LLM-style the five-corner set is 5.8 points higher. "Within noise on two seeds" is accurate. |
| Intro, contribution 3 | "A pre-specified evaluation ... with every endpoint reported" | The comparisons the paper leads with were added after the final aggregation. |
| §3.7 | "§4.2 credits early exit and the lazily grown active set; the order and the guard band contribute little" | Same identification problem as above. |
| §3.7 | "solve it with the exchange scheme" | A capped, evicting, budget-limited heuristic that "departs from its assumptions". |
| §4.2 | "We therefore attribute the gain to promoting failed conditions into the search and to early exit ... the order and the guard band have no measurable effect" | Same as above. |
| §4.2 summary | "owes its gain to promotion and early exit" | Same as above. |
| §4.3 | "what programs give is where closures happen" | That closures end in intent space follows from the design: search starts there and polish runs only after a stall. It is not a benefit. |
| §4.4 | "the program layer costs closure at this budget" | Seed 0 only. p_H = 0.064 for the largest arm, the others n.s. |
| §4.5 | "Each module thus adds a small, insignificant amount" | Removing knowledge cards *raises* closure, and the backbone paragraph does not test modules. |
| §4.5 | "the comparison does not hinge on the backbone" | One seed, two comparison rows, and the end-to-end ranking changes with Opus. |
| Conclusion | "order and guard band add nothing measurable because failing designs fail many conditions" | The causal "because" is not tested. The order also selects which conditions are promoted. |
| Intro | "the usual heuristic ... rank low supply riskiest" | No source. |

## 7. Text that reads machine-written

- **Formulaic closing sentence in every experiment subsection:**
  - "This experiment shows that ..." (4.2)
  - "The fixed-topology comparison places SPECTRA in a top group ..." (4.3)
  - "When the agent must also generate the topology, ..." (4.4)
  - "Each module thus adds ..." (4.5)
  - "Beyond its own templates SPECTRA ..." (4.6)
- **Repeated stock phrases:**
  - "not separated" (5x)
  - "for every searcher tested" / "for every row tested" (5x)
  - "without knowing which conditions bind" / "no advance knowledge of the binding corners" (4x)
  - "top group ... that the tests do not separate" (3x)
  - "within noise" (2x)
- **Cleft constructions:**
  - "what pays is ..."
  - "what programs give is where closures happen"
  - "What is new is ..."
- **Stock run-in headings and lead-ins:**
  - "Where the cost sits."
  - "Which part matters."
  - "Regime of validity."
  - "Cost and route to closure."
  - "The failure profile explains why."
- **Chained clauses:**
  - 78 semicolons in the main body.
  - Mean sentence length about 30 words: abstract 35, conclusion 39.
  - Sentences up to 60-76 words: the setup "Baselines." sentence, the five-corner definition in 4.2, and conclusion sentence 2.
- **Opener cliché:** "connect every system-on-chip to the physical world".
- **Contrast constructions:**
  - "X, not Y": "new targets ..., not new topologies", "a convenience check without security guarantees".
  - "rather than ordering them".
  - These are fewer than in round 2; keep the informative ones.
- **Em dashes:** none in the source (checked), which is good.

## 8. Structure check

| Item | Result |
|---|---|
| Title "NAME: title" | Pass: "SPECTRA: Budgeted PVT Closure for Analog Circuit Sizing with Design-Intent Programs and Lazy Corner Exchange". |
| Abstract = 6 sentences | Pass (6). Sentences 5 and 6 are overloaded: two claims joined by a semicolon or colon. |
| Introduction covers context, challenges, prior work, method and contributions, results | Pass: para. 1 context; para. 2 three problems; para. 3 prior work; para. 4 method and three contribution bullets; para. 5 results. |
| Each experiment opens with its purpose | Pass: 4.2 "This experiment measures ..."; 4.3 "This comparison tests the first pre-specified endpoint ..."; 4.4 "This experiment tests the second ..."; 4.5 "The ablations measure ... the backbone study tests ..."; 4.6 "Third-party topologies test whether ...". 4.1 is setup. |
| Conclusion 4-6 sentences | Pass (5). |

## 9. Page limit (ACM sigconf, references excluded)

- **Pass.** The body runs from p. 1 to p. 8. The conclusion ends in the right column of p. 8 (line ~927), and the references start on p. 9.
- About 10 lines of slack remain on p. 8.
- The built PDF is 25 pages because `\withappendixtrue` is set (appendices on pp. 10-25). For submission, build with `\withappendixfalse` and
  check the venue's rule on appendices after the references.
- No `??` or `[pending` placeholders were found in the PDF text.
- `main.log` contains only the acmart "ACM reference format is mandatory" warning and one float-only page, which is in the appendix.

## 10. Concrete text edits (exact old phrase -> replacement)

1. **abstract.tex**
   - Old: "For budgeted PVT closure, what pays is early exit and promoting failed conditions into the search rather than ordering them: exchange needs no advance knowledge of the binding corners and beats TT-gated and full-grid checking for every searcher tested."
   - New: "At this budget, exchange beats TT-gated and full-grid checking for every fixed-topology searcher that ran those protocols, and neither the verification order nor the guard band has a significant effect; our arms do not separate early exit from promotion."
2. **abstract.tex**
   - Old: "whose few physical variables a numerical search fits through SKY130 lookup tables"
   - New: "with a few physical variables, which a numerical search fits through SKY130 lookup tables"
3. **abstract.tex**
   - Old: "On \NHeldRobust{} robust held-out tasks, exchange closes"
   - New: "On \NHeldRobust{} robust held-out tasks, in comparisons added after the pre-specified analysis, exchange closes"
4. **All sections** (6 occurrences)
   - Old: "industrial five-corner set"
   - New: "static five-corner set" (or keep "industrial" and add a citation for this exact set)
5. **intro.tex**
   - Old: "while the usual heuristic, and our own designer prior, rank low supply riskiest"
   - New: "while our designer prior ranks low supply riskiest"
6. **intro.tex**
   - Old: "Given to other searchers, exchange beats TT-gated verification for every row tested and matches the five-corner set without knowing which conditions bind."
   - New: "Given to three other searchers on two seeds, exchange beats TT-gated verification for each of them and is within noise of the five-corner set."
7. **intro.tex**
   - Old: "with every endpoint reported."
   - New: "with every pre-specified endpoint reported; the five-corner and TT-gated comparisons were added after the final aggregation."
8. **intro.tex**
   - Old: "finds no effect of the verification order"
   - New: "finds no significant effect of the verification order (random order: 7.6 points lower, 95\% interval [-0.0, +16.2])"
9. **method.tex**
   - Old: "and solve it with the exchange scheme of Blankenship and Falk"
   - New: "and approach it with the exchange scheme of Blankenship and Falk"
10. **method.tex**
    - Old: "\S\ref{sec:cx-exp} credits early exit and the lazily grown active set; the order and the guard band contribute little."
    - New: "\S\ref{sec:cx-exp} finds that the lazily grown active set with early exit beats static protocols and that neither the order nor the guard band has a significant effect."
11. **setup.tex**
    - Old: "E: five-corner and TT-gated arms), and not deposited with a third party."
    - New: "E, written after the final aggregation: five-corner and TT-gated arms), and not deposited with a third party."
12. **setup.tex**
    - Old: "\UsdHeldOut{} USD for all held-out matrices"
    - New: "\UsdHeldOut{} USD for the main, ablation and backbone matrices and the Addenda C--D runs"
13. **experiments.tex**
    - Old: "We therefore attribute the gain to promoting failed conditions into the search and to early exit, which no arm removes alone; the order and the guard band have no measurable effect."
    - New: "The gain therefore comes from the lazily grown search set together with early exit; no arm removes either alone, so we cannot apportion it between them. Neither the order nor the guard band has a significant effect, although random order closes 7.6 points less (95\% interval [-0.0, +16.2])."
14. **experiments.tex**
    - Old: "a random order needs about $(n+1)/2$ simulations to find the failure"
    - New: "a random order needs $(n+1)/2$ simulations to find a single failing condition and $(n+1)/3$ for two"
15. **experiments.tex**
    - Old: "a static set that contains them, as the five-corner set does here, comes within noise of exchange for the external rows"
    - New: "a static set that contains them, as the five-corner set does here (93\% of the failing designs fail one of its conditions), comes within noise of exchange for the external rows"
    - Note: 550 of 590 failing designs fail at least one of the four non-TT five-corner conditions; I computed this from `verify.pvt_fail_conds`. Generate it as a macro before using it.
16. **experiments.tex**
    - Old: "This experiment shows that exchange matches or beats the best static set without knowing which conditions bind, beats gated and exhaustive checking for every searcher tested, and owes its gain to promotion and early exit; how much a searcher gains over a weak static set depends on the searcher."
    - New: "Exchange beats the five-corner set for \sys on three seeds and is within noise of it for three other searchers on two; it beats TT-gated and full-grid checking for every fixed-topology searcher that ran those protocols."
17. **experiments.tex**
    - Old: "trails the best row on op-amps, TIAs, LDOs and Schmitt triggers, where GLOVA-style leads;"
    - New: "trails the best row on op-amps, TIAs, LDOs and Schmitt triggers, where GLOVA-style leads, and on references and VCOs;"
18. **experiments.tex**
    - Old: "what programs give is where closures happen, in parameters such as inversion levels, branch currents and compensation ratios."
    - New: "most closures still end in the program's parameters (inversion levels, branch currents, compensation ratios), so the final designs can be read in design terms."
19. **experiments.tex**
    - Old: "The fixed-topology comparison places \sys in a top group of three rows that the tests do not separate, reached with few model calls and mostly inside its program."
    - New: "On the fixed topology \sys ties the two strongest baselines, one of which uses a single model call."
20. **experiments.tex**
    - Old: "When the agent must also generate the topology, the program layer costs closure at this budget with the Sonnet backbone."
    - New: "Every end-to-end ablation arm closes more than the full method on seed 0, so the program layer may cost closure at this budget; no difference is significant after correction."
21. **experiments.tex**
    - Old: "Each module thus adds a small, insignificant amount, and the comparison does not hinge on the backbone."
    - New: "On one seed, the order of these three rows does not change with the backbone."
22. **experiments.tex**
    - Old: "because StrongARM latches yield \McLatchYield{} for every row"
    - New: "because StrongARM latches yield 8--9\% for every row"
23. **conclusion.tex**
    - Old: "and it beats gated and exhaustive checking for every searcher tested"
    - New: "and it beats TT-gated and full-grid checking for every fixed-topology searcher that ran those protocols"
24. **conclusion.tex**
    - Old: "The gain comes from early exit and from promoting failed conditions into the search; order and guard band add nothing measurable because failing designs fail many conditions, so exchange should matter most"
    - New: "The gain comes from the lazily grown active set together with early exit; order and guard band have no significant effect, which fits a suite whose failing designs fail many conditions, so exchange should matter most"

## 11. What would move my score

1. **Fix the attribution.**
   - Add an arm with TT-only search and early-exit verification but no promotion; this separates promotion from early exit.
   - Add a worst-case-corner iteration arm on the fixed topology.
2. **Report the five-corner test honestly.** Give its p value inside the pre-registered corner family (or unadjusted, stated as post hoc), and run
   the five-corner arm on seed 2 for the three external rows.
3. **Test the regime the paper argues for.** Use at least one setting where a unit is expensive (post-layout or per-corner Monte Carlo), or
   sweep the budget (for example 150 / 300 / 1000 units).
4. **Reframe the paper.** Make it a corner-protocol paper with SPECTRA as one searcher among several, or show a significant benefit of programs
   or diagnosis. As it stands, the agent machinery takes most of the page budget and gets no support from the data.
