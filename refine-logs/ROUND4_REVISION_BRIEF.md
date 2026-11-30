# Round 4 revision brief (all three manuscripts)

Inputs: the Round 3 reviews `review-stage/round3_{icml,iccad,neurips}_reviewer.md` (scores 3, 4, 5; every traced
number matched), this brief, the macros in `paper/shared/c27_numbers.tex`. Apply every concrete edit of your
venue's review unless this brief overrides it; keep the senior-author structure (NAME: title, 6-sentence abstract,
5-part introduction, purpose-first experiments, 4-6 sentence conclusion).

## Cross-paper decisions
1. **Post hoc disclosure.** The five-corner and TT-gated arms (Addendum E) were added after the main aggregation;
   the external-row protocol study (Addenda C-E) is exploratory. Say so wherever they are introduced in the main
   text, and in the abstract with a few words ("a five-corner set added after the main analysis"). Addendum F
   (factorial) was pre-specified before any of its cells ran but after the Round 3 internal review; say that.
2. **Two-seed result.** Next to the three-seed five-corner result (\PvtAblEPvtClassicPvtsuccess{} vs
   \PvtAblESpectraPvtsuccess{}, p_H \PvtAblEPvtClassicP{}) report the seeds 0-1 value from the protocol study
   (\ProtoSpectraClassic{} vs \ProtoSpectraExchange{}, p_H \ProtoSpectraPClassic{}) and say the effect is not
   significant on two seeds.
3. **Counts, not "every".** TT-gated was run for four rows (SPECTRA, GLOVA-style, ADO-LLM-style, TPE) and is
   significantly worse for all four (\ProtoSpectraPTTGate{}, \ProtoGlovaPTTGate{}, \ProtoAdoLlmPTTGate{},
   \ProtoTpePTTGate{}); the full grid for three fixed-topology rows (SPECTRA, TPE, AnaFlow-style; p_H
   \ProtoSpectraPFull{}, \ProtoTpePFull{}, \ProtoAnaFlowPFull{}); only TPE ran all four static protocols. Restrict
   these claims to fixed-topology searchers: end to end the direct generator, which checks every TT-passing
   netlist on the full grid, has the highest PVT closure.
4. **Name.** "five-corner set" or "supply-extreme five-corner set", not "industrial" (no citation).
5. **Order.** Random order costs \PvtAblThreeRandOrderDiff{} points (interval \PvtAblThreeRandOrderDiffCI{}, n.s.):
   "no significant effect; an effect of the size of the five-corner gap cannot be excluded". Do not write "no
   effect" or "does not matter".
6. **Mechanism (Addendum F).** See the section below; replace "we credit early exit and the lazily grown active
   set" by what the factorial shows.
7. **Fixed topology.** "beats three of nine baselines and is not separated from the other six, including the two
   strongest"; drop "top group" unless defined, and drop "is where closures happen" as a benefit (it follows from
   the design).
8. **Positioning.** Lazy corner exchange is the classical exchange/cutting-plane idea combined with early-exit
   checking; cite and contrast adaptive capping (`hutter2009paramils`), racing (`lopez2016irace`), successive
   halving/Hyperband (`li2018hyperband`), exchange methods (`blankenship1976infinitely`, `mutapcic2009cutting`) and
   variation-aware design flows (`mcconaghy2013variation`). The difference: each check is a charged simulation, the
   constraint set is fixed and finite, and the candidates come from a model-written program.
9. **Mismatch yield.** Unpaired means differ by family mix; on designs both rows closed SPECTRA is within three
   points (\McCommonAdoLlmSpectra{} vs \McCommonAdoLlmRow{}); latches yield \McLatchYieldMin{} to
   \McLatchYieldMax{} for every row (never "8.3% for every row").
10. **Supply profile.** 1.98 V is the most frequently failing supply at 14 of 15 corner-temperature pairs (exception:
    SS at -40 C); never "nominal fails least at every temperature".
11. **Suites.** Spearman \SuiteSpearman{} (p \SuiteSpearmanP{}) over all rows, \SuiteSpearmanModelRows{} over the
    \SuiteNModelRows{} model-based rows: the transfer of the ranking rests on the rows without model calls.
12. **Model-response cache.** The CLI call replaces the default system prompt and disables every tool
    (`--tools ""`); the CLI still adds a short environment note. \NCacheToolMarkup{} of \NCacheResponses{} cached
    responses contain tool-call markup as plain text (\NCacheScratchpad{} mention a scratchpad path); nothing is
    executed. State this once (NeurIPS main text or appendix; ICML/ICCAD appendix).
