# Round 1 review: NeurIPS 2027 Evaluations & Datasets track

Submission: "SPECTRA-Bench: A Certified Benchmark for Specification-to-PVT-Closed Transistor-Level Analog Synthesis" (`paper/neurips2027`, draft of 2026-11-29).

Reviewer note. Results are pending by agreement, so no comment below is about a missing number. I read `main.tex`, all section files, `checklist_filled.tex`, all `paper/shared/appendix_*.tex`, `c27_numbers.tex`, the held-out manifest and task files, `analoggym_certificates.json`, `croissant.json`, `scripts/build_heldout.py`, `scripts/run_bench.py`, `scripts/aggregate_c27.py`, `spectra/baselines/sizing_rows.py`, `refine-logs/PREREGISTRATION.md`, `refine-logs/EXPERIMENT_TRACKER.md` and `review-stage/AUTO_REVIEW.md`. I ran small read-only scripts over the task files and the git history; I ran no simulation and edited nothing.

## Summary

The paper proposes SPECTRA-Bench, a SKY130 benchmark for natural-language analog synthesis. Each certified task carries a hidden reference design that passes the final targets on re-simulation, on a 45-condition PVT grid for robust tasks. The primary suite, SPECTRA-Bench-H, has 59 tasks (35 robust) over 12 families and was generated after the reference agent was frozen. A harness charges simulation in "condition units", caps runs at 12 model calls and 300/600 units, re-simulates every answer and applies pre-registered per-task tests. Twelve methods are compared: nine re-implemented frameworks, two classical optimizers and the authors' agent. A 31-task suite built on AnalogGym three-stage amplifiers serves as a transfer check.

The harness engineering is careful, and the feasibility-certificate idea is a real contribution. The submission is not yet a strong E&D paper, for five reasons developed below: the test suite is small and template-bound; the held-out rule does not separate held-out from development tasks in specification space; every baseline is the authors' re-implementation running a corner protocol taken from the authors' agent; the "third-party transfer" suite has targets set by the authors' own CMA-ES run and the project used AnalogGym before the freeze; and the pre-registration is a same-day, self-hosted file that was amended during the runs.

## Score and confidence

**Score: 4 / 10 (borderline reject in its current form; 6 is reachable with weaknesses 1 to 6 fixed).**
**Confidence: 4 / 5.** I checked the claims against the code and data. I could not verify references dated after mid-2026 (see "Citations").

Does the contribution stand if SPECTRA does not win? In principle yes: certificates, unit-accounted budgets and an outside verifier are method-independent. In practice the current draft is still organised around the reference agent. Every statistical test is "baseline versus SPECTRA", the corner protocol is SPECTRA's, two propositions and three appendix pages describe SPECTRA, and the abstract's final sentence is a SPECTRA-versus-best-baseline comparison. If the agent does not win, that framing leaves the paper without a headline. The fix is to make the benchmark findings the headline (weakness 7).

## Strengths

1. **Executable feasibility certificates.** A failed run is informative only if the target is reachable; the paper makes that a release artefact. `build_heldout.py:201-205` re-simulates the reference against the final constraint list and drops the attempt otherwise. All 59 held-out references lie inside the public variable box (I checked: 0 of 388 variables outside).
2. **Budget accounting in one place.** `Ctx.evaluate` (`spectra/agent/common.py:58-77`) reserves units before simulating and refunds parse and rule-check rejections; every row goes through it.
3. **Provenance is checkable.** The three task-file digests in `heldout_manifest.json` match the files on disk, both commits in the manifest exist, and each cell records commit, dirty flag and source digest.
4. **Honest disclosure of several weak points**: the AMSnet-KG-style row's privileged template access, the failed cascode slot, the generator defects (Addendum A), the sandbox false positives (Addendum B), and the template bias paragraph in the limitations.
5. **Statistics are implemented exactly**: exact-null Wilcoxon with mid-ranks on rational per-task differences, a regression test for tie handling, and intervals that resample templates rather than cells.
6. **Fixing the Round 0 fairness defects before launch.** Shared context for every model-based row and the incumbent-rank fix remove the worst handicaps the design review found.
7. **Writing is mostly plain and specific.** Sections state numbers and rules rather than adjectives.

## Critical weaknesses (ranked, each with a concrete fix)

### 1. The primary suite is small and its diversity is narrower than "59 tasks over 12 families" suggests

- 59 tasks come from 27 templates. Six families (TIA, LDO, reference, comparator, latch, Schmitt trigger) have one template each, so 30 of 59 tasks are five targets on a single circuit (`build_heldout.py:39-48`).
- The design spaces are small: 3 to 12 variables, median 6. Eighteen tasks have 5 variables.
- Fifteen tasks have only three constraints.
- Twenty-three of 59 references are not frontier-refined (`ref.frontier_refined == false` in `heldout_tasks.jsonl`), although the paper says each slot's archive point is pushed "toward the template's Pareto front" (`benchmark.tex:44`) and calls nominal slots "near-frontier".
- The five op-amp-application tasks are degenerate. `H-opamp_app-01` asks for a summer with gains of about -0.03 and -0.001 V/V; `H-opamp_app-02` for a difference amplifier with gain 0.002; `H-opamp_app-04` for an "inverting amplifier" with gain -0.0037; `H-opamp_app-00` is a unity-gain buffer. No designer would write these. The datasheet's remark that they are "unusual for textbook circuits but certified like every other target" (`appendix_datasheet.tex:17`) understates the problem: in the end-to-end view these specifications are reachable only by reproducing the authors' template quirk.
- The specification text contains generator artefacts such as "correct output polarity (1 = yes) of at least 1" (`H-opamp-00`).

