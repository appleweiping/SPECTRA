# Pre-registration of the 2027 evaluation (written before any held-out run)

Date: 2026-11-28. Method frozen at commit `15429440e9cf55bde2942ca10e534a876345192d`
(SPECTRA v2 with intent lifting, TPE global stage, accept-if-better structural edits and
risk-ordered corner exchange). The held-out suite is generated after this commit with seed 2027 by
`scripts/build_heldout.py`; its manifest (`data/bench/heldout_manifest.json`) records the frozen
commit and file digests.

## Suites

| Name | File | Role |
|---|---|---|
| SPECTRA-Bench-H | `data/bench/heldout_tasks.jsonl` (end-to-end), `data/bench/heldout_sizing_tasks.jsonl` (fixed topology) | **Primary test suite.** 12 families x (3 robust 45-condition + 2 near-frontier nominal) slots, every task certified by a re-simulated reference. Never used for any development run. |
| Development | `data/bench/dev24_sizing_tasks.jsonl` (24) | Variant selection (TPE vs LHS global stage) |
| SPECTRA-Bench v1 | `data/bench/E1_primary.jsonl` (61), `paper_sizing_tasks.jsonl` (36), `all_sizing_tasks.jsonl` (92) | Historical / development suites; reported in the appendix with that label |

## Primary endpoints

1. **Fixed-topology track (C-main-FT):** per-cell closure on SPECTRA-Bench-H (TT pass for nominal
   tasks, all 45 conditions for robust tasks); co-primary sub-endpoint PVT success on the robust tasks.
2. **End-to-end track (C-main-E2E):** per-cell closure on SPECTRA-Bench-H with natural-language input.

Secondary: TT success, mean/median normalized violation (TT, PVT), simulations and LLM calls to success,
tokens, USD-equivalent cost, wall time, mismatch yield of PVT-closed designs.

## Win rule and tests

* Unit of analysis: task. A task's score for a method is its closure rate over seeds {0,1,2}.
* Paired comparison SPECTRA vs each baseline: two-sided Wilcoxon signed-rank test on per-task closure
  rates (zero differences dropped); exact sign test on per-task wins/losses reported alongside.
* Multiplicity: Holm correction across the baselines of a track.
* Intervals: 95% bootstrap intervals resampling *templates* (tasks that share a template move together).
* Claim of superiority over a baseline requires Holm-adjusted p < 0.05 and a positive point estimate.

## Arms

Fixed-topology rows (protocol v2, `spectra/baselines/sizing_rows.py`): AnalogCoder-style, ADO-LLM-style,
AnaFlow-style, Artisan-style, AutoSizer-style, ATLAS-style, GLOVA-style, TPE, CMA-ES; all receive the
same circuit context and the same corner protocol. End-to-end rows: AnalogCoder-style (`direct`),
AnalogCoder-Pro-style Gen+TPE (`genbo`), AMSnet-KG/AMSgen-style (`amsgen`, privileged template library,
disclosed), SPECTRA-min.

Ablations (fixed topology): no intent (raw LLM proposals), no diagnosis, no knowledge cards, no
trust-region refinement, no raw polish; PVT arms on robust tasks: no guard band, random verification
order, no forecast (no guard band and prior order), true fixed three corners with oracle acceptance,
full grid per candidate. End-to-end ablations: no intent, no diagnosis, no refinement, no cards,
v1 adaptive PVT loop.

## Budgets and backbone

300 condition units and 12 LLM calls per fixed-topology cell; 300 (nominal) / 600 (robust) units and
12 calls per end-to-end cell. Backbone claude-sonnet-5-5 for every row; backbone study with
claude-haiku-5-5 and claude-opus-5-5 on one seed. Cells with an unrecovered LLM failure are not
recorded and are re-run (`FAILED_TAGS` deferral).

## What would count against the method

* SPECTRA not ahead of the strongest baseline on the primary endpoint with Holm p < 0.05 is reported as
  such in the main text, with the per-family breakdown in the appendix.
* Any ablation arm that matches or beats the full method is reported unchanged.

## Addendum A (2026-11-29, before any held-out run): suite generation and pre-launch audit

Written after the held-out suite was generated and before any method was run on it.

* **Generator defects fixed during generation.** Robust band-pass filters used the low-pass corner
  `fc` as a core target; robust `q` ranges were centred on one worst-case value instead of spanning
  the corner spread; robust signed windows (`vout_offset`) were clamped into an impossible
  0.2-1.6 V range; integrators and summing/difference amplifiers were not constrained on their
  defining transfer (`f_unity`, `a1`/`a2`); a robust comparator silently lost its delay target.
  The generator now constrains every family's defining metrics and rejects an attempt otherwise.
  Successful slots are deterministic per family and were re-derived with the final generator.
* **Distance to SPECTRA-Bench v1.** The v1 exclusion compared refined designs with archive rows and
  never fired; several held-out references lay within 0.05 (normalised RMS distance) of v1
  references, some of them development tasks. Every held-out reference must now lie at least 0.10
  from every v1 reference of the same template (about one archive step: the median nearest-neighbour spacing within an archive is 0.096, range 0.03-0.17; an earlier note said 0.14, which was measured on one archive only);
  each task records its distance and the manifest reports the minimum.
