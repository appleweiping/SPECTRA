# ARIS Methodology Digest (for SPECTRA)

Source: `wanshuiyin/Auto-claude-code-research-in-sleep`, commit `0a6382c` (2026-11-27). It was read, not executed. Precedence rule: "If this guide conflicts with a SKILL.md, the **SKILL.md wins**." Where the README and a SKILL.md disagree, this digest follows the SKILL.md.

## 1. Pipeline, stages and artifacts

The full chain is `/research-lit → /idea-creator → /novelty-check → /research-refine → /experiment-bridge → /auto-review-loop → /paper-writing → submit → /rebuttal`.

`/research-pipeline` runs W1 → W1.5 → W2 → W3 and tracks the phases `idea-discovery, experiment-bridge, auto-review-loop, summary, paper-writing` in `.aris/runs/<run_id>.json`. A stage that has run is marked `done`. It becomes `accepted` "ONLY after the stage's gate passes — never on the executor's own say-so".

| Stage | Inputs | Outputs | Gate |
|---|---|---|---|
| **W1 `/idea-discovery`** (research-lit → idea-creator → novelty-check → research-review → research-refine-pipeline) | direction, optional `RESEARCH_BRIEF.md` (1–2 pages) | `idea-stage/IDEA_REPORT.md` (sections `#literature-landscape`, `#ranked-ideas`, `#novelty-verification`, `#external-critical-review`); `refine-logs/{FINAL_PROPOSAL, REVIEW_SUMMARY, REFINEMENT_REPORT, EXPERIMENT_PLAN, EXPERIMENT_TRACKER, PIPELINE_SUMMARY}.md`, `score-history.md`, `REFINE_STATE.json`; `idea-stage/docs/research_contract.md` | positive novelty-check (PROCEED or PROCEED WITH CAUTION) and a non-abandon research-review, each recorded with reviewer id and thread id; `idea_discovery_gate.py` PASS |
| **W1.5 `/experiment-bridge`** | EXPERIMENT_PLAN, TRACKER, FINAL_PROPOSAL, research_contract | `refine-logs/EXPERIMENT_RESULTS.md`, updated TRACKER, `EXPERIMENT_LOG.md`; then `/experiment-audit` writes `EXPERIMENT_AUDIT.{md,json}` (advisory) | deterministic: the jobs completed |
| **W2 `/auto-review-loop`** | results, narrative, prior reviews | `review-stage/{AUTO_REVIEW.md, REVIEW_STATE.json, REVIEWER_MEMORY.md}`, `CLAIMS_FROM_RESULTS.md`, `findings.md` | `score>=6 AND verdict∈{ready,almost}`, as judged by the reviewer |
| **Summary** | all of the above | `NARRATIVE_REPORT.md` and a Research Pipeline Report | the file exists |
| **W3 `/paper-writing`** (paper-plan → paper-figure → paper-write → paper-compile → auto-paper-improvement-loop) | `NARRATIVE_REPORT.md` | `PAPER_PLAN.md`, `PAPER_ACCEPTANCE_CONTRACT.md`, `figures/`, `paper/{main.tex, sections/, references.bib, main.pdf, main_round{0_original,1,2}.pdf, PAPER_IMPROVEMENT_LOG.md}`, the audit JSONs | `verify_paper_audits.sh` exits 0 |
| **W4 `/rebuttal`** | paper, reviews, venue rules, character limit | `rebuttal/{ISSUE_BOARD, STRATEGY_PLAN, REVISION_PLAN}.md`, `PASTE_READY.txt`, `REBUTTAL_DRAFT_rich.md` | 3 safety gates |

`NARRATIVE_REPORT.md` must contain: the problem and core claim, a method summary, quantitative results with evidence for each claim, a figure/table inventory, and limitations with follow-ups.

