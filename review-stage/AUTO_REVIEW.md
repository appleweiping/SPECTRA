# AUTO_REVIEW.md

Reviewer: claude-fable-5-2 (fresh context, file paths only, ARIS research-review prompt).
Review family status: same-family / provisional (Claude reviewing Claude). A non-Claude verdict is still required before any "submission-ready: yes".

## Round 0 — design review before the C27 matrices (2026-11-28 22:02 UTC)
### Assessment (Summary)
- Score: 4/10
- Verdict: not ready
- Key criticisms:
  - external LLM rows receive only task text and bounds, SPECTRA receives netlist source, testbench constants, PDK sheet and cards
  - development and test tasks overlap (pilots and v1 variants on the 36 primary tasks)
  - external corner handling handicapped: no low-supply screening corner, 42-unit acceptance without early exit, robust-incumbent rank bug; genbo/amsgen without promotion on the end-to-end track
  - adapter bugs: AutoSizer reflection placeholder and unit-budget error, GLOVA incumbent never updates, ATLAS LHS on the diagonal and early stop, AnalogCoder uses 5 of 12 calls
  - corner-exchange novelty narrower than claimed (PPAAS skip-on-fail, lazy constraint generation); missing no-forecast and random-order arms; fixed3 arm misnamed
  - intent-program novelty must be positioned against self-calibrating LLM equations (2604.07387) and AnalogScout; report raw-polish provenance
  - statistics underpowered (12 robust tasks, Holm over seven rows); pre-register one primary endpoint and win rule; cluster by template
  - end-to-end attribution key mismatch (d_vio vs d_violation) makes diagnosis-guided selection dead code
### Reviewer Raw Response
<details><summary>Click to expand full reviewer response</summary>

Reading is done; here is the review.

# Review of SPECTRA (design and planned evidence)

**Score: 4/10. Ready for submission: No.**

The planned comparison cannot support C-main as designed. The external rows are handicapped in ways the protocol text denies, and the method was developed on the tasks it will be tested on. The core mechanism is sound and the fixes are mostly engineering, but they must be made before the matrices are run, not after.

I read the ten named files plus `spectra/agent/common.py`, `knowledge.py`, `docs/MAIN_COMPARISON_PROTOCOL.md` and the task id lists. I did not run anything.

## What is correct

- **Budget accounting:** every simulation in the v2 fixed-topology path goes through the locked `Ctx.evaluate`, so I found no uncharged path.
- **Oracle soundness:** `CornerExchange.verify` reports success only after all 45 conditions are simulated and pass.
- **Independent verifier:** `scripts/run_bench.py:90` re-simulates the returned netlist outside the budget for every method.
- **Statistics basics:** the task-clustered bootstrap is the right unit of analysis.
- **`spectra_nointent`:** a real removal ablation (same search and corner handling, raw LLM proposals).
- **AMSgen:** the privileged template access is disclosed.

## Critical weaknesses, ranked

**1. External rows never see the circuit.**
- `_ask_params` (`spectra/baselines/paper_sizing.py:84`) sends only the task text and bounds such as `W7=[1,400]`. The task text does not name the topology.
- SPECTRA's prompt (`spectra/agent/fixed_topology.py:61`) gets the builder source, testbench constants, PDK sheet, knowledge cards and the robustness note.
- The plan's "all methods see the same task text, PDK" and the `knowledge.py` header "given to ALL LLM methods" are false on this track.
- *Minimum fix:* give every LLM row the same netlist source, testbench constants, PDK sheet and family cards; treat the lookup table as SPECTRA's only private resource.