* **Failed slots.** Slots that cannot be certified after 12 attempts are listed in the manifest's
  `slots_failed` and not replaced (one robust cascode-amplifier slot: its reference leaves the
  0.2-1.6 V output window at some condition).
* **Corner-mechanism ablations** run on `data/bench/heldout_sizing_robust.jsonl` (the robust rows of
  the fixed-topology view), written by the same merge step and hashed in the manifest.
* **Statistics clarifications.** Holm families are the external baselines of a track; SPECTRA-min
  and the ablation arms are tested in their own families. The co-primary PVT endpoint uses the same
  per-task Wilcoxon procedure on robust tasks with its own Holm family. TT and PVT intervals resample
  templates. Ablations are paired with the same seeds of the main-matrix SPECTRA cells.
* **Pre-launch audit of harness and baselines (2026-11-29).** A seven-dimension audit found baseline and
  harness defects; all were fixed before any held-out run and reviewed twice. Baselines: a design that
  passes its active set but fails full verification is ranked by its known violation (it had kept a 0.0
  score, which froze GLOVA's incumbent and misled every LLM row's feedback); feedback names the failing
  condition; Artisan re-plans only after a non-improving round; AnaFlow warm-starts from its history;
  the AnalogCoder rows continue after unusable replies; Gen+TPE/AMSgen keep the verification failure in
  ranking and regeneration prompts; AMSgen receives the same context as the other end-to-end rows.
  Harness: per-cell watchdog (4 h, applied to every method), code commit and track in every evidence
  record, refusal of mismatched track flags. The LLM client and budget bookkeeping in
  `spectra/agent/llm.py` and `spectra/agent/common.py` gained an early abort for cells already marked as
  failed, atomic cache writes and stall accounting; these apply to every method identically. SPECTRA's
  decision code (`fixed_topology.py`, `spectra_agent.py`, `spectra/opt/`, sandbox, diagnosis, knowledge
  cards) is byte-identical to the frozen commit. Final suite: 59 tasks (35 robust), slot `amp:1` failed.
* **Launch provenance.** Held-out cells run at the suite-freeze commit 3df31d3 or at later commits
  (8bef779, 7ebabd7, 2711f51, ...) whose code differs from it only by the AnalogGym additions; native-task
  code paths are identical (checked for all 59 tasks), and each cell records its commit and code digest.
  The AnalogGym transfer suite was added after the freeze and is reported as such.

## Addendum B (2026-11-29 09:00, during the held-out runs): sandbox false positives

* **Defect.** The design-program sandbox (`spectra/agent/sandbox_worker.py`) finds forbidden constructs with
  a word regex over the whole source, so it also rejects the words `input`, `open`, `compile`, `vars`, ...
  inside strings and comments (a node named `"input"`, a comment on the open-loop gain). A rejected program
  costs a repair call, and after three rejections SPECTRA falls back to raw-variable search without its
  intent program. In interim cells this hit 17 of 25 SPECTRA cells on the AnalogGym suite, whose netlists
  name nodes `input`, and 4 of about 450 SPECTRA-family cells of the held-out matrices.
* **Fix.** A syntax-tree check (`--sandbox-check ast`) rejects import statements, the banned names used as
  identifiers and the banned dunder attributes. Every program the regex accepts is also accepted by the
  tree check, so the two modes differ only on programs the regex rejected. Model prompts are unchanged.
* **Held-out matrices.** Unchanged: they keep running with the default (regex) check, so the pre-registered
  analysis stays on the frozen method. Held-out cells that start after this change run the new
  `sandbox_worker.py` in its default mode, which applies the same regex through a function and returns the
  same verdict for every program (their evidence records carry the new code digest). As a secondary analysis we re-run, with the tree check, the
  SPECTRA-family cells whose logs show a sandbox rejection, and report both numbers.
* **AnalogGym (post-freeze transfer suite).** The SPECTRA row is re-run on all 31 tasks and 3 seeds with
  the tree check (`AG_FIX_AST`); the comparison table uses it, and the regex-check SPECTRA row from
  `AG_FIX` is reported next to it in the appendix. The baseline rows run no design programs and are not
  affected.

## Addendum C (2026-11-29 09:40, during the held-out runs): exploratory corner-protocol study