Project files:
- `CLAUDE.md` holds a Pipeline Status YAML block: `stage, idea, contract, baseline, training_status, next, last_updated`.
- `findings.md` is append-only.
- Output versioning: write `NAME_YYYYMMDD_HHmmss.md` first, then copy it to `NAME.md`.
- Keep one canonical report per pipeline.
- Trace every reviewer call to `.aris/traces/<skill>/<date>_run<NN>/`.

## 2. Auto-review loop

**Constants**:
- `MAX_ROUNDS = 4`.
- `POSITIVE_THRESHOLD: score >= 6/10 AND verdict ∈ {"ready","almost"} — both must hold`. The SKILL says the older OR wording was an error.
- Verdicts are `ready | almost | not ready`. A high score with "not ready" means continue.

**Difficulty levels**:
- `medium` is a standard review.
- `hard` adds Reviewer Memory and a Debate.
- `nightmare` adds a reviewer that reads the repo itself and checks the numbers against the output files.

**Reviewer persona** (verbatim core):
> "Review the work directly from its artifacts — executor notes are not evidence… act as a senior ML reviewer (NeurIPS/ICML level). Start from the assumption that the work is broken somewhere — your job is to find where. Be adversarial. Trust nothing the author tells you — verify everything yourself. 1. Score this work 1-10 for a top venue 2. List remaining critical weaknesses (ranked by severity) 3. For each weakness, specify the MINIMUM fix (experiment, analysis, or reframing) 4. State clearly: is this READY for submission? Yes/No/Almost. Be brutally honest."

Every prompt appends the SCOPE LIMITS block, which ends "Say plainly when something is correct. Do not manufacture findings."

**What the reviewer may be given**: file paths, the role, the objective, and venue constraints. Never pass executor summaries, interpretations, leading questions, or "I fixed X" descriptions. From round 2 on, send the changed-file paths and the raw diff.

**Round mechanics**:
- **Phase A, review**: round 1 opens a new thread; later rounds continue it with `codex-reply` on the same `threadId`.
- **Phase B, parse**: save the full raw response verbatim, then extract Score, Verdict and Action items.
- **Phase B.5, memory**: append the raw response and the reviewer's memory update to `REVIEWER_MEMORY.md`. The file is "Append-only — never delete, never truncate" and is fed back next round.
- **Phase B.5.1, stop gate**: run `review_gate.py`.
- **Phase B.6, debate** (hard only): at most 3 rebuttals; the reviewer rules SUSTAINED, OVERRULED or PARTIALLY SUSTAINED.
- **Phase C, fix**: highest priority first.
  - Skip experiments over 4 GPU-hours (README) and flag them.
  - "Prefer reframing/analysis over new experiments".
- **Phase D, wait**: collect results.
- **Phase E, document**: append the round to AUTO_REVIEW.md and overwrite `REVIEW_STATE.json`, which can be resumed within 24 h.

**AUTO_REVIEW.md round template** (copy exactly):
```
## Round N (timestamp)
### Assessment (Summary)
- Score: X/10
- Verdict: [ready/almost/not ready]
- Key criticisms: [bullet list]
### Reviewer Raw Response
<details><summary>Click to expand full reviewer response</summary>
[COMPLETE raw response — verbatim, unedited]
</details>
### Debate Transcript (hard + nightmare only)
### Actions Taken
### Results
### Status
- [continuing to round N+1 / stopping]
- Difficulty: [medium/hard/nightmare]
```

**Termination**:
1. Set `status: completed`.
2. Write a `## Method Description` (1–2 paragraphs).
3. Run `/result-to-claim` to produce `CLAIMS_FROM_RESULTS.md`.
4. If the loop hit max rounds, list blockers with effort estimates and recommend continuing or pivoting.

**Rules** (verbatim):
- "Do NOT hide weaknesses to game a positive score"
- "Implement fixes BEFORE re-reviewing"
- "Exhaust before surrendering": try at least 2 solution paths before conceding narrowly.
- "If Stage 3 ends at round 4 without positive assessment, stop… Do not loop forever."

