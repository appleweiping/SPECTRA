# IDEA_REPORT: SPECTRA (2027 cycle)

Date: 2026-11-28. Stage: `idea-discovery` (W1), refreshed for the Claude-backbone rerun.
Review status of every Type-B judgement below: `same-family / provisional` (ARIS rule: a Claude
reviewer can drive revisions but cannot acquit; a non-Claude verdict is still required before a
"submission-ready: yes").

## Literature landscape

Three families of LLM analog-design systems exist.

1. **Netlist or code generation with simulator feedback.** AnalogCoder (AAAI'25), AnalogCoder-Pro
   (TCAD'26), AnalogAgent (arXiv'26), SPICEPilot. The LLM writes sized netlists or PySpice code and
   repairs from error logs. Evaluation is mostly functional pass@k on nominal BPTM-45 or level-1
   models; quantitative multi-spec closure and PVT are not the endpoint.
2. **Retrieval of human topologies plus optimizer sizing.** AMSnet-KG (arXiv 2411.13560, TODAES'25)
   retrieves annotated topologies from a Neo4j knowledge graph built from textbook schematics and
   sizes them with Optuna BO under symmetry annotations; topology regeneration relabels a failed
   attempt as a solved example. Evaluation: two case studies (one op-amp spec, one comparator spec),
   SMIC 28 nm with Spectre, TT only, one run each, no baselines, no released method code.
3. **LLM-guided fixed-topology sizing.** ADO-LLM (ICCAD'24), Artisan (DAC'24), AnaFlow (ICCAD'25),
   AutoSizer (ICML'26, AMS-SizingBench 24 SKY130 circuits), GLOVA (DAC'25, variation-aware), ATLAS
   (ICCAD'26, topology-aware BO), AnalogScout and PVTSizing 2.0 (arXiv'26, PVT-efficient sizing),
   CRAFT (arXiv'26, LUT solver with HSPICE verification), NEMESIS2.0 (arXiv'26, equation surrogates).
   The LLM proposes raw W/L values, narrows bounds or seeds BO; PVT is either absent or handled by a
   fixed corner subset during search.

Gap shared by all three: the LLM never owns a *physical* action space that stays valid under
continuous search, and corner robustness is paid for by simulating every corner for every candidate
(or ignored).

## Ranked ideas (the adopted one first)

1. **Executable design-intent programs as the LLM's action space, closed against SPICE and PVT by a
   corner-exchange oracle (SPECTRA).** The LLM writes a sandboxed Python program over a few g_m/I_D,
   L, current and compensation variables; BSIM4 lookup tables turn intent into geometry; the program
   predicts its own metrics. The same idea lifts to frozen topologies (`lift()` maps intent to the
   template's raw variables). Failures produce four deterministic evidence channels. PVT closure is
   cast as a semi-infinite minimax problem and solved by an exchange method: search on a small active
   corner set, forecast inactive corners with a factorized process x temperature x supply shift
   model, and verify candidates corner by corner in forecast-risk order with early exit.
2. Retrieval-augmented topology selection with hindsight regeneration (the AMSnet-KG direction).
   Kept as a baseline (`amsgen`), not as our method: it inherits the topology library and cannot
   reason below the block level.
3. Learned surrogate sizing (NEMESIS/GFlow-SAEA direction). Rejected for a training-free paper; the
   corner-shift model is the only learned component and it is fitted online from the run's own
   simulations.

## Novelty verification (claims and closest prior work)

| Core claim | Closest prior work | Difference |
|---|---|---|
| LLM writes executable, self-predicting g_m/I_D sizing programs that compile to foundry netlists | CRAFT (LUT solver called by an agent), NEMESIS2.0 (LLM-written equations as surrogates), AnalogCoder (LLM writes PySpice) | The program *is* the design: its parameters are the search space, its predictions are diagnostic evidence, and it re-executes for every optimizer candidate so matching and bias ratios hold by construction |
| Intent lifting on frozen topologies | AutoSizer/LEDRO (LLM narrows raw bounds), AMSnet-KG (symmetry annotations) | A program maps a few physical variables to all raw template variables through LUTs; search never leaves the physically consistent manifold |
| Risk-ordered corner exchange with a factorized shift forecast | AnalogScout (full-corner cost), PVTSizing 2.0 (multi-PVT margins), GLOVA (variation-aware), classic worst-case corner methods, Blankenship-Falk exchange for semi-infinite programs | Budget-aware separation oracle that stops at the first failing batch, forecasts the 45-condition grid from main effects learned online, and charges every simulated condition to the shared budget |
| Benchmark with executable feasibility certificates (117 tasks, 12 families, 45-condition PVT) | AnalogGym, AMS-SizingBench, LOADBench, AnalogPortBench | Every task ships a re-simulated reference proving the spec is reachable, including all 45 corners for robust tasks |

Verdict: PROCEED (same-family / provisional). No published paper found that contains the combined
result; the named competitor reports neither baselines nor corner robustness.

## External critical review (to be run)

A fresh-context Fable 5.2 reviewer with the ARIS research-review prompt will read this file,
`refine-logs/EXPERIMENT_PLAN.md` and the code. Its raw response goes to
`review-stage/AUTO_REVIEW.md`.