* **Question.** Every external fixed-topology row runs the shared corner protocol (the generic part of
  SPECTRA's corner exchange). How much of their robust-task closure does that protocol provide?
* **Design.** `H27_NATPVT`: the nine external fixed-topology rows on the 35 robust held-out tasks, seeds 0
  and 1, with `--baseline-pvt fixed3`: the fixed screening set of SPECTRA's `spectra_pvt_fixed3` ablation
  (TT, ss/125 C/1.8 V, ff/-40 C/1.8 V), acceptance by the same early-exit oracle, failing conditions
  never added to the active set. Paired with the same rows, tasks and seeds of `H27_FIX`, and with
  `spectra_pvt_fixed3` versus SPECTRA in `H27_FIXABL_P`, this gives a 2x2 comparison (row x protocol).
* **Status.** Exploratory: not part of the pre-registered win rule; reported with its own paired tests.
  The default (`exchange`) code path is unchanged for every other matrix.

## Addendum D (2026-11-29 12:30, during the held-out runs): extensions after the first external review

Round 1 of the external review (review-stage/round1_*_reviewer.md) asked for more seeds on the arms that
carry the mechanism claims, a difficulty floor and a full-grid arm for external rows. Added, all with the
frozen method and the default harness paths, none changing a pre-registered endpoint or Holm family:

* `H27_FIXABL_A` and `H27_FIXABL_P` gain seed 2 (same arms; paired with seed 2 of the main matrix), so the
  fixed-topology ablations use seeds 0-2 like the main comparison. Reported for seeds 0-1 as pre-registered
  and for seeds 0-2.
* `classical_random` (uniform random search, no model calls) runs on `H27_FIX` with seeds 0-2 as a
  difficulty floor. It is reported outside the pre-registered Holm family.
* `H27_NATFULL`: the TPE and AnaFlow-style rows on the 35 robust tasks, seeds 0-1, with every candidate
  simulated on the full grid (`--baseline-pvt fullgrid`), completing the exploratory corner-protocol study
  of Addendum C with the arm that SPECTRA's `spectra_pvt_fullgrid` ablation has.

## Addendum E (2026-11-29 20:50, after the final aggregation): stronger comparators for corner exchange

Round 2 of the internal review (LLM reviewers with fresh contexts) found the comparators of corner exchange too
weak: the fixed screening set of the `fixed3` arms (TT, ss/125 C/1.8 V, ff/-40 C/1.8 V) has no supply extreme;
SPECTRA's `fixed3` arm does not score verified violations at inactive conditions, so a verified-failing incumbent
keeps score 0; and the full-grid arm is not gated on TT, unlike the common practice of checking corners only for
a design that passes TT. On the returned designs that pass TT but fail the grid, the most frequent failing
condition is ff/125 C/1.98 V, while the designer prior ranks low supply riskiest. Added, on the 35 robust tasks,
both with verified violations always scored and failing conditions never promoted:
* `classic5`: the industrial five-corner screening set (TT; ss/-40 C and ss/125 C at 1.62 V; ff/-40 C and
  ff/125 C at 1.98 V).
* `ttgate`: search at TT only; a TT-passing candidate is verified on all remaining conditions in one batch.
Rows: SPECTRA (`spectra_pvt_classic5`, `spectra_pvt_ttgate` in `H27_FIXABL_P`, seeds 0-2) and the GLOVA-style,
ADO-LLM-style and TPE rows (`H27_NATCLASSIC`, `H27_NATTTGATE`, `--baseline-pvt classic5|ttgate`, seeds 0-1).
The exchange claim is stated against the strongest static protocol. A `prior5` arm (TT plus the four conditions
the prior ranks riskiest, all at 1.62 V) was coded first and dropped before any cell was kept, because the data
contradict that prior.

## Correction note (2026-11-30, wording only)
Addendum D calls the Round 1 review "external review". The reviewers were fresh-context LLM instances run by the
authors (review-stage/round1_*_reviewer.md); no third party was involved. The manuscripts call it "internal review
by LLM reviewers". The original wording above is left unchanged so the addendum stays as committed.

## Addendum F (2026-11-30, before any run of these arms): which part of the exchange closes designs
Motivation: the Round 3 internal review (review-stage/round3_*_reviewer.md) found the mechanism unidentified: the
exchange differs from TT-gated full verification in two ways at once, early-exit verification (batches of four,
stop at the first failing batch) and promotion of failed conditions into the search's active set.
Design: a 2x2 factorial on SPECTRA, fixed topology, the 35 robust held-out tasks, seeds 0-2, budget and code as in
H27_FIXABL_P, all four cells without the guard band:
- promotion + early exit: spectra_noguard (existing H27_FIXABL_P cells);
- no promotion + no early exit: spectra_pvt_ttgate (existing, Addendum E);
- no promotion + early exit: spectra_pvt_ttgate_ee (new; search at TT, early-exit verification, verified violations
  scored at every condition);
- promotion + no early exit: spectra_pvt_noee (new; promotion as in the exchange, a candidate that passes its
  active set is checked on all remaining conditions in one batch).
Primary analysis: the four simple effects (early exit without promotion: ttgate_ee vs ttgate; early exit with
promotion: noguard vs noee; promotion without early exit: noee vs ttgate; promotion with early exit: noguard vs
ttgate_ee), each by the exact task-level Wilcoxon signed-rank test on per-task PVT closure (mean over seeds),
Holm-adjusted over these four. Secondary: main effects and interaction (per-task contrasts), units per run and
median units to close per arm. Reported in the appendix of every manuscript with one main-text sentence; the result
is reported whichever way it falls.