**2. Development and test tasks are the same.**
- All six `PILOT_V2` tasks (amp-04, filter-02, ldo-06, opamp-01, opamp-11, vco-07) are in the 36-task primary file; the kill criterion is evaluated on them.
- `docs/MAIN_COMPARISON_PROTOCOL.md:49` records v1 losing to AnaFlow on these 36 tasks (PVT 0.194 vs 0.306). It then lists hybrid, racing, union-top-k4 and family-policy variants tried until one exceeded AnaFlow. v2 follows that sequence.
- `prior_risk` (`spectra/opt/pvt.py:83`) puts ss/−40/1.62 V and sf/−40/1.62 V in the first batch of four. Those are the corners the v1 "lowv" mode targeted on these same tasks.
- *Minimum fix:* freeze v2 now and report the primary endpoint on tasks never used for any SPECTRA run (new spec draws, ideally unseen templates or families). Label the current 36 as development.

**3. Corner handling for external rows is not a fair "generic alternative".**
- Rows search on ss/125/1.8 V and ff/−40/1.8 V, with no low-supply corner, and the robustness note tells the LLM these are the worst cases.
- Each proxy pass costs 42 units (14% of budget) with no early exit; SPECTRA's rejection costs about 4.
- `_update_robust_best` (`paper_sizing.py:609`) uses a strict rank comparison. The first proxy-passing design holds rank (0, 0.0) even after it fails the grid, so no later unverified candidate can replace it.
- On the end-to-end track, `genbo` defaults to `adaptive_pvt=False` and `amsgen` never promotes corners, contradicting the proposal's "external rows receive protocol v2".
- AMSgen's regeneration prompt reads the first condition (TT) after a PVT failure, so it reports "all" metrics missing and loses the corner information.
- *Minimum fix:* add each external row with SPECTRA's oracle bolted on (same prior, batch and early exit), and fix the incumbent rule. That is what separates C-pvt from C-main.

**4. Several adapters are not the published methods and some are broken.**
- **AutoSizer:** the "reflection" call receives a literal placeholder string, not data. On robust tasks the first TPE stage's budget is counted in evaluations rather than units, so the second stage never gets simulations.
- **GLOVA:** `score < ctx.best["score"]` is never true because `_evaluate` has already updated `ctx.best`. It is a random walk around the first LLM point, capped at 24 candidates.
- **ATLAS:** `_lhs` uses the same stratum index for every variable, so it samples the box diagonal. It stops after at most 64 evaluations.
- **AnalogCoder:** uses at most 5 of 12 calls and about 4 evaluations.
- **AnaFlow:** two LLM calls, then plain TPE.
- No adapter is calibrated against a published number, and the manifest lists official code for AnalogCoder, AutoSizer and ATLAS that is not used.
- *Minimum fix:* run official AutoSizer and ATLAS code, and run SPECTRA on AMS-SizingBench (same PDK). Otherwise rename the rows "X-style" and drop the "nine published frameworks" claim.

**5. Novelty of the corner exchange is narrower than claimed.**
- Early exit on the first failing corner is PPAAS's skip-on-fail, as far as I recall it; PPAAS appears nowhere in the repo, so check the paper.
- Active-set worst-corner search is classical. On a 45-point grid this is lazy constraint generation, not a semi-infinite program, and capacity eviction removes any convergence argument.
- What remains is the main-effects forecast used for ordering and as a guard band, and no arm isolates it.
- `spectra_pvt_fixed3` is misnamed: it is the full exchange (forecast, oracle, promotion) started from three corners (`fixed_topology.py:247`).
- AnalogScout and PVTSizing 2.0 motivate C-pvt but are not baselines.
- *Minimum fix:* add arms for no forecast term, random verification order, and true fixed-3 with full-grid acceptance. Add an AnalogScout-style row and cite PPAAS.

**6. Novelty of intent programs is under-argued.**
- The self-calibrating LLM equations paper (arXiv 2604.07387) is noted as abstract-only in the survey and is absent from the novelty table.
- The repo's own notes say AnalogScout already uses gm/Id local sizing.
- "Stays on the physically consistent manifold" is contradicted by the raw-polish tranche, which leaves it.
- *Minimum fix:* read and position against both. Report how often the final design comes from raw polish versus the intent space.