**Other rubrics**:
- **research-refine**:
  - `MAX_ROUNDS=5`.
  - Seven weighted dimensions: Problem Fidelity 15%, Method Specificity 25%, Contribution Quality 25%, Frontier Leverage 15%, Feasibility 10%, Validation Focus 5%, Venue Readiness 5%.
  - Verdicts are READY, REVISE or RETHINK. It stops on READY with no drift.
  - The README's "score≥9" is not in the SKILL. A threshold applies only if you request one.
- **auto-paper-improvement-loop**:
  - 2 rounds, "6 = weak accept, 7 = accept".
  - A **fresh thread each round** with no fix summaries; carrying context "inflated scores from real 3/10 → fake 8/10".

## 3. Paper-writing rules

**Assurance**: `— effort: max|beast` or `— assurance: submission` makes the audits load-bearing. The default `balanced` produces only a "reviewed draft".

**Plan (`/paper-plan`)**:
- Build the Claims-Evidence Matrix `| Claim | Evidence | Status | Section |` from `CLAIMS_FROM_RESULTS.md`. If that file reads `verdict: REVIEW_UNAVAILABLE`, tag claims `[unadjudicated]`; under submission assurance, STOP.
- "every claim must map to evidence, every experiment must support a claim".
- Use 5–8 sections. The method-paper split is Intro 1.5, Related 1, Method 2, Experiments 2.5, Ablation 1, Conclusion 0.5 pages.
- Abstract plan: What / Why hard / How / Evidence / Strongest result, 150–250 words.
- Write a detailed hero Figure 1 description.
- Related Work is at least 1 page, organized by family rather than paper by paper.

**Acceptance contract**:
- Write 10–20 assertions that can be checked against the PDF and the results files.
- A fresh reviewer thread negotiates it and must end with `CONTRACT_ACCEPTED: yes|no`, in at most 3 rounds.
- If it ends contested, the report must say `Submission-ready: no`. Once accepted, the contract is frozen.

**Figures**:
- "Do NOT hardcode data — always read from JSON/CSV".
- One script per figure. Vector PDF. "No titles inside figures". Colorblind-safe and grayscale-readable.
- Hard rules:
  - excluded data never enters means;
  - captions are tested against every plotted row;
  - only comparable conditions are drawn as peers;
  - each panel states n;
  - render, then re-check the rendered file.

**Writing (`/paper-write`)**:
- Run a 5-pass audit:
  - Pass 1, clutter: remove AI-isms "delve, pivotal, landscape, tapestry, underscore, noteworthy, intriguingly".
  - Pass 2, active voice.
  - Pass 3, sentence architecture: split sentences over 40 words; don't start consecutive sentences with "This" or "We".
  - Pass 4, the Banana Rule: one name per term.
  - Pass 5, numerical and citation integrity.
- Run a reverse-outline test.
- **CONFIDENT PROSE, HONEST LIMITS** rules:
  - calibrate each claim, then state it directly;
  - generic caveats only in Limitations;
  - no self-defence;
  - "The paper is a launch, not a progress report";
  - "Pick the contest the paper wins";
  - unfavorable numbers stay in the tables;
  - every experiment has an argumentative duty.
- Delete generic openings.

**Citations**:
- "**Never generate citations from memory.**"
- Fetch BibTeX in order: DBLP, then CrossRef DOI, otherwise `% [VERIFY]`.
- The bib holds only cited entries; run the hygiene script, which flags DEAD entries and MISMATCHes.
- Search-time check (`verify_papers.py`): unmatched papers are tagged `[UNVERIFIED]`, not dropped; warn if more than 20% are unverified.
- Confirm each paper in two sources and check that it actually supports the claim.
- `/citation-audit`:
  - a fresh, web-enabled, cross-family reviewer checks EXISTENCE, METADATA and CONTEXT for each entry;
  - verdicts are KEEP, FIX, REPLACE or REMOVE;
  - REPLACE or REMOVE means FAIL and needs human approval.