13. **Style.** Delete the one-sentence recap paragraph that ends each results subsection; never repeat the same
    claim in intro, results and conclusion with the same words; no aphorisms ("determines how it closes rather than
    how often"); bold run-in headings are topics, not findings; no "industrial", "every row tested", "top group".
    Use `$-$` for minus signs in text.
14. **Tables.** One sign convention per table, stated in the caption ("variant minus full SPECTRA"); when the same
    comparison appears in two Holm families, say so in the caption.

## Venue-specific must-fix items
- ICML: the conclusion must end on page 8 (now three lines over); Monte Carlo rows are SPECTRA, ADO-LLM-, GLOVA-,
  AnaFlow- and AutoSizer-style (not "the five rows with the highest closure"); Early-exit factor sentence in the
  method (b=1 vs batches of b).
- ICCAD: USD scope (use \UsdHeldOut{} for all H27 matrices including addenda, and \UsdAll{} with AnalogGym);
  keep 8 pages.
- NeurIPS: fix the seven mismatches of the review (Holm over ten rows in Table 3; "does not separate them from the
  next four" is false; "three rows run under every static protocol" -> only TPE; latch yield; `--baseline-pvt
  fixed3` / `--sandbox-check ast` printed with spaces; 253 sandbox cells are a superset of the affected cells;
  supply profile), the 2026 footer, minor items 2-15 of the review.

## Addendum F result (complete: 210/210 new cells, no crash)
2x2 factorial, SPECTRA, 35 robust tasks, seeds 0-2, no guard band in any cell; pre-specified before any cell ran
(after the Round 3 internal review). PVT closure (mean units): promotion+early exit \FacFPromEEPvt{}
(\FacFPromEEUnits{}), early exit only \FacFEEOnlyPvt{} (\FacFEEOnlyUnits{}), promotion only \FacFPromOnlyPvt{}
(\FacFPromOnlyUnits{}), neither (TT-gated) \FacFNeitherPvt{} (\FacFNeitherUnits{}). Simple effects, Holm over four:
- early exit without promotion \FacFEarlyExitNoPromDiff{} points \FacFEarlyExitNoPromCI{}, p_H \FacFEarlyExitNoPromP{} (W/L \FacFEarlyExitNoPromWL{});
- early exit with promotion \FacFEarlyExitWithPromDiff{} \FacFEarlyExitWithPromCI{}, p_H \FacFEarlyExitWithPromP{} (n.s.);
- promotion without early exit \FacFPromNoEarlyExitDiff{} \FacFPromNoEarlyExitCI{}, p_H \FacFPromNoEarlyExitP{};
- promotion with early exit \FacFPromWithEarlyExitDiff{} \FacFPromWithEarlyExitCI{}, p_H \FacFPromWithEarlyExitP{}.
Secondary (unadjusted): main effect of early exit \FacFMainEarlyExitDiff{} (p \FacFMainEarlyExitP{}), of promotion
\FacFMainPromDiff{} (p \FacFMainPromP{}), interaction \FacFInteractionDiff{} \FacFInteractionCI{} (n.s.).
**Reading (use this):** both parts contribute and add up roughly independently. Promoting failed conditions into
the search raises PVT closure whether or not verification exits early; early exit raises it significantly when
the active set is static and adds a further, not significant \FacFEarlyExitWithPromDiff{} points on top of
promotion. Searching at TT with early-exit verification but no promotion (the "cheaper early search" alternative
raised by the reviewers) closes \FacFEEOnlyPvt{}, \FacFPromWithEarlyExitDiff{} points below the exchange
(p_H \FacFPromWithEarlyExitP{}). This replaces every untested attribution; the factorial has no guard band, so
it does not speak to the guard band (whose own ablation shows no significant effect).
Where to put it: a shared appendix `paper/shared/appendix_factorial.tex` (label `app:factorial`, ICML agent writes
it; table `\input{../shared/tables/pvt_factorial}` = PVT closure % with mean units in parentheses) and one or two
main-text sentences in each paper's corner-exchange section (ICCAD: also the abstract's mechanism sentence and the
conclusion; ICML: the contribution bullet on lazy corner exchange; NeurIPS: one sentence in the protocol section).
