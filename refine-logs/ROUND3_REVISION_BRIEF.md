# Round 3 revision brief (all three manuscripts)

Inputs: the three Round 2 reviews (review-stage/round2_{icml,iccad,neurips}_reviewer.md), NARRATIVE_REPORT.md
(sections 2.1-2.8), refine-logs/CLAIMS_FROM_RESULTS.md, refine-logs/PREREGISTRATION.md (Addenda A-E), the macros in
paper/shared/c27_numbers.tex and the tables in paper/shared/tables/ (new: pvt_protocols.tex = SPECTRA under every
corner protocol, 3 seeds; protocol_study.tex now has TT-gated and five-corner columns). Every number through macros.

## Facts that change the text
1. Corner exchange is now compared with the strongest static protocol. SPECTRA, 35 robust tasks, seeds 0-2:
   exchange \PvtAblESpectraPvtsuccess{} vs industrial five-corner set \PvtAblEPvtClassicPvtsuccess{}
   (difference \PvtAblEPvtClassicDiff{} points, CI \PvtAblEPvtClassicDiffCI{}, p_H \PvtAblEPvtClassicP{}),
   TT-gated full verification \PvtAblEPvtTTGatePvtsuccess{}, fixed screening set \PvtAblEPvtFixedPvtsuccess{},
   full grid \PvtAblEPvtFullPvtsuccess{}. Lead with the five-corner set as the reference; mention the fixed set and
   the full grid as weaker protocols; say SPECTRA's fixed-set arm also ignored verified violations at inactive
   conditions (a handicap the five-corner and TT-gated arms do not have). Drop "doubles/quadruples" unless it is
   explicitly about the weak arms.
2. External rows (exploratory, seeds 0-1, macros \Proto<Row>{Exchange,Classic,TTGate,Fixed,Full}): TT-gated full
   verification is significantly worse than the exchange for every row tested; the five-corner set is within noise
   of the exchange (two rows lower, ADO-LLM-style higher, none significant). Wording: "the exchange matches the best
   static set without knowing which conditions bind, and beats gated or exhaustive checking for every row".
3. Why order hardly matters: failing designs fail a median of \MedianFailingConds{} of 44 conditions; the most
   frequent failing condition is \TopFailCond{} (\TopFailCondPct{} of failing designs) — hot, high supply — while
   the designer prior ranks low supply riskiest. Report this plainly (the prior is miscalibrated for this suite);
   credit early exit and the lazily grown active set, not the order or the guard band. Forecast evaluation (final):
   \CxForecastFirstFailFour{} vs \CxPriorFirstFailHeldFour{} simulations to the first failure after four
   observations — earlier, but without a closure effect.
4. "Level with" -> "not separated from", with the paired difference and CI: \FixAdoLlmDiff{} \FixAdoLlmDiffCI{},
   \FixGlovaDiff{} \FixGlovaDiffCI{} (end to end \EteDirectDiff{} \EteDirectDiffCI{}). Template-level test:
   ahead of seven rows on all tasks but of \TmplUnflaggedFixAhead{} without the \NHeldFlagged{} flagged tasks —
   state both. All-pairs: \AllPairsFixSeparated{} of \AllPairsFixPairs{} pairs separated.
5. Programs: the no-intent arm closes \FixAblThreeNoIntentClosure{} vs \FixAblThreeSpectraClosure{} (n.s.), so the
   top-group placement is not attributable to programs; what programs give is where closures happen
   (\SpectraClosedIntentPct{} inside the intent space) and interpretability. End-to-end ablation removes the
   lookup-table sizer (`lut.size`), not the program; seed 0 only; p_H 0.064.
6. End to end: the direct generator's lead is significant at task level (\EteDirectP{}), not at template level, and
   loses significance without the flagged tasks; opus closes the gap on one seed. Development-to-held-out reversal:
   v1 \VOneSpectraClosure{} vs \VOneDirectClosure{} (generator) -> held-out \EteSpectraClosure{} vs
   \EteDirectClosure{}.
7. Unfavourable secondary results get one main-text sentence each, details in the appendix: AnalogGym with the
   frozen filter (\GymRegexSpectraClosure{}) and SPECTRA's rank there; per-family deficits (op-amp, TIA, LDO);
   median units to close (\FixSpectraSimsSucc{} vs \FixAdoLlmSimsSucc{}); mismatch yield (\McSpectraYield{} vs
   \McAdoLlmYield{}, \McGlovaYield{}); sandbox secondary analysis (\SbxGained{} gained, \SbxLost{} lost of
   \SbxCells{}, no net effect).
8. Suites: Spearman \SuiteSpearman{} between held-out and AnalogGym closure; the leading row changes. Tasks closed
   by no row \FixClosedByNone{}, by every row \FixClosedByAll{}. Cost: \UsdHeldOut{} USD for the held-out matrices.

## Wording rules
- "pre-specified (committed before the suite was generated; dated addenda A-E; not deposited with a third party)";
  "internal review by LLM reviewers" for Round 1/2, never "external review".
- Abstract at most 6 sentences, none over ~45 words; conclusion 4-6 sentences; each experiment subsection opens with
  its purpose and closes with what it shows; no "X, not Y" more than twice per paper; no hedging boilerplate; no
  AI-sounding words. GLOVA-style is "an adaptive Gaussian search with one model call (the RL policy of GLOVA is not
  reproduced)" at first use. Do not claim generality beyond SKY130 analog sizing.
- Keep page limits (ICCAD 8 + refs, ICML 8 + refs/statements, NeurIPS 9); zero overfull boxes; no undefined refs.