*Fix.* (a) Regenerate the op-amp-application family with closed-loop gains constrained to a designer-plausible range (for example 1 to 20 V/V) and report it as suite version H.2 with a new seed. (b) Add at least a second template to each single-template family, or state the effective sample size as 27 clusters in the abstract. (c) Report the number of frontier-refined references and stop calling unrefined slots near-frontier. (d) Give the distribution of variable counts and constraint counts in a table in Section 3. (e) Have two analog designers rate every held-out specification for plausibility and report agreement.

### 2. The held-out rule separates references in parameter space, not tasks in specification space, and the threshold equals one archive step

- The rule is an RMS distance of 0.10 in normalized variables to v1 references on the same template; the paper itself reports a median nearest-neighbour archive spacing of 0.096 (`c27_numbers.tex:24-27`). So "held out" means "at least the next archive point". The achieved minimum is 0.105.
- Parameter distance does not bound specification distance. `H-schmitt-00` (hysteresis >= 0.70 V, power <= 67 uW, same output levels, robust) is *dominated* by v1 `schmitt-03` (hysteresis >= 0.72 V, power <= 64 uW, robust): any design that solves the v1 task solves the held-out task. I found five held-out tasks with a v1 task on the same template within 15% on all shared targets (`H-comparator-03`, `H-filter-03`, `H-schmitt-00`, `H-schmitt-02`, `H-opamp_app-00`).
- All 27 held-out templates appear in v1, and 17 templates appear in the 24-task development split. The paper states this, but the abstract and the contribution list say "held-out" without the qualifier.
- No rule keeps held-out tasks apart from each other; only archive-point reuse is excluded (`build_heldout.py:206`).
- The rule was introduced after the first held-out references had been generated and inspected (Addendum A). No method had run, so this is acceptable, but it should be described as a post-generation repair, not as part of the pre-registered design.

*Fix.* Add a specification-space rule (no held-out task dominated by, or within a stated tolerance of, any v1 task on the same template) and regenerate the affected slots under a new seed. Report, per task, both distances. Add a template-held-out split: at least 8 to 10 templates never used in v1 or development, certified the same way. The conclusion already names this as "the next step"; an E&D reviewer will ask why it is not in the paper.

### 3. No baseline runs its own code or its own protocol, and the shared corner protocol is the reference agent's

- All nine external rows are re-implementations by the authors. Several drop the component that defines the method: GLOVA's RL policy becomes an adaptive Gaussian search; AnaFlow's multi-agent structure becomes role prompts; AnalogCoder, a netlist generator, becomes a sizing loop; the AMSnet-KG row retrieves from the authors' template library (`appendix_baselines.tex:26-32, 44, 48`). Calling these "nine published frameworks" in the abstract overstates what is compared.
- `harness.tex:22` concedes that AutoSizer's code runs on SKY130 at a 300-sample budget, and the Round 0 review recorded that official code exists for AnalogCoder, AutoSizer and ATLAS. None is run. No adapter is calibrated against a number from its paper.
- On robust tasks every baseline uses `CornerExchange` from `spectra/opt/pvt.py` (`sizing_rows.py:36, 187`), including its hand-set prior that ranks ss/-40 C/1.62 V first (`appendix_impl.tex:52`). The Round 0 review noted that this prior matches the corners the earlier agent version targeted on development tasks. The harness section says "how a method spends its budget on corners is part of what the benchmark measures" (`harness.tex:8`) and then fixes that choice for every baseline (`harness.tex:14`). These two statements conflict.
- Tuning is asymmetric. The agent was developed on v1 and its last choice was selected on the 24-task split. The baselines were rewritten after the method freeze (commits `29e95ef0`, `54c97bcd`, up to one minute before the suite freeze) and, by the commit messages, were not run on any development task in their final form. Their hyperparameters (TPE rounds of 36, CMA-ES sigma 0.2, "half of the remaining units") were therefore set without feedback.
- The baseline system prompt opens with "You are an expert analog IC designer reproducing a published sizing framework" (`sizing_rows.py:39`). That sentence is irrelevant to the task and differs from the agent's prompt.
- The exploratory `H27_NATPVT` study (Addendum C) compares the shared protocol with a fixed three-corner screen. That is not each paper's own protocol, and it runs on two seeds outside the pre-registered analysis.