- Never write "citations verified" in the prose.

**Compile**:
- `latexmk`, up to 3 attempts.
- No `??` or `[?]`. Fonts embedded (`pdffonts`). Page count checked with `pdftotext`. No stale section files. No `[VERIFY]` or TODO left.
- **Main-body overfull boxes of any size block.** Appendix overfulls block above 10 pt, bibliography overfulls above 20 pt. Duplicate labels block.

**Audits**:
- `/paper-claim-audit`: a zero-context reviewer sees only the .tex files and raw results. It looks for inflation, best-seed cherry-picking, config, aggregation and delta errors, and scope overclaims. The final run is mandatory.
- `/kill-argument`, `/citation-audit` and `/integrity-forensics` follow.
- `verify_paper_audits.sh` must exit 0. `Submission-ready` is:
  - `yes` only with cross-family acceptance;
  - `provisional` if the review was same-family;
  - otherwise `no`.

**Venues**:
- DAC and ICCAD are not ARIS venue options; use `IEEE_CONF`. References count toward the page limit and citations use `\cite{}`.
- ARIS assumes IEEE conferences are non-anonymous; check the CFP for blind review.
- ICML is 8 pages to the end of the Conclusion. State the uncertainty type and include Broader Impact.

## 4. Experiment rules

**Novelty**:
- 3–5 core claims, at least 3 queries each, and the last 6 months of arXiv.
- Verbatim limit: "ABANDON has exactly one qualification: a specific published paper already contains this result — name that paper." "When torn… choose the more permissive one."

**Pilot then scale**:
- `PILOT_MAX_HOURS=2`, `PILOT_TIMEOUT_HOURS=3`, `MAX_PILOT_IDEAS=3`, `MAX_TOTAL_GPU_HOURS=8`.
- Pilots use a single seed at small scale, with the decision criterion set beforehand.
- Classify each negative as refuted, informative or underpowered.
- "Let pilots kill, not vibes."

**Planning**:
- `MAX_PRIMARY_CLAIMS=2`, `MAX_CORE_BLOCKS=5`, `MAX_BASELINE_FAMILIES=3`, `DEFAULT_SEEDS=3`.
- Blocks: main anchor result, novelty isolation, simplicity/deletion, frontier necessity, failure analysis.
- State an anti-claim to rule out.
- Milestones: Sanity → Baseline (reproduce the strongest) → Main → Decision ablations → Polish.
- "**Every experiment must defend a claim.**"

**Bridge**:
- Argparse for all hyperparameters, fixed seeds, JSON/CSV outputs.
- A cross-model code review before compute, which must confirm that "evaluation uses the dataset's actual ground truth".
- Sanity first, with a budget of 2 patches plus 2 reimplements.
- "Do not invent experiments not in EXPERIMENT_PLAN.md". Flag runs that take more than 2× their estimate.

**Ablations**:
- Run only after result-to-claim returns yes or partial; the reviewer designs them.
- Each needs `what_it_tests`, `expected_if_component_matters` and a priority from 1 to 5.
- Never silently drop an ablation; record null effects.

**Integrity**:
- Prohibited: fake ground truth, self-normalized scores, phantom results, inflated scope words.
- Declare the evaluation type (`real_gt`, `simulation_only`, …). SPICE results imply "in simulation" qualifiers.

**Statistics**: mean ± std over seeds; state n and the uncertainty type; never report the best seed.

**Claims**:
- `/result-to-claim` runs a deterministic evidence pre-check, then the reviewer judges `claim_supported: yes|partial|no` and confidence.
- "A single positive result on one dataset does not support a general claim."
- `partial` means narrow the claim and add experiments.
- Results flow to `CLAIMS_FROM_RESULTS.md`, then into the paper matrix.
- `/dse-loop` (2h / 50 iterations / patience 10) may stop itself on its metric, but a publishability claim still goes through result-to-claim.

