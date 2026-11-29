# findings.md (append-only)

- 2026-11-28: GPT-6.1-sol gateway used by the 2026 runs is unreachable from this environment; all
  LLM-in-the-loop experiments are re-run on claude-sonnet-5-5 through the headless claude CLI
  (`spectra/agent/llm.py`). Historical GPT rows stay in results/ as the v1 record.
- 2026-11-28: v1 fixed-topology SPECTRA adapter never used intent programs and spent robust budget on
  45-corner CMA-ES with population 4 (about six candidates per run); this explains its PVT deficit
  against AnaFlow (0.194 vs 0.306). v2 adds intent lifting and risk-ordered corner exchange.
- 2026-11-28: external robust rows in the v1 protocol stopped on the first three-corner proxy pass
  (e.g. AnaFlow ldo-06 used 18 of 300 simulations). Protocol v2 gives every external row charged
  45-condition acceptance with worst-corner promotion, so all rows spend their budget.
- 2026-11-28: named competitor AMSnet-KG (arXiv 2411.13560, TODAES 2025): two case studies, no
  baselines, TT only, SMIC 28 nm/Spectre, no released method code. Reproduced as `amsgen`.
- 2026-11-28: venue check: DAC 2027 manuscript deadline (2026-11-18) has passed and DAC uses IEEE
  templates; ICML 2027 full papers due 2027-01-22 (8 pages, impact + AI-disclosure statements);
  ICCAD 2026 rules: 8 pages + 1 reference page, ACM template, double-blind.
- 2026-11-28 22:05: Round-0 Fable 5.2 design review scored 4/10 (not ready). All six baseline worker
  shards were stopped before completion because the external adapters had bugs and an unfair context;
  their partial cells are invalid and are not used. Fixes and a fresh held-out test suite follow.
- 2026-11-28 22:35: three stale worker shards (C27_FIX36 1/3, 2/3, C27_E1 0/2) kept running the pre-fix
  baseline code and pushed partial cells; the six C27 worker sessions were archived and their pushed
  cells removed from the branch. No C27_* cell is used anywhere; the evaluation uses H27_* only.
- 2026-11-28 23:12: SPECTRA-Bench-H generation. One process crashed when a robust range target was
  unmeasurable at some condition; the generator now skips such attempts and checkpoints per family
  (harness only). Families were then generated per process, five of them on separate cloud sessions;
  generation is deterministic per family (own RNG seed, shared simulator cache). The robust bandpass
  filter slot (mfb_bpf) failed certification after 12 attempts and is listed in the manifest's
  `slots_failed`; it is not replaced. Evidence records also showed the ngspice banner instead of the
  version; fixed before any held-out run.
- 2026-11-28 23:12: before freezing the held-out run, a seven-dimension adversarial audit of the harness
  and the baseline adapters (budget, corner protocol, context/leakage, verifier, faithfulness, crash
  robustness, pre-registration consistency) gates the manifest push.
- 2026-11-29 02:40: pre-launch audit of the harness and baselines (seven dimensions, 43 candidate
  findings) led to fixes in four disjoint file groups, each reviewed by two independent reviewers and
  repaired: external rows no longer keep a 0.0 score for designs that fail full verification (this
  froze GLOVA's incumbent and misled every LLM row's feedback); Gen+TPE/AMSgen keep the verification
  failure in ranking and regeneration prompts; Artisan/AnaFlow follow their published control flow;
  AMSgen gets the same context as other E2E rows; per-cell watchdog, model-tagged worker logs,
  deferred-cell re-runs; exact Wilcoxon ties, co-primary PVT test, completeness gates. The suite
  itself was regenerated under a minimum distance of 0.10 to every v1 reference (several held-out
  references had been within 0.05 of v1/dev references). Method code unchanged since the freeze.