*Fix.* (a) Run official AutoSizer and ATLAS code on the fixed-topology view through a thin adapter to the locked evaluator, and report those rows next to the "-style" rows. (b) Reproduce one published number per re-implemented row on that paper's own task, or state for each row that no calibration exists. (c) Add a "native protocol" column per baseline: the corner handling its paper describes (single corner, fixed corners, or full grid), charged in the same units. (d) Give every row the same development budget on the 24-task split and document the hyperparameters chosen there. (e) Replace the baseline system prompt with a neutral one in the next suite version. (f) Invite the original authors to submit adapters, and say so in the paper.

### 4. The AnalogGym suite is not an independent transfer test

- Targets on 24 of 31 tasks were relaxed to whatever one CMA-ES run of the authors found (`analoggym_certificates.json`, field `relaxed`). Examples: `ag-azc-pvt` CMRR 80 dB to 24 dB; `ag-dfcfc2` gain 130 dB to 68 dB; `ag-nmcnr-pvt` phase margin 60 to 30 degrees. The task difficulty is therefore defined by a classical optimizer that is also a baseline row (CMA-ES) and the inner loop of another (Artisan-style).
- The project used AnalogGym before the freeze. Git history has "Add complete matched AnalogGym robust receipts" and "Add matched AnalogGym robust AnaFlow receipts" on 2026-11-20, and `README.md:24` reports AnalogGym results for the agent. The results skeleton says the suite uses "third-party topologies and testbenches that did not exist when the reference agent was frozen" (`results.tex:33`). The topologies date from 2024 and the project had run on them.
- The suite covers one circuit class (three-stage op-amps, 16 topologies) and only the fixed-topology view.
- The testbenches are rewritten (`appendix.tex:37`), the resistors are ideal (`spectra/sim/analoggym.py:84`), and the targets are altered, so results are not comparable with AnalogGym or AnalogGym-Opt numbers.
- The reference agent's row on this suite was re-run with a sandbox fix after interim results showed it failing (Addendum B, `appendix_impl.tex:60`), and the re-run row is the one in the comparison table. No baseline received a post-hoc repair.

*Fix.* Rename the suite "AnalogGym-derived sizing suite" and state the prior exposure. Report unrelaxed upstream targets as a second tier (certified where possible, marked "uncertified" otherwise) so that readers can relate numbers to AnalogGym-Opt. Certify with an optimizer that is not a compared row, or with a much larger budget, and report the certificate search budget next to the method budget. Put the frozen-filter row in the main table and the repaired row beside it, both labelled.

### 5. The pre-registration does not meet the standard the paper claims for it

- It is a Markdown file in the authors' repository, committed at 22:23 UTC on 2026-11-28, eighteen minutes after the Round 0 design review and three minutes after the "freeze" commit. Nothing is deposited with a third party.
- The file was edited three more times, twice while held-out cells were running (Addenda B and C, commits `82aba593` and `43886a69`).
- The analysis code changed by 258 lines between the pre-registration commit and the suite freeze (`git diff 15429440 3df31d35 -- scripts/aggregate_c27.py`), including the rule that picks the "best baseline".
- Held-out cells carry six different code commits (`a86b799`, `1a3f226`, `8bef779`, `b442c5d`, `a720188`, `2711f51` among the 808 `H27_FIX` cells on disk). The paper asserts that later commits "behave identically on native tasks" (`harness.tex:24`); the check is described, not shipped.
- Two primary endpoints plus a co-primary one are tested at alpha 0.05 each with no allocation across them.
- The results skeleton instructs "unfavourable results go to the appendix" (`results.tex:5`). The pre-registration says the opposite: a result against the method "is reported as such in the main text".

*Fix.* Deposit the protocol, the suite digests and the aggregator digest on OSF or a comparable registry and cite the timestamped record; describe the present file as a "time-stamped analysis plan in the repository". Ship a script that proves decision-code equivalence across the cell commits (digest of the method, baseline, simulator and harness trees per cell, compared with the manifest) and report its output. State the alpha allocation. Delete the comment in `results.tex:5` and follow the pre-registered outcome rule.

### 6. The statistical design does not answer benchmark questions

- Every test compares one row with the reference agent. A benchmark paper needs to show that the benchmark *ranks methods reliably*: all-pairs comparisons or a rank analysis with intervals, rank stability under task resampling and across seeds, and discrimination (how many pairs of rows the suite can separate).
- The Wilcoxon test treats 59 tasks as exchangeable, while the intervals cluster by template because tasks on one template are dependent. With 30 tasks on six templates, the test is anti-conservative. The two procedures should use the same unit.
- The Holm family for the fixed-topology view contains nine rows (seven "-style" rows plus TPE and CMA-ES; `aggregate_c27.py:102-107`). The paper says "the external baselines of a view" and does not give the family size. With per-task scores in {0, 1/3, 2/3, 1} and nine comparisons, the paper needs a power statement: which difference in closure is detectable at 59 tasks.
- A non-significant result will be read as "comparable". Without an equivalence margin it supports no such statement.
- Three seeds with cached, unseeded model sampling give a coarse per-task rate and no estimate of model-sampling variance separate from optimizer variance.
- Crashes, watchdog timeouts (4 h wall time on shared 4-vCPU containers) and methods' genuine failures are all scored as failures (`run_bench.py:392-395`, `aggregate_c27.py:215`). Wall-clock limits on shared machines are load-dependent, so closure is not fully reproducible.
- One budget point (12 calls, 300 units) is tested. Rankings of search methods often cross as budgets grow.
- Closure is binary. The verifier already records the violation; a graded secondary score would separate rows on tasks nobody closes.