## 5. Templates to copy

**EXPERIMENT_PLAN.md**:
- Claim Map: `| Claim | Why It Matters | Minimum Convincing Evidence | Linked Blocks |`.
- Each block lists: Claim tested, Why it exists, Dataset/split, Compared systems, Metrics, Setup, Success criterion, Failure interpretation, Table/figure target, Priority (MUST-RUN or NICE-TO-HAVE).
- Then Run Order and Milestones, Compute Budget, Risks.
- Final Checklist:
```
- [ ] Main paper tables are covered
- [ ] Novelty is isolated
- [ ] Simplicity is defended
- [ ] Frontier contribution is justified or explicitly not claimed
- [ ] Nice-to-have runs are separated from must-run runs
```

**EXPERIMENT_TRACKER.md**: `| Run ID | Milestone | Purpose | System / Variant | Split | Metrics | Priority | Status | Notes |`.

**PAPER_PLAN.md**: Title, One-sentence contribution, Venue, Type, Page budget → Claims-Evidence Matrix → Structure → Figure Plan (`| ID | Type | Description | Data Source | Priority |`) → Citation Plan → Reviewer Feedback.

**NARRATIVE_REPORT.md**: Core Story / Claims / Experiments (Setup, then a table and an Interpretation per experiment) / Figures / Known Weaknesses / Related Work / Proposed Title / Target Venue.

**Submission pre-flight**:
- row 0: contract assertions checked against the PDF;
- rows 1–3: `PROOF_AUDIT.json`, `PAPER_CLAIM_AUDIT.json`, `CITATION_AUDIT.json`;
- row 4: the verifier;
- row 5: forensics;
- block if row 0, 4 or 5 is red.
- Verdicts are `PASS|WARN|FAIL|NOT_APPLICABLE|BLOCKED|ERROR`; "Silent skip is forbidden."

**Rebuttal gates**: Provenance, Commitment, Coverage. "NEVER invent experiments, numbers, derivations, citations, or links."

## 6. External models and the Claude-only fallback

**Default**: Codex MCP (`mcp__codex__codex` and `codex-reply`) running `gpt-6-astra`.
- `xhigh` for loops and writing review.
- `ultra` for research-review, experiment-audit, paper-claim-audit, result-to-claim, proof-checker and kill-argument.
- Fallback chain `gpt-6.1-sol` → `gpt-5.6-sol` → `gpt-5.5`, on capability errors only. "Never run a verdict-bearing review below `xhigh`."

**Alternatives** (`— reviewer:`): `antigravity`/`gemini`, `grok`, `claude-code` (local Claude CLI), `oracle-pro`, `manual` (a human relays the prompt to a non-Claude model, whose reply starts `Reviewer-Model: <id>`), and `llm-chat` (any OpenAI-compatible API).

**Claude-only rules**:
1. "Claude must **NEVER** self-judge a Type-B gate". "A goal/loop can DRIVE; it cannot ACQUIT." Type-B means novelty, claim support, review satisfied, paper quality, citation context. Type-A gates (exit codes, files exist, jobs done) may be self-judged.
2. "Same-family adversarial review can drive revisions and stop a loop provisionally." It stays "`same-family / provisional`, even when adversarial". Several agreeing Claude reviewers count as one opinion.
3. An unavailable reviewer gives `REVIEW_UNAVAILABLE`, never a verdict. `/result-to-claim` then writes only `verdict: REVIEW_UNAVAILABLE`, and "CC never substitutes its own claim judgment".
4. Only the experiment-bridge code review degrades silently.
5. The final report says `Submission-ready: provisional`.

**Recommendation for SPECTRA**:
- Use fresh-context Claude reviewers with the verbatim prompts. Pass file paths only and trace every call.
- Label every Type-B outcome provisional.
- Get at least one non-Claude verdict through `manual` or `llm-chat` on the key gates before claiming acceptance.