**7. Statistical design is underpowered and under-specified.**
- With 12 robust tasks and Holm over seven rows, the strictest threshold is 0.0071, which needs a 9–0 task-level sweep.
- "Holm against the strongest" (E1) is post-hoc selection.
- E2 has no statistical criterion and three co-primary endpoints.
- The per-task win rule across three seeds is undefined.
- Tasks sharing a template are not independent.
- *Minimum fix:* pre-register one primary endpoint (PVT success on held-out robust tasks), one comparator set and the win rule. Cluster by template and raise the robust task count to about 30.

**8. End-to-end diagnosis mechanism is partly dead code.**
- `refine` filters attribution on `d_vio` (`spectra/agent/spectra_agent.py:117`), but `diagnose.py` emits `d_violation`. The attribution-guided variable selection and probe direction never fire.
- *Minimum fix:* fix the key before running `spectra_nodiag`, or the ablation measures the wrong thing.

## Minor

- `data/bench/paper_sizing_manifest.json` still describes the v1 SPECTRA adapter.
- The end-to-end compute estimate of 85k is roughly 4x below the 61×3×5 upper bound (about 373k units).
- `spec_verdict` in the evidence record ignores `pvt_pass` on robust tasks.
- `CornerShiftModel.decay` is never called.
- Eleven experiment blocks will not fit 8 pages.

## Venue

Pick ICCAD. The method is a competent EDA system; the ML content (a ridge main-effects model) is too thin for ICML or NeurIPS unless the benchmark becomes the contribution.

</details>

### Actions Taken
(see Round 0 action log below)
### Results
(pending)
### Status
- continuing to round 1 after fixes and held-out reruns
- Difficulty: hard

## Round 1 — pre-results review of the ICML and NeurIPS E&D drafts (2026-11-29 12:10 UTC)
### Assessment (Summary)
Two independent reviewers (stronger model, fresh context, read-only) reviewed the drafts with results still
pending. ICML: 5/10 as designed (4 if the headline is a tie and the framing stays; about 6 reachable). NeurIPS
E&D: 4/10 as drafted (about 6 reachable). Full reports: `review-stage/round1_icml_reviewer.md`,
`review-stage/round1_neurips_reviewer.md`. Main points: every external row already carries SPECTRA's corner
exchange, so the headline measures programs + diagnosis + guard band only; the shaped search score is a
SPECTRA-only component not declared as such; several text-vs-code and text-vs-data inaccuracies (AnalogGym
history, verifier wording, reference design in task records, PDK sheet, frontier refinement); held-out tasks
that are dominated by or close to v1 tasks and degenerate op-amp application targets; ablations on fewer
seeds than the main comparison; benchmark-paper framing still centred on the reference agent.
### Actions Taken
- Verified the leakage claim: no compared method reads the reference design (only the oracle row; the
  fixed-topology task file has no reference field). Text to state it.
- Text corrections in all three papers delegated to a writing pass (14 items: AnalogGym history and relaxed
  targets, pre-registered-endpoint rule in the main text, SPECTRA-only search components, verifier wording,
  PDK sheet, reference records, suite commits, frontier-refined count, held-out = new targets on known
  topologies, what "pre-registered" means, method-vs-code mismatches, Holm family size, Addendum D runs,
  defensive passages).
- New runs (PREREGISTRATION.md Addendum D): ablations at seeds 0-2 (H27_FIXABL_A/P seed 2), a random-search
  floor row, and a full-grid arm for TPE and AnaFlow-style in the corner-protocol study (H27_NATFULL).
- New analyses (`scripts/h27_analyses.py`): closure route of SPECTRA, Edit acceptance, fallback rate,
  crash/timeout counts, verification units, template-level permutation test, all-pairs ranking with template
  bootstrap, held-out separation with a sensitivity analysis excluding flagged tasks.