*Fix.* Add a template-level permutation or mixed-effects test (task nested in template, seed as replicate) as the primary test and keep Wilcoxon as a sensitivity analysis. Report all-pairs results (critical-difference diagram or a rank table with bootstrap intervals), Kendall's tau of the ranking across seeds and across bootstrap resamples of templates, and a minimum detectable difference. Report crashes and timeouts per row in the main table and re-run timed-out cells on idle machines. Add anytime curves at 100, 300 and 1000 units for at least the four strongest rows. Add a "nobody closes / everybody closes" count to show headroom and non-saturation.

### 7. The paper has no findings section and the framing depends on the reference agent winning

- The contribution list has no findings bullet (a comment in `intro.tex:57` defers it). For E&D, findings that hold regardless of the winner are the main content: which families and which constraint types remain unsolved, how much robust closure costs relative to nominal closure, whether language-model rows beat classical optimizers at equal units, how much the shared context and the knowledge cards contribute, and whether rankings transfer between views and between suites.
- Three appendix pages, two propositions and a figure describe the reference agent. In a benchmark paper they read as a method paper in the appendix. Proposition 2's assumptions do not hold for the agent as run, as the text admits.
- The knowledge cards and the PDK sheet are written by the benchmark authors and given to every model-based row. The benchmark therefore measures "model plus the authors' hints". Only the reference agent has a "no cards" ablation.
- A `classical_random` row exists in the code (`sizing_rows.py:714`) and is not reported. Random search is the natural difficulty floor.

*Fix.* Write Section 5 around five benchmark questions and answer each from the matrices, with the reference agent as one row among twelve. Add random search and a "no cards, no PDK sheet" condition for two baselines. Move the propositions to the method paper or cut them. Change the abstract's last sentence to a benchmark finding (difficulty and headroom), not a two-row comparison.

### 8. Release, hosting and documentation fall short of the track's requirements

- No URL exists (`main.tex:31`; `checklist_filled.tex:73` carries a TODO), and the checklist already answers "Yes" to open access.
- The Croissant file lists six files with repository-relative `contentUrl` values, has no persistent identifier, and omits the AnalogGym-derived suite, the certificate file, `heldout_sizing_robust.jsonl` and the development split.
- The repository has no `LICENSE` file; the MIT claim rests on a field in the Croissant metadata.
- A fixed-topology task is not self-contained: it names `spectra.bench.templates` and a digest (`heldout_sizing_tasks.jsonl`, field `sizing.topology_source`), so a third party must import the authors' Python to obtain the netlist. The paper says the task "names the parametric template ... with the builder source" (`benchmark.tex:36`).
- The maintenance statement is one sentence. There is no named maintainer role, issue process, versioning policy, deprecation rule, leaderboard or submission procedure.
- The certificates ship in the public task file (`heldout_tasks.jsonl` holds `ref.x` and `ref_metrics` for every task). Once released they will enter training corpora, after which "hidden reference" no longer holds. The end-to-end runner also passes the full record, certificate included, to every method (`run_bench.py:159`); no current method reads it, but nothing enforces that.

*Fix.* Host the data on a persistent platform with a DOI and a complete Croissant record. Add `LICENSE` and per-directory licence notes. Emit a resolved netlist template (SPICE text with parameter placeholders) into each fixed-topology task. Strip `ref` and `ref_metrics` from the file the runner loads and keep certificates in a separate file. Keep a private test split, or publish certificates only as digests and run a verification service, and add a canary string to all task files. Publish a leaderboard with a submission protocol (cell files plus evidence records, re-verified by the maintainers).

### 9. Novelty against the closest 2026 benchmarks is asserted, not shown

- By the paper's own description, the long-horizon design bench has designer-written SKY130 tasks, an isolated verifier, 30 PVT conditions and mismatch samples; AnalogPortBench has references checked at five corners and deliberately infeasible cases. The remaining distinctive elements here are (i) a certificate per task on the full grid and (ii) unit-accounted budgets. The related-work section should say this in a comparison table rather than list "four respects".
- The benchmark has no infeasible or control tasks in the evaluated suites, although the repository holds `control_tasks.jsonl` and an `infeasible` field in every cell record. Without them, a method that always returns something is never penalised for false confidence.
- Missing prior work on PVT-robust sizing and on analog benchmarks: RobustAnalog (MLCAD 2022), PVTSizing (DAC 2024), the skip-on-fail corner scheduling the Round 0 review attributed to PPAAS, CktGNN / Open Circuit Benchmark (ICLR 2023), AnalogGenie (ICLR 2025), LaMAGIC (ICML 2024), LEDRO, EEsizer, AnalogXpert and Atelier. AnalogScout is cited only for its budget.