- 2026-11-29 07:10: interim check of ~800 held-out cells (not results; task mix still skewed by shard
  order). No harness defects. Observations to report, not fix (method frozen): (1) one SPECTRA end-to-end
  cell crashed from a thread race in the online corner-model refit (CornerShiftModel.observe/_fit called
  from parallel evaluation threads, pvt.py:119-133); crash cells count as failures and only SPECTRA
  rows are exposed, since baselines evaluate sequentially. (2) With Haiku, SPECTRA end to end loses
  calls to the sandbox rule that rejects the token 'input' even inside comments. (3) SPECTRA-min stops
  after its single CMA-ES run and leaves much of its budget unused. All three go to the appendix.
- 2026-11-29 03:15: held-out matrices started. Workers check out the branch head when the manifest
  appears, so cells carry code commit 3df31d3 (suite freeze) or later commits (8bef779 onwards) that add
  only the AnalogGym suite; all 59 held-out tasks produce identical circuit context, task texts and
  template builds at both. Every cell records its commit. One worker container restarted before the
  launch (H27_FIX shard 1/6); a replacement session runs it.
- 2026-11-29 07:30: a worker push (8c0bb6bf, E2EABL shard 0/2) reverted three documentation files to
  the worker's checked-out copies after its session moved HEAD mid-run; the worker push now only
  stages its own result directory, its log and the LLM cache, and the lost lines are restored. No
  result cell or code file was affected.
- 2026-11-29 09:00: interim AnalogGym cells: SPECTRA closed 4 of 25 against 22 of 36 for the AutoSizer-style
  row. Cause: 17 of the 25 SPECTRA cells fell back to raw search because the sandbox regex rejects the word
  `input` (an AnalogGym node name) anywhere in a program, comments and strings included; the lifting step
  failed three times and the intent program was never used. In the held-out matrices this hit 4 of about 450
  SPECTRA-family cells. Fix: syntax-tree check behind `--sandbox-check ast` (default unchanged, so the
  pre-registered matrices are unaffected); AnalogGym SPECTRA row re-run as AG_FIX_AST, frozen row kept for
  the appendix, affected held-out cells re-run as a secondary analysis (PREREGISTRATION.md Addendum B).
- 2026-11-29 09:20: the first AG_FIX_AST launch ran in two fresh worker containers whose ngspice install had
  failed silently, so all 92 cells crashed at their first simulation and were recorded as crashes (simulator
  `None`, zero simulations). These records are harness failures, not method outcomes, and were removed; the
  shard logs keep the lines. The worker script now retries the install and stops with an ERROR, and
  run_bench refuses to start without a simulator. No other matrix has an ngspice-missing cell (checked on
  every H27 and AnalogGym cell).
- 2026-11-29 13:40: interim corner-forecast evaluation (80 TT-passing robust designs from H27_FIX, one or
  more per task, 51 of them fail some condition; scripts/corner_forecast_eval.py). Early-exit verification
  reaches the first failing condition after about 3 simulations in the designer-prior order (random order
  3.6; a full sweep is 44). The fitted forecast orders the held-out conditions no better than the prior
  after 2-4 observed conditions (first failure at 3.3 vs 3.5 and 2.9 vs 2.9) and better after 8 (2.5 vs
  2.9); its Spearman correlation with the simulated violations rises from 0.32 to 0.58. In 45-63% of cases
  it predicts no violation anywhere and the oracle falls back to the prior order. Reading: corner
  exchange's benefit comes mostly from early exit and the lazily grown active set, not from the forecast;
  the paper must not credit the forecast for the cheap rejections. Final numbers from the full run.
- 2026-11-29 20:10: final corner-forecast evaluation (100 TT-passing robust designs from H27_FIX, stratified by
  task; 59 fail some condition). Early exit in prior order reaches the first failing condition after 3.5
  simulations (random 3.8, full sweep 44). With 2/4/8 observed conditions the forecast order needs 3.2/2.7/2.1
  simulations against 3.4/3.3/2.8 for the prior on the same held-out set; Spearman 0.39/0.58/0.74; top-3 recall
  of the worst condition 25/31/52%; the forecast predicts no violation anywhere in 72/60/53% of cases. This
  corrects the interim note above: the forecast orders better than the prior from 4 observed conditions on, but
  the closure-level ablations (no forecast, random order) show no significant effect, so it makes rejections
  somewhat cheaper without changing which tasks close.