- `refine-logs/CLAIMS_FROM_RESULTS.md` fixes claim wording for either outcome before aggregation.
### Deferred (with reason)
- Official AutoSizer/ATLAS code on a subset: large integration effort; listed as a limitation unless time allows.
- LUT 2x2 ({program, raw} x {LUT, no LUT}): needs two new SPECTRA variants; listed as a limitation.
- External deposit of the protocol: needs the authors; the papers describe it as committed in the repository.
### Status
Round 1 actions in progress; Round 2 after aggregation, on the full drafts with results.

## Round 2 — full drafts with results (2026-11-29 ~19:45 UTC)
### Assessment (Summary)
Three independent LLM reviewers (fresh contexts, read-only) reviewed ICML, ICCAD and NeurIPS E&D drafts with
results: 5/10 each (confidence 4/5), 6-7 reachable without new matrices. Every number checked matched the result
files; all pre-registered endpoints were in the main text. Reports: `review-stage/round2_{icml,iccad,neurips}_reviewer.md`.
Shared criticisms: (1) the comparators of corner exchange were weak (fixed screening set without supply extremes;
SPECTRA's fixed-set arm ignores verified violations at inactive conditions; full grid not gated on TT); (2) the
transfer of the exchange to other searchers is significant for one external row only; (3) "level with" needs paired
differences and intervals, and the template-level advantage shrinks to two rows without the flagged tasks; (4) the
end-to-end ablation removes `lut.size`, not the program, and is single-seed; (5) rankings partly transfer between
suites (Spearman 0.62); (6) secondary unfavourable results (AnalogGym with the frozen filter, per-family deficits,
median units to close, Monte Carlo) belong in a sentence of the main text; (7) release items (licence, URL, Croissant).
### Actions Taken
- Addendum E: industrial five-corner set and TT-gated full verification, both scoring verified violations, for
  SPECTRA (3 seeds) and GLOVA-, ADO-LLM-style and TPE (seeds 0-1); running.
- New analyses: failing-condition frequencies (hot high-supply conditions fail most; median 20 of 44 fail),
  suite rank correlation, all-pairs tests, tasks closed by no row or every row, template-level test without flagged
  tasks, USD totals; final forecast evaluation (100 designs); Monte Carlo (five rows); sandbox secondary analysis
  (253 cells, 17 gained / 16 lost).
- Corrected stale interim notes in NARRATIVE_REPORT.md and CLAIMS_FROM_RESULTS.md.
### Status
Round 3 revision of all three papers after Addendum E completes.

## Round 3 — revision after Addendum E (2026-11-29/30)
### Actions Taken
- Shared brief `refine-logs/ROUND3_REVISION_BRIEF.md`; one writing agent per venue applied every Round 2 point.
- Corner module renamed "lazy corner exchange" in all papers and the framework figure: the gain is credited to
  early exit and the lazily grown active set; the order and guard band have no measured effect, and the designer
  prior is reported as miscalibrated (ff/125 C/1.98 V fails in 77% of failing designs; median 20 of 44 fail).
- Headline comparison now against the strongest static protocols: SPECTRA 51.4% vs five-corner 41.0%
  (+10.5 [3.6, 17.9], p_H 0.031) and TT-gated 23.8%; external rows: TT-gated worse for all three (Holm over rows),
  five-corner within noise. Tables `pvt_protocols.tex` and `protocol_study.tex` in the main text.
- "Level with" replaced by "not separated from" with paired differences and intervals; template-level fragility
  (7 rows -> 2 without flagged tasks), all-pairs (16 of 45), suite Spearman 0.64, development-to-held-out reversal,
  and every unfavourable secondary result (AnalogGym frozen filter, per-family deficits, units to close, mismatch
  yield, sandbox re-run) get one main-text sentence each, details in the appendix.
- New analyses/macros: Holm p per row for the Addendum E arms, sensitivity p without flagged tasks
  (end-to-end lead p_H 0.209), verification units per robust cell, failure-profile table, per-family and paired
  mismatch yield (within 3 points on designs both rows closed; latches about 8% for every row).
- ICCAD: regime-of-validity paragraph; positioning against worst-case corner, cutting-set/exchange and adversarially
  robust BO methods; three references added and verified against Crossref.
- NeurIPS: protocol sensitivity of rankings as a key finding, suite statistics, checklist and datasheet aligned with
  the release; Croissant record extended to every task file; unverifiable Long-Horizon bench details removed.
- Build: latexmkrc per venue (BibTeX from the source directory); stale build files removed. All three build from an
  empty output directory with 0 errors, 0 overfull boxes, 0 undefined references; main bodies end on page 8/8/9.
### Open (user decisions)
- Concurrent submission: ICML and ICCAD now share the headline claim; sequence them or separate their primary claims.
- Root LICENSE file, upload of the anonymized archive, final framework figure (docs/FIGURE_BRIEF.md).

## Round 3 review and Round 4 revision (2026-11-30)
### Assessment (Round 3 reviews, fresh-context LLM reviewers)
ICML 3/10, ICCAD 4/10, NeurIPS 5/10 (confidence 4 each); every traced number matched the result files (55 numbers
in total). Shared criticisms: the headline five-corner comparison was added after the main aggregation and not
labelled so; the mechanism (early exit vs promotion) was unidentified; "every row tested" overstated counts; the
ICML conclusion ran over page 8; seven factual slips in the NeurIPS text; dual-submission risk across the three
manuscripts. Reports: `review-stage/round3_{icml,iccad,neurips}_reviewer.md`.
### Actions Taken
- Addendum F (pre-specified before any run): 2x2 factorial on SPECTRA separating early exit from promotion;
  210 new cells (one worker shard was lost when its container stopped and was re-run from a cell list). Result:
  promotion raises PVT closure with and without early exit (+13.3 p_H 0.031, +18.1 p_H 0.029); early exit raises it
  without promotion (+13.3, p_H 0.002) and adds +8.6 n.s. with it; roughly additive (interaction -4.8 n.s.).
- Round 4 revision of all three papers (brief `refine-logs/ROUND4_REVISION_BRIEF.md`): post hoc disclosure of
  Addendum E with the two-seed result, factorial mechanism in place of untested attributions, counts instead of
  "every", fixed-topology scope, "not separated from" wording, positioning against adaptive capping, racing and
  successive halving (references verified), mismatch-yield and supply-profile corrections, cache audit (3 of
  32,482 responses contain tool-call text; tools disabled), NeurIPS mismatches fixed, recap paragraphs removed.
- Generators: medians rounded half up; math minus signs in tables; "Condition units" axis; new macros (factorial,
  latch range, suite correlation over model-based rows, cost totals, AnalogGym hours, cache audit).
- All three build from empty output directories with 0 errors, 0 overfull boxes, 0 undefined references; main
  bodies end on pages 8/8/9.
### Open (user decisions)
- Dual submission (ICML and ICCAD share the headline; NeurIPS reports the same protocol study as exploratory).
- Root LICENSE, upload of the anonymized archive, final framework figure (docs/FIGURE_BRIEF.md).
### Claims audit after Round 4 (2026-11-30)
A fresh-context audit traced every quantitative claim of the three main bodies and >=15 appendix claims each
(`review-stage/round4_claims_audit.md`): 3 errors per paper (stale compute totals predating Addendum F; end-to-end
PVT called co-primary in ICML; pre-specified vs post hoc analyses swapped in NeurIPS; Holm family size in a caption;
static-protocol count; seed/backbone scope; an unreported sensitivity reference) and 35 minor imprecisions. All
were fixed (compute totals regenerated; 12/19/13 text fixes); signed zeros now print as 0.0 at the generator. Final
builds: 0 errors, 0 overfull boxes, 0 undefined references; main bodies end on pages 8/8/9.