*Fix.* Add a table with one row per benchmark and columns for PDK, device models, number of tasks and topologies, views, PVT conditions verified, feasibility evidence, budget accounting, verifier isolation, baselines included and licence. Add infeasible controls and report abstention. Cite and position the works above.

### 10. External validity is limited and no expert has looked at the tasks

- Pre-layout, one PDK, one simulator, one model vendor, one budget. The limitations section says so, which is correct, but the abstract says "analog synthesis" without qualifiers.
- No human or expert validation: no designer review of specifications, no check that a certified design is a sane circuit (headroom, matching, device sizes a layout engineer would accept), no comparison with a designer's result on any task.
- The 25 practitioner tasks are not used in the study and their authorship is not described.
- The PDK sheet given to every agent describes resistors and capacitors as "ideal passives" (`spectra/agent/knowledge.py:11`), while the simulator applies a poly-resistor model with temperature coefficients (`spectra/sim/netlist.py:245`; `benchmark.tex:29`). On robust tasks the prompt therefore misstates the temperature behaviour of the devices under test.

*Fix.* Add a second simulator check of all certificates (the repository mentions Xyce runs) and report agreement. Add an expert audit of a stratified sample of tasks and certificates. Correct the PDK sheet in the next suite version and report how many robust tasks contain resistors. Run a small open-weight model family in the backbone study.

## Data/code-vs-paper mismatches (file:line)

| # | Paper claim | Evidence | Action |
|---|---|---|---|
| 1 | `results.tex:5` "unfavourable results go to the appendix" | `PREREGISTRATION.md` "What would count against the method": reported "in the main text" | Delete the comment; follow the plan |
| 2 | `results.tex:33` AnalogGym topologies and testbenches "did not exist when the reference agent was frozen" | AnalogGym published 2024; commits of 2026-11-20 ("matched AnalogGym robust receipts"); `README.md:24` | Reword; disclose prior use |
| 3 | `benchmark.tex:44` every slot's point is pushed toward the Pareto front | 23 of 59 held-out tasks have `ref.frontier_refined: false` (`build_heldout.py:209`) | State the count or enforce refinement |
| 4 | `benchmark.tex:36` fixed-topology task carries "the builder source" | Task holds `topology_source: "spectra.bench.templates"` and a digest only (`build_heldout.py:235-239`); the source is inlined at prompt time (`sizing_rows.py:74-77`) | Embed the source or reword |
| 5 | `benchmark.tex:29` resistors use a poly model with PDK temperature coefficients | Prompt to every agent says "ideal passives" (`spectra/agent/knowledge.py:11`) | Fix the sheet; disclose |
| 6 | `benchmark.tex:54` AnalogGym decks "adapted to the same SKY130 models"; "starting targets ... come from AnalogGym-Opt" | 24 of 31 tasks relaxed, some by tens of dB (`analoggym_certificates.json`); resistors ideal (`spectra/sim/analoggym.py:84`) | Report the relaxation count and range in Section 3.5 |
| 7 | `harness.tex:10` "independent verifier" | `run_bench.py:244-248` calls the same `evaluate` function, simulator and deck cache as the locked evaluator | Call it "out-of-budget re-simulation"; add a second-simulator check |
| 8 | `harness.tex:8` corner spending "is part of what the benchmark measures" | `harness.tex:14`, `sizing_rows.py:187`: one protocol imposed on all baselines | Resolve the conflict (weakness 3) |
| 9 | `harness.tex:16` Holm "across the external baselines of a view" | `aggregate_c27.py:102-107`: TPE and CMA-ES are in the same family (m = 9 in the fixed-topology view) | State family membership and size |
| 10 | `harness.tex:24` held-out cells ran "at the suite commit or at later commits that behave identically" | Six commits among `H27_FIX` cells; pre-registration lists three and "..." | Ship the equivalence check and list all commits |
| 11 | `harness.tex:24`, `benchmark.tex:48` manifest records "the merge commit of the suite" | Manifest `suite_merged_at_commit` is `d0e5e6e3`; pre-registration calls `3df31d3` the suite-freeze commit | Use one name and one hash |
| 12 | `appendix_impl.tex:13` hyperparameters "frozen at the pre-registered commit before that suite was generated" | True for the agent; baseline code changed until `54c97bcd` (03:05 on 2026-11-29), after the freeze | Say which code was frozen when |
| 13 | `appendix_limitations.tex:13` "No compared system releases code for this setting" | `harness.tex:22` says AutoSizer's released code runs on SKY130 | Reconcile; run the official code |
| 14 | `appendix_repro.tex:20` aggregation by `scripts/aggregate_h27.py` | Reviewer was pointed to `aggregate_c27.py`; `aggregate_h27.py` was added after the pre-registration | State which script and digest is the registered analysis |
| 15 | `build_heldout.py:6-8` docstring: "60 tasks in total"; "archive rows already used ... are excluded" | 59 tasks; Addendum A says that exclusion never fired | Fix the docstring before release |
| 16 | `EXPERIMENT_TRACKER.md` rows say "held-out 60" | 59 tasks | Fix |
| 17 | `appendix_datasheet.tex:7`, `benchmark.tex:58` Croissant documents the native suites | Six files listed; development split, robust subset and AnalogGym-derived suite absent; no `LICENSE` file in the repository | Complete the record |
| 18 | `checklist_filled.tex:72` open access "Yes" | `main.tex:31` URL placeholder; `checklist_filled.tex:73` TODO | Publish before answering Yes |
| 19 | `checklist_filled.tex:220` assistants used "for code and text editing under author supervision" | Review log and commit history show model agents generating the suite, auditing baselines and reviewing the design | Describe the actual role of LLM agents in building the benchmark |
| 20 | `benchmark.tex:50` v1 distance keeps held-out references "away from" development tasks | `H-schmitt-00` is dominated by v1 `schmitt-03` in specification space | Weakness 2 |
| 21 | Abstract and `intro.tex:55`: "nine ... clean-room re-implementations of published frameworks" | `appendix_baselines.tex:48`: trained and multimodal components are not reproduced | Say "control-flow re-implementations" |

## Missing analyses or documentation

1. Benchmark comparison table (weakness 9).
2. Suite statistics table: tasks per template, variables per task, constraints per task, constraint types, tier, refined or not, distance to v1 in both spaces.
3. Certificate slack: by how much each certificate clears each target at its worst condition. This is the real difficulty knob and it is not reported.
4. Certificate robustness: mismatch yield of the certificates themselves, and agreement of certificates under a second simulator or ngspice version.
5. Headroom and saturation: tasks closed by every row, by no row, by random search.
6. Ranking reliability: all-pairs tests, rank intervals, stability across seeds and template resamples; agreement of rankings between the two views and between native and AnalogGym-derived suites.
7. Budget sensitivity: at least three budget points.
8. Contribution of shared context: no-cards and no-PDK-sheet conditions for baselines.
9. Failure taxonomy per row: no netlist, parse or rule-check failure, TT failure, corner failure by condition, timeout, crash.
10. Verifier determinism: repeat verification of a sample of cells; state numerical tolerances at the pass boundary.
11. Infeasible and control tasks with an abstention metric.
12. Expert validation of specifications and certificates.
13. Cost in currency and wall time per cell, and total cost to reproduce the main table.
14. Datasheet gaps: who wrote the templates, knowledge cards and practitioner tasks; how the templates were validated; known errors; update and erratum policy; contact; hosting; long-term preservation.
15. A statement of what a user must install and how long one cell takes on the reference machine; a container image digest.
16. Contamination statement: public certificates, canary string, plan for refreshing held-out suites (seed schedule, retirement of old suites).
17. Anonymity audit of the release: the appendix cites `refine-logs/EXPERIMENT_TRACKER.md` and the repository history names its origin.

## Writing issues (quote, then replacement)

**Requirements check.**
- Title: "NAME: title" format met. "Specification-to-PVT-Closed" is hard to parse. Suggested: "SPECTRA-Bench: Certified Tasks and a Budgeted Harness for PVT-Robust Analog Circuit Synthesis".
- Abstract: 9 sentences; the requirement is about 6. Replacement below.
- Introduction: the five parts are present in order (background, existing work, challenges, benchmark, contributions). The contributions lack a findings item.
- Experiments: each subsection opens with its purpose. The per-metric findings and "what this demonstrates" sentences do not exist yet; a template is given below.
- Conclusion: 5 sentences, within 4 to 6.
- Tone: mostly direct. The defensive passages are listed below.

**Abstract (replace `abstract.tex:1` with six sentences).**
> Language-model agents are now asked to turn an analog specification into a sized transistor-level circuit whose targets hold across process, temperature and supply. Existing benchmarks use idealized device models, check the typical condition only, or fix the topology without showing that the targets are reachable, and published systems spend simulation budgets that differ by more than an order of magnitude. We present \bench, a SKY130 benchmark in which every certified task carries a hidden reference design that meets all targets on re-simulation, on all \NPVT{} conditions for robust tasks. Its test suite \benchH has \NHeld{} tasks over \NHeldFamilies{} circuit families (\NHeldRobust{} robust), generated after the reference agent was frozen and released with commit and file digests. The harness charges simulation per condition through one evaluator, caps each run at \BudgetCalls{} model calls, re-simulates every answer outside the budget and compares methods with pre-registered task-level tests. Across twelve methods, [benchmark finding: best closure on robust tasks, share of tasks no method closes, and whether rankings transfer to an AnalogGym-derived suite].

**Line edits.**

1. `intro.tex:6` "Few of these systems simulate corners at all, so robust closure has no agreed price."
   Replace: "Few of these systems simulate corners, so the simulation cost of a robust design is not reported in comparable units."
2. `intro.tex:10` "Each certified native task has two views, end to end, where an agent writes a netlist from the text alone, and fixed topology, where it sizes a given template."
   Replace: "Each certified native task has two views. In the end-to-end view an agent writes a netlist from the text alone; in the fixed-topology view it sizes a given template."
3. `intro.tex:54` "\textbf{A strict evaluation harness}"
   Replace: "\textbf{A budgeted evaluation harness}".
4. `intro.tex:53` "generated after the method freeze with every reference at least \VOneMinDist{} (normalized RMS distance) from every v1 reference on its template"
   Replace: "generated after the method freeze on the v1 templates, with every reference at least \VOneMinDist{} (normalized RMS distance, about one archive step) from every v1 reference on its template".
5. `related.tex:10` "\bench differs from these suites in four respects."
   Replace with a sentence that names the two real differences: "Two properties are specific to \bench: every test task ships a design that passes its targets on the full \NPVT{}-condition grid, and all methods are charged in the same per-condition units." Then the table of weakness 9.
6. `related.tex:6` "These suites fix the topology and attach no design that certifies each target across corners."
   Keep, but add the same statement for the two closest suites or remove the implication that none of the 2026 suites has references.
7. `benchmark.tex:48` "A method tuned on v1 may have memorized v1's reference designs, so the primary test suite was generated only after ..."
   Replace: "The reference agent was developed on v1, so the test suite was generated after its code was frozen ...". (Methods here do not memorize; the risk is tuning.)
8. `benchmark.tex:54` "To test whether conclusions depend on our generator, we built a fixed-topology suite from the three-stage amplifiers of AnalogGym"
   Add after it: "Targets on [N] of \NGymTasks{} tasks were relaxed to the values our CMA-ES certificate reached, and earlier versions of the reference agent had been run on AnalogGym circuits."
9. `harness.tex:8` "how a method spends its budget on corners is part of what the benchmark measures."
   Either delete or change `harness.tex:14` so that it is true (weakness 3).
10. `harness.tex:22` "AutoSizer's released code runs its own SKY130 suite at a 300-sample budget, but none of the compared systems runs under condition-unit budgets with a shared corner protocol and an outside verifier, and AMSnet-KG releases no method code. Each external row therefore re-implements ..."
    Replace: "Each external row re-implements the published control flow on the common interface and is named `-style'; Appendix~G lists what each row keeps and what it drops. [After the fix:] AutoSizer and ATLAS are also run from their released code through the locked evaluator."
11. `harness.tex:24` The paragraph "Reference agent" (seven sentences, with capitalised component names) reads as a method abstract. Cut to two sentences and move provenance to the appendix.
12. `appendix_datasheet.tex:17` "the derived targets inherit these values, which are unusual for textbook circuits but certified like every other target."
    Replace: "the derived targets inherit these values (closed-loop gains between 0.001 and 1 V/V), which no designer would specify; we list the five affected tasks and report results with and without them."
13. `appendix_limitations.tex:13` "We publish every adapter and its prompts so that the original authors can check them, and we report two classical optimizers, which leave no room for interpretation."
    Replace: "Every adapter and prompt is released. TPE and CMA-ES are standard library implementations and serve as reference points that do not depend on our reading of a paper."
14. `appendix_limitations.tex:9` "Three choices limit the bias."
    Replace: "Three choices reduce the bias; none removes it." Then keep the list.
15. `appendix.tex:30` "Proposition~\ref{prop:cost} explains why the corner protocol shared by the baselines ... costs little when a candidate fails."
    Replace: "Proposition~\ref{prop:cost} bounds the cost of rejecting a candidate under the shared corner protocol."
16. `conclusion.tex:4`, sentence 3 ("the reference agent closes ... against ... for the strongest re-implemented baseline").
    Replace with a benchmark finding: "Across twelve methods, the best row closes [X] of robust held-out tasks and [N] tasks are closed by no method; [one sentence on what separates the rows]."
17. Component names in title case inside running text ("Design-Intent Program", "Four-Channel Diagnosis", "Hierarchical Repair", "Risk-Ordered Corner Exchange", "Verified Netlist"; `harness.tex:24`, `appendix.tex:7-18`) read as branding. Use lower case after first definition.
18. `benchmark.tex:50` is one 190-word paragraph that mixes the distance rule, its history, the defining-metric rule, the failed slot and the development split. Split into three paragraphs: rules; outcome (59 tasks, distances); history (Addendum A).

**Results section template (apply to each of the five subsections).**
> *Purpose.* This comparison measures [quantity] to test [question].
> *Closure.* [Row A] closes [x] of cells ([interval]); [k] rows are within the interval of the best row. This shows [what the benchmark separates or fails to separate].
> *TT versus grid.* [y] of TT-passing designs fail the grid, which shows that typical-condition scoring overstates success by [amount].
> *Cost.* The median closed cell uses [u] units and [c] calls; [row] reaches the same closure with [fraction] of the units, which shows [...].
> One sentence stating the conclusion for a benchmark user.

**Citations.** All 29 cited keys exist in `paper/refs.bib`. Entries I recognise as real and correctly described: `lai2025analogcoder`, `lai2026analogcoderpro` (arXiv 2508.02518), `li2024analoggym`, `yin2024adollm`, `chen2024artisan`, `ahmadzadeh2025anaflow`, `kim2025glova`, `shi2025amsnetkg`, `shi2025amsbench`, `akiba2019optuna`, `bergstra2011tpe`, `hansen2016cma`, `pelgrom1989matching`, `blankenship1976infinitely`, `hettich1993semi`, `sky130pdk`, `ngspice42`. Entries I cannot verify and that need a manual check against the source before submission:
- `adbench2026longhorizon`: corporate author "Analog Design Bench Team", arXiv 2609.33356. No personal authors; confirm the entry and the claims about 50 tasks, 30 PVT conditions and 20 mismatch samples.
- `yu2026autosizer`: ICML 2026, PMLR volume 306, pages 151161 to 151186. The page range is implausibly high for a PMLR volume.
- `bao2026analogagent`: KDD 2026 "V.2", pages 10419 to 10429. Same concern.
- `zhang2026razavibench` (arXiv 2611.20935, dated the month of this draft), `long2026analogscout` (2610.37319), `rajabi2026analogportbench` (2610.33088), `habib2026aallm` (2608.13472), `li2026sganalog`, `leibl2026loadbench`, `oh2026atlas`, `li2026analoggymopt` (DOI, "Early access"), `wang2025analogsage` (2512.22435). Confirm identifiers, author lists and the specific numbers quoted from each (300 samples, 1000 trials, 16k simulations, "more than 100 topologies").

## Minor

1. `main.tex:2-6`: the 2026 style file with the `eandd` option; note in the cover letter. The page count is fine today (the conclusion sits on page 7 with an empty results section), but five result subsections with tables will exceed nine pages unless Section 4.2 and the related-work paragraphs shrink.
2. `main.tex:28-29`: `NMethods`, `NReimpl`, `NFixRows` and `BestRobustClosure` are still hand-written words or absent; "twelve", "nine" and "ten" appear as literals in four files.
3. Table 1 lists the development split as covering all 12 families; the split has 24 tasks on 17 templates. State templates, not only families.
4. `benchmark.tex:31`: the shortfall definition is given in prose. Give the formula for each comparator, and state the pass tolerance at the boundary.
5. Eq. 2 takes the maximum over conditions of a sum over constraints, so closure does not depend on the cap, but the reported "violation" does. Say which is reported.
6. Robust end-to-end cells get 600 units and fixed-topology cells 300. Explain the choice or run both views at both budgets on a subset.
7. `harness.tex:10`: "A cell whose model calls still fail after retries is discarded and re-run". Report how many cells per row were re-run, since re-running conditions on vendor behaviour.
8. `appendix_repro.tex:24`: replay "can diverge in its final steps" because of thread scheduling. Quantify on a sample, or make the last batch deterministic.
9. `appendix_impl.tex:50`: the sandbox word filter rejects programs containing "input" or "open" in strings and comments. The frozen filter stays in the pre-registered analysis, which is right; state in the main text how many held-out cells it affected.
10. The specification header says "VDD = 1.8 V" and the robust clause says "supply 1.62-1.98 V". Reword the header to "nominal VDD".
11. Figure 1 has no entry for the AnalogGym-derived suite or the two views' different inputs.
12. The limitations paragraph "Corner-shift model" concerns the reference agent, not the benchmark; with the shared protocol it also affects every baseline and should say so.
13. `appendix_baselines.tex:15` describes an exploratory study whose results have no slot in Section 5.
14. `CLAUDE.md` and `README.md` still describe the earlier 36- and 61-task matrices and earlier headline numbers; scrub before release.
15. The term "clean-room" normally means implemented without access to the original code. State whether the authors read the released code of AnalogCoder, AutoSizer and ATLAS.

## Top 10 actionable items

1. Add a specification-space separation rule and a template-held-out split; regenerate dominated tasks (for example `H-schmitt-00` versus v1 `schmitt-03`).
2. Run official AutoSizer and ATLAS code through the locked evaluator, add a native-corner-protocol column per baseline, and give baselines the same development pass as the agent.
3. Rename and re-describe the AnalogGym suite: 24 of 31 targets relaxed to the authors' CMA-ES result, prior AnalogGym use before the freeze, repaired agent row; correct `results.tex:33`.
4. Remove "unfavourable results go to the appendix" (`results.tex:5`), deposit the protocol with a third-party registry, and ship the cross-commit equivalence check.
5. Replace or regenerate the op-amp-application tasks (gains of 0.001 to 0.03 V/V) and report frontier-refinement honestly (23 of 59 unrefined).
6. Recast the statistics for a benchmark: template-level test, all-pairs ranking with stability analysis, power statement, budget sweep, random-search floor, crash and timeout counts.
7. Rewrite Section 5 and the abstract around benchmark findings that hold whichever method wins; cut the reference-agent material in the appendix.
8. Publish: persistent host with DOI, complete Croissant, `LICENSE` file, self-contained fixed-topology tasks, certificates separated from task files, leaderboard and maintenance policy.
9. Add the benchmark comparison table, infeasible controls and the missing PVT-sizing and benchmark citations; verify every 2026 reference by hand.
10. Fix the prompt and text mismatches: "ideal passives" versus the poly-resistor model, "independent verifier" wording, Holm family size, manifest commit naming, abstract length (9 to 6 sentences), and the LLM-usage declaration.
