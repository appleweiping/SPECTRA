# Round 4 claims audit (ICML, ICCAD, NeurIPS)

Scope: factual consistency only, no style or venue fit. Sources checked: the PDFs in
`scratchpad/r4/final_023204/{icml2027,iccad2027,neurips2027}/main.pdf` (read with `pdftotext -layout`), the
LaTeX in `paper/<venue>/sections/*.tex` and `paper/shared/*.tex`, the macros in `paper/shared/c27_numbers.tex`, the
tables in `paper/shared/tables/`, and the JSON in `results/`: `h27_fix_summary`, `h27_e2e_summary`,
`h27_fixabl_{a,a3,p,p3,pE}_summary`, `h27_e2eabl_summary`, `h27_bb_*`, `h27_ag_fix*`, `factorial_f`, `protocol_study`,
`h27_analyses`, `h27_extra_numbers`, `h27_compute_totals` and `corner_forecast_eval_h27`. Where a JSON did not
settle a claim I also read `refine-logs/PREREGISTRATION.md`, `scripts/protocol_study.py`, `scripts/c27_numbers.py`
and `results/raw/`.

Every replacement uses macros for numbers. I kept seed labels ("seeds 0--2"), model names and definition
constants the way the sources already write them, because no macros exist for them. I edited no file except this
one and ran no git command.

## Summary

| Paper | Errors | Minor imprecisions |
|---|---|---|
| ICML | 3 | 9 (3 of them in shared files) |
| ICCAD | 3 | 16 (3 of them in shared files) |
| NeurIPS | 3 | 10 (3 of them in shared files) |

I count each shared-file finding once per paper that includes the file. All three papers include
`appendix_repro`, `appendix_limitations`, `appendix_factorial` and `appendix_impl`.

The three most serious errors:
1. **The compute totals are stale in all three papers.** `\NRunCells` (5,337), `\NLLMCallsTotal` (21,726), the
   token, unit and hour totals all predate the 210 cells of Addendum F. Yet the text says they cover the main,
   ablation and backbone matrices, and the USD figure next to them does include Addendum F.
2. **ICML calls end-to-end PVT closure a "co-primary endpoint" and claims significance on it.** The protocol makes
   PVT co-primary only on the fixed topology. NeurIPS says "secondary end to end".
3. **NeurIPS gets the pre-specification status of its analyses backwards.** It lists the template test, ranks
   and flagged-task sensitivity as pre-specified secondary analyses, and the USD cost as post hoc. The protocol
   says the opposite.

The remaining errors:
- The ICML protocol-study caption says "Holm over the nine external rows", but the family has ten rows.
- ICCAD says "only TPE ran all four static protocols", but SPECTRA did too.
- ICCAD says every cell runs seeds 0–2 on Sonnet.
- NeurIPS cross-references end-to-end flagged-task closures that it never reports.

---

## A. Shared files (they affect every paper that includes them)

### A1. ERROR: compute totals exclude Addendum F, while the text says they cover all main, ablation and backbone runs
- **Files and lines:**
  - `paper/shared/appendix_repro.tex:28` (all three papers)
  - `paper/shared/appendix_limitations.tex:21` (all three papers)
  - `paper/icml2027/sections/appendix.tex:106`
  - `paper/neurips2027/sections/appendix.tex:179`
  - `paper/neurips2027/checklist_filled.tex:117`
- **Current text:**
  - repro:28: "The held-out matrices (main, ablation and backbone runs; development, pilot, Monte Carlo, AnalogGym,
    sandbox re-run and external protocol-study runs, \path{H27_NAT*}, are not counted) comprise \NRunCells{}
    cells, \NLLMCallsTotal{} model calls, \NTokensTotal{} tokens and \NSimUnitsTotal{} condition units…"
  - limitations:21: "the held-out matrices used \NLLMCallsTotal{} calls and \NTokensTotal{} tokens."
  - ICML appendix:106: "The held-out matrices used \NRunCells{} cells, \NLLMCallsTotal{} model calls,
    \NTokensTotal{} tokens and \NSimUnitsTotal{} condition units in \NWallHoursTotal{} cell-hours."
  - NeurIPS appendix:179: "The main, ablation and backbone matrices on \benchH used \NRunCells{} cells, …"
  - NeurIPS checklist:117: "…the totals: \NRunCells{} held-out cells, …"
- **Why it is wrong:**
  - `results/h27_compute_totals.json` was written at 2026-11-29 22:35. It covers H27_{BB_E2E, BB_FT, E2E, E2EABL,
    FIX, FIXABL_A, FIXABL_P} and gives 5,337 cells and 21,726 calls.
  - `results/raw/` for those seven experiments now holds 5,547 cells and 23,008 calls.
  - The difference is exactly the 210 Addendum F cells and their 1,282 calls (`spectra_pvt_ttgate_ee` and
    `spectra_pvt_noee` in H27_FIXABL_P, run on 2026-11-30). The counts are 945 FIXABL_P cells now, against
    735 + 210.
  - `\UsdHeldOut` (959) does include those cells: `h27_analyses.json` "usd" has H27_FIXABL_P at 945 cells. The
    repro paragraph even says the cost covers "the ablation arms of Addenda D–F". The cells/calls/units sentence
    and the USD sentence therefore cover different sets of runs.
- **Fix:**
  - Preferred: re-run `scripts/aggregate_h27.py` to rebuild `h27_compute_totals.json`, then re-run
    `scripts/c27_numbers.py`. The sentences then stand unchanged.
  - If the totals are not regenerated, use these replacements:
    - repro:28: "The held-out matrices (main, ablation and backbone runs without the factorial arms of
      Addendum~F; development, pilot, Monte Carlo, AnalogGym, sandbox re-run and external protocol-study runs,
      \path{H27_NAT*}, are not counted) comprise \NRunCells{} cells, \NLLMCallsTotal{} model calls,
      \NTokensTotal{} tokens and \NSimUnitsTotal{} condition units, the verifier's simulations included."
    - limitations:21: "the held-out matrices without the factorial arms of Addendum~F used \NLLMCallsTotal{}
      calls and \NTokensTotal{} tokens."
    - ICML appendix:106: "The held-out matrices without the factorial arms of Addendum~F used \NRunCells{}
      cells, \NLLMCallsTotal{} model calls, \NTokensTotal{} tokens and \NSimUnitsTotal{} condition units in
      \NWallHoursTotal{} cell-hours."
    - NeurIPS appendix:179: "The main, ablation and backbone matrices on \benchH, without the factorial arms of
      Addendum~F, used \NRunCells{} cells, …". In the same paragraph, change "These totals exclude the
      corner-protocol study of external rows, the sandbox re-runs and the AnalogGym-derived matrices" to "These
      totals exclude the factorial arms of Addendum~F, the corner-protocol study of external rows, the sandbox
      re-runs and the AnalogGym-derived matrices".
    - NeurIPS checklist:117: "…the totals: \NRunCells{} held-out cells without the factorial arms of
      Addendum~F, …".

### A2. Minor: the sign is printed against the word "below" (`paper/shared/appendix_factorial.tex:17`)
- **Current text:** "It closes \FacFEEOnlyPvt{}, \FacFPromWithEarlyExitDiff{} points below the cell that also
  promotes failed conditions (\FacFPromEEPvt{})."
- **Why it is wrong:** `\FacFPromWithEarlyExitDiff` is "+13.3". All three PDFs print "37.1%, +13.3 points below"
  (PDF margin line numbers: ICML 1228, ICCAD 2078, NeurIPS 1199).
- **Replacement:** "It closes \FacFEEOnlyPvt{} against \FacFPromEEPvt{} for the cell that also promotes failed
  conditions, a promotion effect of \FacFPromWithEarlyExitDiff{} points."

### A3. Minor: "two constants … typed; none is copied by hand" (`paper/shared/appendix_repro.tex:20`)
- **Current text:** "Two constants in that file, the number of development templates and the number of
  exploration evaluations, are typed into the script; every result number is generated, and none is copied by
  hand into the manuscript."
- **Why it is wrong:**
  - `scripts/c27_numbers.py:180` also types `\NPVT{45}`.
  - `paper/shared/appendix_profiles.tex:4` hand-types a result count, "1.98\,V is the most frequently failing
    supply at 14 of the 15 corner--temperature pairs". The count is correct against
    `tables/failing_conditions.tex`, but it is typed.
  - The same claim appears at `paper/neurips2027/checklist_filled.tex:52` ("only the template count and the
    number of exploration evaluations are constants entered by hand").
- **Replacements:**
  - repro:20: "The number of development templates, the number of exploration evaluations and the size of the
    condition grid (\NPVT{}) are typed into the script as constants; every result number is generated, and
    none is copied by hand into the manuscript."
  - profiles:4: "1.98\,V is the most frequently failing supply at every corner--temperature pair except SS at
    $-40\,^\circ$C, where 1.62\,V fails slightly more often."
  - checklist:52: "only the template count, the number of exploration evaluations and the size of the
    condition grid are constants entered by hand".

### A4. Minor: "both repairs had been rejected" contradicts the paragraph above it (`paper/shared/appendix_impl.tex:62`)
- **Current text:** "the model's first program and both repairs had been rejected for the word \texttt{input}"
- **Why it is wrong:**
  - The same appendix (line 52) says SPECTRA "tests the first program and one repaired version … (a second
    repair is requested but not tested…)".
  - The code agrees with line 52: `spectra/agent/fixed_topology.py` `_plan_intent` loops `range(2)`, and the
    second repair is never probed.
- **Replacement:** "the model's first program and its tested repair had been rejected for the word
  \texttt{input}"

---

## B. ICML (`paper/icml2027`)

### Main body: errors

**B-E1. End-to-end PVT closure is called a co-primary endpoint.**
- **File and line:** `sections/results.tex:60`. Also `sections/setup.tex:9` and the Table 2 caption at
  `sections/results.tex:14`.
- **Current text:**
  - results:60: "On the co-primary PVT endpoint the generator (\EteDirectPvtsuccess{}, $p_{\mathrm{H}}$
    \EteDirectPvtP{}) and Gen+TPE (\EteGenTpePvtsuccess{}, \EteGenTpePvtP{}) are both significantly ahead of
    \sys (\EteSpectraPvtsuccess{})."
  - setup:9: "PVT closure of the robust tasks is a co-primary endpoint with its own Holm family."
  - caption, results:14: "…Holm-adjusted Wilcoxon $p$ for closure and for the co-primary PVT endpoint."
- **Why it is wrong:**
  - `refine-logs/PREREGISTRATION.md` "Primary endpoints" makes PVT success a co-primary sub-endpoint only of the
    fixed-topology track. The end-to-end track's only primary endpoint is closure.
  - NeurIPS (harness.tex:14 and its Table 2 caption) says "co-primary on the fixed topology and secondary end to
    end", and ICCAD setup.tex:12 also restricts it to the fixed topology.
  - The p values themselves are correct (`h27_e2e_summary` pvt_tests: holm 0.0418 and 0.0352).
- **Replacements:**
  - results:60: "On PVT closure of the robust tasks, a secondary endpoint end to end, the generator
    (\EteDirectPvtsuccess{}, $p_{\mathrm{H}}$ \EteDirectPvtP{}) and Gen+TPE (\EteGenTpePvtsuccess{},
    \EteGenTpePvtP{}) are both significantly ahead of \sys (\EteSpectraPvtsuccess{})."
  - setup:9: "PVT closure of the robust tasks is a co-primary endpoint on the fixed topology and a secondary
    endpoint end to end, each with its own Holm family."
  - caption, results:14: "…Holm-adjusted Wilcoxon $p$ for closure and for PVT closure (co-primary on the fixed
    topology, secondary end to end)."

**B-E2. The caption names the wrong Holm family.**
- **File and line:** `sections/appendix.tex:37` (caption of `tab:app-proto`).
- **Current text:** "…task-level wins/ties/losses and $p_{\mathrm{Holm}}$ over the nine external rows."
- **Why it is wrong:**
  - `scripts/protocol_study.py` adjusts over every row in `PAIRS`, and SPECTRA is one of them, so the family has
    ten rows.
  - The table prints a $p_\mathrm{Holm}$ for the SPECTRA row: `\ProtoSpectraPHolm` = 0.041, which is 9 × the raw
    0.0045.
  - `\ProtoGlovaPHolm` = 1.5e-04, which is 10 × the raw 1.53e-05. With nine rows it would be 1.4e-04.
  - ICCAD (`tab:proto`) and NeurIPS (`tab:protocol`) both say "ten rows".
- **Replacement:** "…task-level wins/ties/losses and $p_{\mathrm{Holm}}$ over all rows of the table, \sys
  included."

**B-E3.** The stale compute totals at `sections/appendix.tex:106` plus shared repro and limitations. See A1.

### Main body: minor imprecisions

**B-M1. "Only TPE ran all four static protocols."**
- **File and line:** `sections/results.tex:30`.
- **Current text:** "Only TPE ran all four static protocols."
- **Why it is imprecise:** The SPECTRA row of Table 9 (`tables/protocol_study.tex`) also has all four arms:
  12.9 / 27.1 / 28.6 / 42.9. The previous sentence has just cited SPECTRA's own TT-gated and full-grid arms.
- **Replacement:** "Among the external rows, only TPE ran every static protocol."

**B-M2. The seeds 0–1 $p_\mathrm{H}$ belongs to a different Holm family.**
- **File and line:** `sections/results.tex:24` and `sections/intro.tex:24`.
- **Current text:**
  - results:24: "On seeds 0--1 alone, the ablation seeds fixed before the runs, the same comparison gives
    \ProtoSpectraClassic{} against \ProtoSpectraExchange{} ($p_{\mathrm{H}}$ \ProtoSpectraPClassic{}), which is
    not significant."
  - intro:24: "not significant on seeds 0--1 alone, $p_{\mathrm{H}}$ \ProtoSpectraPClassic{}"
- **Why it is imprecise:**
  - On three seeds, the comparison is Holm-adjusted over SPECTRA's four static protocols.
  - `\ProtoSpectraPClassic` (0.594) is instead adjusted over the four rows of the exploratory study that ran the
    five-corner set (SPECTRA, ADO-LLM, GLOVA, TPE), from a raw p of 0.148.
  - The conclusion "not significant" is unaffected.
- **Replacements:**
  - results:24: "…($p_{\mathrm{H}}$ \ProtoSpectraPClassic{}, Holm over the rows of the exploratory study that
    ran the five-corner set), which is not significant."
  - intro:24: "not significant on seeds 0--1 alone, $p_{\mathrm{H}}$ \ProtoSpectraPClassic{} in the
    exploratory study"

**B-M3. The blanket statement of the sign convention.**
- **File and line:** `sections/setup.tex:9`.
- **Current text:** "Differences are in points, the other row or arm minus \sys, as in the tables."
- **Why it is imprecise:** Two tables use other conventions. Table 9 (`tab:app-proto`) gives "exchange minus fixed
  set", and Table 8 / the factorial appendix gives "the cell with the part minus the cell without it". Both are
  opposite in sign to "arm minus SPECTRA" for SPECTRA's arms.
- **Replacement:** "Differences are in points; in the comparison and ablation tables they are the other row or
  arm minus \sys, while the protocol study gives exchange minus fixed set and the factorial the cell with a part
  minus the cell without it."

**B-M4. The per-family list omits amplifiers.**
- **File and line:** `sections/results.tex:52`.
- **Current text:** "…and leads on mirrors, comparators, filters, VCOs and op-amp applications
  (\cref{app:families})"
- **Why it is imprecise:** `tables/families_fix.tex` has SPECTRA at 50 against GLOVA-style at 42 on amplifiers.
  The amplifier row is neither a tie nor a loss.
- **Replacement:** "…and leads on amplifiers, mirrors, comparators, filters, VCOs and op-amp applications
  (\cref{app:families})"

### Appendices: minor imprecisions

**B-M5. "Over the whole unit budget."**
- **File and line:** `sections/appendix.tex:106`.
- **Current text:** "ADO-LLM-style stays ahead of \sys over the whole unit budget on the fixed topology"
- **Why it is imprecise:** I recomputed the curve from `results/raw/H27_FIX` with the rule of
  `scripts/c27_figures.py`. At 10 units SPECTRA is at 1.7% and ADO-LLM-style at 0.6%; ADO-LLM-style leads from
  about 20 units on. ICCAD correctly says "over most of the budget".
- **Replacement:** "ADO-LLM-style stays ahead of \sys over almost the whole unit budget on the fixed topology"

**B-M6. The Table 11 caption names no Holm family.**
- **File and line:** `sections/appendix.tex:120` (caption of `tab:app-abl2`).
- **Current text:** "Columns as in \cref{tab:ablation,tab:cx}."
- **Why it is imprecise:** The right half (`pvt_mech.tex`) is adjusted over the pre-specified five-arm mechanism
  family. The $p_\mathrm{Holm}$ column of `tab:cx`, which the caption points to, is adjusted over the four static
  protocols.
- **Replacement:** "Columns as in \cref{tab:ablation,tab:cx}; the right half is Holm-adjusted over the
  pre-specified mechanism arms, as in \cref{tab:app-mech}."

**B-M7, B-M8, B-M9.** See the shared findings A2, A3 and A4.

### ICML appendix: claims spot-checked and found correct (20)
1. The five-corner and fixed-set definitions match `spectra/agent/fixed_topology.py` (classic5, fixed3).
2. The seeds 0–1 corner arms give $p_\mathrm{H}$ 0.018 and 3.1e-04 (`h27_fixabl_p_summary`).
3. Haiku: AnaFlow-style 54.2 > SPECTRA 52.5; no backbone difference is significant (`h27_bb_*`).
4. On AnalogGym, AutoSizer-, ADO-LLM- and AnaFlow-style close more, and Artisan-style closes the same. With the
   word filter, three rows are significantly ahead and SPECTRA is significantly ahead of ATLAS-style and CMA-ES
   only.
5. Sandbox re-run: 253 / 227 / 17 / 16 / 0.
6. Flagged tasks: 13 = 9 dominated ∪ 5 near v1 (all also dominated) ∪ 4 degenerate (`h27_analyses.separation`).
7. 4 tasks are closed by no row and 2 by every row; all-pairs separation is 16/45 fixed and 1/6 end to end.
8. Every value in the forecast table, and "earlier than the prior at every k" (`corner_forecast_eval_h27`).
9. Mismatch yields are 69.3 < 72.8/73.4/75.9 and > 63.5; paired gaps are all < 3 points; latch yields 7.7–9.3.
10. AnalogGym: 31 tasks = 16 nominal + 15 robust; 24 relaxed (15 + 9); 2 pilot topologies.
11. The timing of Addenda A–F matches `PREREGISTRATION.md`.
12. USD 959 is the sum of the H27_* and SBX costs in `h27_analyses.usd`; 1172 adds AG.
13. Development runs: 17/21 and 15/22. v1: 92.4% of 105, 83.2% of 101, 66.7% of 90, 83.2% of 95.
14. The fixed-topology per-family leaders and largest deficits (Schmitt −53, TIA −40, LDO −27), and the
    end-to-end ones (latch, Schmitt, TIA).
15. Cost: calls from 1.0 to 4.5; ADO-LLM-style 176 < 197 units; AnaFlow-style median 76.
16. Unfavourable results: no cards 62.1; no forecast 53.3; seeds 0–1 no guard 52.9 and no forecast 55.7; every
    end-to-end arm ≥ the full method.
17. Factorial: four simple effects, Holm over four, W/L 8/1, 14/3, 12/0, 8/5; units 265 → 223.
18. Failure profile: 1.98 V fails most at 14 of 15 pairs, with SS/−40 °C the exception (`failing_conditions.tex`).
19. "Eight coefficients per constraint" = 4 process + 2 temperature + 2 supply levels.
20. "Seventeen rules": `diagnose.root_causes` has 17 hypothesis rules.

Internal contradictions (ICML): B-E2, where the caption says nine rows and the table prints a SPECTRA
$p_\mathrm{Holm}$, and B-M1. Caption problems: B-E1 (Table 2), B-E2 and B-M6.

---

## C. ICCAD (`paper/iccad2027`)

### Main body: errors

**C-E1. "Only TPE ran all four static protocols."**
- **File and line:** `sections/experiments.tex:31`.
- **Current text:** "The full grid ran for \sys, AnaFlow-style and TPE and closes at most \ProtoSpectraFull{}
  (…); only TPE ran all four static protocols."
- **Why it is wrong:** This sentence and the one before it name SPECTRA among the rows that ran the full grid and
  TT-gating. In `tab:proto` the SPECTRA row has all four arms: 12.9 / 27.1 / 28.6 / 42.9.
- **Replacement:** "…; among the external rows only TPE ran every static protocol."

**C-E2. Wrong seed set and backbone claimed for every cell.**
- **File and line:** `sections/setup.tex:12`.
- **Current text:** "Every cell receives \BudgetCalls{} model calls and \BudgetSims{} condition units
  (\BudgetSimsRobustEte{} for robust end-to-end tasks), uses \texttt{claude-sonnet-5-5} (accessed in November
  2026, responses cached for replay; \UsdHeldOut{} USD for all \benchH matrices including the addenda,
  \UsdAll{} USD with AnalogGym) and runs seeds 0--2."
- **Why it is wrong:**
  - The end-to-end ablations run seed 0 only (`h27_e2eabl_summary` seeds [0]).
  - The backbone cells run seed 0 on Haiku and Opus (`h27_bb_*`).
  - The exploratory protocol study runs seeds 0–1 (`protocol_study.json`).
  - ICCAD's own §4.4 and §4.5 say "seed 0".
- **Replacement:** "Every cell receives \BudgetCalls{} model calls and \BudgetSims{} condition units
  (\BudgetSimsRobustEte{} for robust end-to-end tasks) and uses \texttt{claude-sonnet-5-5} (accessed in November
  2026, responses cached for replay; \UsdHeldOut{} USD for all \benchH matrices including the addenda,
  \UsdAll{} USD with AnalogGym), except the backbone study, which adds \texttt{claude-haiku-5-5} and
  \texttt{claude-opus-5-5}. The main matrices, the fixed-topology ablations and the corner protocols of \sys run
  seeds 0--2, the end-to-end ablations and the backbone study seed 0, and the exploratory study of the external
  rows seeds 0--1."

**C-E3.** The stale compute totals, through the shared repro and limitations files. See A1.

### Main body: minor imprecisions

**C-M1. The seeds 0–1 $p_\mathrm{H}$ belongs to a different Holm family.**
- **File and line:** `sections/experiments.tex:25`.
- **Current text:** "On seeds 0--1 alone it closes \ProtoSpectraClassic{} against \ProtoSpectraExchange{}
  ($p_{\mathrm{H}}=\ProtoSpectraPClassic{}$), so the gap is significant on three seeds but not on two."
- **Why it is imprecise:** The adjustment is over the four rows of the exploratory study that ran the five-corner
  set, not over SPECTRA's four static protocols (see B-M2).
- **Replacement:** "…($p_{\mathrm{H}}={}$\ProtoSpectraPClassic{}, Holm over the rows of the exploratory study
  that ran the five-corner set), so the gap is significant on three seeds but not on two."

**C-M2. The sign convention is unstated and opposite to the tables.**
- **File and line:** `sections/intro.tex:20` and `sections/experiments.tex:53`.
- **Current text:**
  - intro: "Random verification order is not significantly worse (difference \PvtAblThreeRandOrderDiff{}
    points, 95\% interval $\PvtAblThreeRandOrderDiffCI$)"
  - experiments:53: "The paired differences to ADO-LLM-style and GLOVA-style, the two strongest baselines, are
    $\FixAdoLlmDiff$ $\FixAdoLlmDiffCI$ and $\FixGlovaDiff$ $\FixGlovaDiffCI$ points."
- **Why it is imprecise:** The macros are SPECTRA minus arm (+7.6; −2.3 / +0.6). ICCAD's tables
  (`tab:app-cxvar`, `tab:pvt`) print variant minus SPECTRA, which gives −7.6 for random order. Neither sentence
  states its direction.
- **Replacements:**
  - intro: "Random verification order is not significantly worse (full method minus random order
    \PvtAblThreeRandOrderDiff{} points, 95\% interval $\PvtAblThreeRandOrderDiffCI$)"
  - experiments:53: "The paired differences \sys minus ADO-LLM-style and \sys minus GLOVA-style, the two
    strongest baselines, are $\FixAdoLlmDiff$ $\FixAdoLlmDiffCI$ and $\FixGlovaDiff$ $\FixGlovaDiffCI$ points."

**C-M3. The interval prints a signed zero.**
- **File and line:** `sections/intro.tex:20` and `sections/experiments.tex:27`.
- **Current text:** `$\PvtAblThreeRandOrderDiffCI$`, which the PDF renders as "[−0.0, +16.2]".
- **Why it is imprecise:** `h27_fixabl_p3_summary` randorder diff_ci is [−0.0, 0.1622], so the lower bound is
  zero.
- **Fix:** No text change. In `scripts/c27_numbers.py`, format a signed zero in DiffCI as 0.0, as ICML's `\nm`
  already does, and regenerate the macros.

**C-M4. p values in math mode render as "4.1𝑒 − 04".**
- **File and line:** `sections/experiments.tex:25` (twice) and `:31`.
- **Current text:** "($p_{\mathrm{H}}=\PvtAblEPvtTTGateP{}$)", "($p_{\mathrm{H}}\le\PvtAblEPvtFixedP{}$)" and
  "($p_{\mathrm{H}}\le\ProtoSpectraPFull{}$)".
- **Why it is imprecise:** The PDF prints "4.1𝑒 − 04", "8.9𝑒 − 04" and "1.2𝑒 − 04", which read as an expression.
- **Replacements:** "($p_{\mathrm{H}}={}$\PvtAblEPvtTTGateP{})", "($p_{\mathrm{H}}\le{}$\PvtAblEPvtFixedP{})"
  and "($p_{\mathrm{H}}\le{}$\ProtoSpectraPFull{})". Line 31 already uses this pattern for `\ProtoGlovaPHolm`.

**C-M5. "Leads only ATLAS-style and CMA-ES."**
- **File and line:** `sections/experiments.tex:79`.
- **Current text:** "and \sys leads only ATLAS-style and CMA-ES."
- **Why it is imprecise:** With the word filter SPECTRA is at 33.3 and also numerically leads AnalogCoder-style
  (30.1) and TPE (23.7). It is significantly ahead only of ATLAS-style ($p_\mathrm{H}$ 1e-4) and CMA-ES (0.029).
- **Replacement:** "and \sys is significantly ahead only of ATLAS-style and CMA-ES."

**C-M6. The template-level test is called "secondary".**
- **File and line:** `sections/setup.tex:12` and `sections/experiments.tex:53`.
- **Current text:** "a secondary sign-flip test permutes whole templates" and "The secondary template-level test
  puts".
- **Why it is imprecise:** `PREREGISTRATION.md` lists no template-level test. ICML calls it post hoc.
- **Replacements:** "a post hoc sign-flip test permutes whole templates" and "The post hoc template-level test
  puts".

**C-M7. The generator's corner check is said to follow its published loop.**
- **File and line:** `sections/setup.tex:10`.
- **Current text:** "the AnalogCoder-style generator checks every TT-passing netlist on the full grid, as in its
  published loop."
- **Why it is imprecise:** The shared `appendix_baselines.tex:41` says "Its published loop has no corner model, so
  we add none: a netlist that passes TT is simulated on all \NPVT{} conditions".
- **Replacement:** "the AnalogCoder-style generator, whose published loop has no corner model, checks every
  TT-passing netlist on the full grid."

**C-M8. The conclusion says the full-grid comparisons were added after the main analysis.**
- **File and line:** `sections/conclusion.tex:4`.
- **Current text:** "In comparisons added after the main analysis, its lazy corner exchange beats TT-gated and
  full-grid checking for every fixed-topology searcher that ran them"
- **Why it is imprecise:** SPECTRA's full-grid arm was pre-specified. The external full-grid arms come from
  Addendum D, written during the runs. Only TT-gating and the five-corner set came after the main analysis.
- **Replacement:** "In comparisons that include arms added after the main analysis, its lazy corner exchange
  beats TT-gated and full-grid checking for every fixed-topology searcher that ran them"

### Appendix: minor imprecisions

**C-M9. The degenerate op-amp application tasks are counted as 3 here and 4 elsewhere.**
- **File and line:** `sections/appendix.tex:95`.
- **Current text:** "op-amp applications, \NHeldAppSmallGain{} of whose tasks ask for degenerate closed-loop
  gains"
- **Why it is imprecise:** Line 81 of the same appendix counts \NHeldDegenerate{} (4) tasks with degenerate
  targets. The unity-gain non-inverting task H-opamp_app-00 is flagged as degenerate too
  (`h27_analyses.separation`).
- **Replacement:** "op-amp applications, \NHeldDegenerate{} of whose tasks have degenerate gain targets"

**C-M10. "In the generator's favour" refers to Gen+TPE.**
- **File and line:** `sections/appendix.tex:79`.
- **Current text:** "the unadjusted test against Gen+TPE gives $p=\EteGenTpeWilcoxonP{}$ in the generator's
  favour"
- **Why it is imprecise:** Elsewhere in ICCAD, "the generator" means the AnalogCoder-style row.
- **Replacement:** "the unadjusted test against Gen+TPE gives $p=\EteGenTpeWilcoxonP{}$ in Gen+TPE's favour"

**C-M11. "Once four conditions are known."**
- **File and line:** `sections/appendix.tex:131`.
- **Current text:** "so the forecast finds failures earlier than the prior once four conditions are known"
- **Why it is imprecise:** It is already earlier at k = 2: \CxForecastFirstFailTwo{} (3.2) against
  \CxPriorFirstFailHeldTwo{} (3.4).
- **Replacement:** "so the forecast finds failures earlier than the prior at every number of observed
  conditions, by more as more are observed"

**C-M12. "Random order is numerically lowest."**
- **File and line:** `sections/appendix.tex:39`.
- **Current text:** "Random order is numerically lowest (\PvtAblThreeRandOrderPvtsuccess{}) but not significant"
- **Why it is imprecise:** `tab:app-cxvar` also lists the fixed set at 25.7 and the full grid at 12.4, both lower.
- **Replacement:** "Among the order and guard-band arms, random order is numerically lowest
  (\PvtAblThreeRandOrderPvtsuccess{}) but not significant"

**C-M13. The verification-unit comparison mixes seed sets.**
- **File and line:** `sections/appendix.tex:39`.
- **Current text:** "per robust run it takes \VerUnitsProtoTTGateGlova{}, … under the five-corner set."
- **Why it is imprecise:** The `\VerUnitsProto*` values come from the H27_NAT* runs on seeds 0–1. The
  `\VerUnitsFix*` values come from H27_FIX on seeds 0–2. The sentence does not say so.
- **Replacement:** "per robust run on seeds 0--1 it takes \VerUnitsProtoTTGateGlova{},
  \VerUnitsProtoTTGateAdoLlm{} and \VerUnitsProtoTTGateTpe{} units for GLOVA-style, ADO-LLM-style and TPE,
  against \VerUnitsFixGlova{}, \VerUnitsFixAdoLlm{} and \VerUnitsFixTpe{} under exchange (seeds 0--2 of the
  main comparison), and \VerUnitsProtoClassicGlova{}, \VerUnitsProtoClassicAdoLlm{} and
  \VerUnitsProtoClassicTpe{} under the five-corner set."

**C-M14, C-M15, C-M16.** See the shared findings A2, A3 and A4.

### ICCAD appendix: claims spot-checked and found correct (17)
1. `tab:app-cxvar` is the pre-specified five-arm family (`h27_fixabl_p3_summary`).
2. Median units to close: no guard band 118 and random order 115, against 147.
3. Verification units: TT-gated 201 / 199 / 181; exchange 33 / 32 / 24; five-corner 19 / 28 / 15; SPECTRA's arms
   20 / 44 / 199.
4. Seeds 0–1: no intent and no polish both 56.8 against 63.6; fixed set 28.6 (0.018); full grid 12.9 (3.1e-04);
   no forecast 55.7 and no guard band 52.9, both above the full method.
5. Unadjusted p: AutoSizer-style 0.015, AnaFlow-style 0.040, CMA-ES 0.041 (raw `wilcoxon_p`).
6. End-to-end mean ranks: 2.53, 2.65, 2.86, 2.98.
7. Flagged-task counts: 5 / 9 / 4 out of 13, with overlap.
8. Per family: SPECTRA is best on six families; against the generator its largest end-to-end deficits are
   Schmitt −60, TIA −33 and latch −20.
9. Every end-to-end ablation arm closes more than the full method; the largest PVT difference is 54.3 against
   31.4.
10. Backbones: the smallest fixed-topology $p_\mathrm{H}$ is 0.098 (Sonnet); end to end 0.388 and 0.143.
11. AnalogGym with the word filter: 33.3% at 7.9 calls, against 48.4% at 4.2. PVT closure is at most 37.8% and no
    PVT difference is significant.
12. Sandbox re-run: 253 / 227 / 17 / 16.
13. Forecast ρ is 0.39 / 0.58 / 0.74, and the forecast is all zero in 71.8% of draws at k = 2.
14. Mismatch: 9 of 17 SPECTRA designs reach at least 90% yield.
15. End-to-end anytime curves: the generator leads at every point from 20 units, recomputed from raw cells.
16. USD: 125 fixed-topology and 228 end to end (`h27_analyses.usd`).
17. The addenda list (A–F) matches `PREREGISTRATION.md`.

Internal contradictions (ICCAD): C-E1 (the same paragraph and its table), C-E2 against §4.4–4.5, C-M7 (setup
against the baselines appendix), and C-M9 (appendix line 81 against line 95). Caption problems: none found. The
`tab:proto` caption correctly says "ten rows".

---

## D. NeurIPS (`paper/neurips2027`)

### Main body: errors

**D-E1. The pre-specification status of the analyses is reversed.**
- **File and line:** `sections/harness.tex:14`.
- **Current text:** "Secondary analyses are a template-level sign-flip test, mean task ranks with a bootstrap
  probability $P_1$ of ranking first, and every comparison without the flagged tasks. Added post hoc are an
  all-pairs task-level test, counts of tasks closed by no row or every row, the rank correlation between suites
  and the USD cost."
- **Why it is wrong:**
  - The secondary metrics in `PREREGISTRATION.md` are TT success, violation, sims and calls to success, tokens,
    **USD-equivalent cost**, wall time and mismatch yield.
  - The plan and Addenda A–F nowhere mention a template-level test, task ranks or a flagged-task sensitivity
    analysis. `EXPERIMENT_PLAN.md` has none either.
  - ICML (appendix.tex:211) lists those three as "Analyses not in the protocol" and calls USD "pre-specified".
    ICCAD (appendix.tex:20) calls USD "a pre-specified secondary metric".
- **Replacement:** "The plan names the USD-equivalent cost among its secondary metrics. Added post hoc are a
  template-level sign-flip test, mean task ranks with a bootstrap probability $P_1$ of ranking first, every
  comparison without the flagged tasks, an all-pairs task-level test, counts of tasks closed by no row or every
  row and the rank correlation between suites."

**D-E2.** The stale compute totals at `sections/appendix.tex:179`, `checklist_filled.tex:117`, and the shared
repro and limitations files. See A1.

### Appendix: errors

**D-E3. A cross-reference points to numbers the paper never reports.**
- **File and line:** `sections/appendix.tex:153`.
- **Current text:** "Without these \NHeldFlagged{} tasks the closure of every row is in Table~\ref{tab:findings}
  (fixed topology) and Section~\ref{sec:res-resolve} (end to end); \sys-min closes \SensEteSpectraMin{} end to
  end."
- **Why it is wrong:** §5.6 (`sec:res-resolve`) gives only fixed-topology closures without the flagged tasks.
  No NeurIPS section uses `\SensEteSpectra`, `\SensEteDirect`, `\SensEteGenTpe` or `\SensEteAmsGen`; §5.5 gives
  only `\SensEteDirectPHolm`.
- **Replacement:** "Without these \NHeldFlagged{} tasks the fixed-topology closure of every row is in
  Table~\ref{tab:findings}; end to end the reference agent closes \SensEteSpectra{}, the AnalogCoder-style
  generator \SensEteDirect{}, Gen+TPE \SensEteGenTpe{}, the AMSnet-KG-style row \SensEteAmsGen{} and \sys-min
  \SensEteSpectraMin{}."

### Main body: minor imprecisions

**D-M1. The seeds 0–1 $p_\mathrm{H}$ belongs to a different Holm family.**
- **File and line:** `sections/results.tex:39`.
- **Current text:** "On seeds 0--1 alone, as in Table~\ref{tab:protocol}, it closes \ProtoSpectraClassic{}
  against \ProtoSpectraExchange{} (\pH\ProtoSpectraPClassic), not a significant difference."
- **Why it is imprecise:** The adjustment is over the four rows that ran the five-corner set, and Table 3 does not
  show this p value (see B-M2).
- **Replacement:** "…(\pH\ProtoSpectraPClassic, Holm over the rows that ran the five-corner set), not a
  significant difference."

**D-M2. The backbone study's rows are counted two ways.**
- **File and line:** `sections/harness.tex:18` and `sections/results.tex:77`.
- **Current text:**
  - harness: "a backbone study repeats four rows with \texttt{claude-haiku-5-5} and \texttt{claude-opus-5-5} on
    seed 0."
  - results: "From Haiku to Opus closure rises for the three rows of the backbone study"
- **Why it is imprecise:** `tables/backbone.tex` has five rows: three fixed-topology and two end-to-end. The
  "four rows" and "three rows" counts contradict each other.
- **Replacements:**
  - harness: "a backbone study repeats the reference agent, AnaFlow-style and AutoSizer-style on the fixed
    topology and the reference agent and the AnalogCoder-style generator end to end with
    \texttt{claude-haiku-5-5} and \texttt{claude-opus-5-5} on seed 0."
  - results: "From Haiku to Opus closure rises for every fixed-topology row of the backbone study"

**D-M3. "Within 15% of it."**
- **File and line:** `sections/benchmark.tex:46`.
- **Current text:** "(\NHeldNearVOne{} of them also lie within 15\% of it on every shared target)"
- **Why it is imprecise:** For H-comparator-03 and H-filter-03, the close v1 task (comparator-02, D17) is not the
  one that dominates them (comparator-03, filter-05) (`h27_analyses.separation`).
- **Replacement:** "(\NHeldNearVOne{} of them also lie close to a v1 task on the same template on every shared
  target, not always the one that dominates them)"

**D-M4. "Ranks sixth and is behind" three rows.**
- **File and line:** `sections/results.tex:83`.
- **Current text:** "ranks sixth and is behind AutoSizer-, ADO-LLM- and Artisan-style"
- **Why it is imprecise:** Ranking sixth means five rows are ahead; AnaFlow-style (49.5) and GLOVA-style (44.1)
  are also above 33.3. Only the three named rows are significantly ahead.
- **Replacement:** "is significantly behind AutoSizer-, ADO-LLM- and Artisan-style and numerically behind
  AnaFlow- and GLOVA-style"

**D-M5. The interval prints a signed zero.**
- **File and line:** `sections/results.tex:43`.
- **Current text:** `\sgn{\PvtAblThreeRandOrderDiffCI}`, which the PDF renders as "[−0.0, +16.2]".
- **Fix:** Same as C-M3: a generator fix, no text change.

### Appendix: minor imprecisions

**D-M6. "The generator's lead" includes Opus, where the two rows tie.**
- **File and line:** `sections/appendix.tex:100`.
- **Current text:** "End to end the generator's lead is not significant on one seed with any backbone
  (\pH\BbEteHaikuDirectP, \BbEteSonnetDirectP{}, \BbEteOpusDirectP{})."
- **Why it is imprecise:** With Opus the generator does not lead: both close \BbEteOpusSpectraClosure{}.
- **Replacement:** "End to end neither the generator's lead with Haiku and Sonnet nor the tie with Opus is
  significant on one seed (\pH\BbEteHaikuDirectP, \BbEteSonnetDirectP{}, \BbEteOpusDirectP{})."

**D-M7. A row label does not match the arm.**
- **File and line:** `sections/appendix.tex:87` (caption of `tab:app-ablation`).
- **Current text:** "End-to-end arms use seed 0 and have no units column."
- **Why it is imprecise:** Panel (c) inputs `ablation_e2e.tex`, whose row reads "w/o intent programs". That arm
  keeps the program and disables `lut.size` (the text at line 81; `scripts/run_bench.py`
  `Config(use_intent=False)`). ICML relabels the row and ICCAD explains it in its caption.
- **Replacement:** "End-to-end arms use seed 0 and have no units column; in (c) the arm labelled ``w/o intent
  programs'' keeps the program and disables \texttt{lut.size}."

**D-M8, D-M9, D-M10.** See the shared findings A2, A3 (including `checklist_filled.tex:52`) and A4.

### NeurIPS appendix: claims spot-checked and found correct (16)
1. Every value in the suite-statistics table (`tab:app-suite`).
2. The reference agent trails the best row on six families; end to end it leads on op-amps and ties on mirrors.
3. The Holm families in the `tab:app-pvt` caption: (a) Addendum E, (b) seeds 0–1, (c) seeds 0–2; the SPECTRA
   fixed-set arm sits in the ten-row family.
4. The next most frequent failing conditions are also at 1.98 V: fs/sf/tt 125 °C 1.98 V at 72 / 68 / 64%.
5. Forecast first-failure ranks: 3.5 / 3.8, 3.2 / 3.4, 2.7 / 3.3, 2.1 / 2.8.
6. Mismatch yields, designs and the counts at or above 90% (11, 12, 9, 9, 6); paired values.
7. Closure route: 87% (94/108), 12% (13/108), 39% (34/88), 0.6% (1/177); AnalogGym 80% (36/45).
8. Backbone $p_\mathrm{H}$ for AnaFlow-style 1.000 / 0.267 / 1.000 and AutoSizer-style 0.185 / 0.098 / 1.000.
9. Crashes: one end-to-end backbone SPECTRA cell each with Haiku and Opus; one AG_FIX SPECTRA timeout; nothing
   else (`failures_and_verification`).
10. AnalogGym with the word filter: AutoSizer-style 1.4e-04, ADO-LLM-style 0.032, Artisan-style 0.046.
11. Flagged task IDs and gains: app-01/02/04 have |gain| between 0.001 and 0.03; app-00 has unity gain
    (`heldout_tasks.jsonl`).
12. Items (i)–(x) of the results against the reference agent.
13. AnalogGym: 24 / 15 / 9 relaxed; 1,023 cells (930 + 93).
14. USD 959 / 125 / 228 / 1172.
15. The rejection cost of at most r + 3 (b = 4).
16. Main body, §5.6: the four tasks closed by no row are H-amp-02, H-filter-04, H-opamp-00 and H-ref-02,
    recomputed from `results/raw/H27_FIX`.

Internal contradictions (NeurIPS): D-M2 (four against three backbone rows), D-E3 (a cross-reference to absent
numbers), and D-E1 against what ICML and ICCAD say about the same protocol. Caption problems: D-M7. The
`tab:protocol` caption is correct ("Holm over all ten rows").

---

## E. Main-body claims checked and found correct (all papers, for the record)

**Fixed topology** (`h27_fix_summary`):
- Closures: 61.0 / 63.3 / 60.5; ATLAS 28.2 is the lowest.
- SPECTRA beats three of nine rows: AnalogCoder <1e-6, ATLAS <1e-6, TPE 0.013. The other six have
  $p_\mathrm{H}$ 0.091–1.000.
- Differences: −2.3 [−11.9, +8.3] against ADO-LLM, +0.6 [−13.3, +17.5] against GLOVA. The AutoSizer interval
  [+2.2, +23.3] excludes zero at $p_\mathrm{H}$ 0.091.
- PVT closure: 51.4 / 52.4 / 50.5; SPECTRA is ahead of AnalogCoder (0.002) and ATLAS (0.008) only.
- TT success at 89.8% = closure with robust tasks scored at TT, since SPECTRA's robust TT success is 100%.
- Grid violation: GLOVA 0.208 is the lowest and ADO 0.464 the fourth highest.

**End to end** (`h27_e2e_summary`):
- Closures 37.9 / 50.8 / 48.0 / 43.5; against the generator $p_\mathrm{H}$ 0.015 and −13.0 [−23.3, −2.1].
- Gen+TPE: 0.098. PVT: 0.042 and 0.035. Template-level 0.921. Flagged-task sensitivity 0.209 (raw 0.070).

**Corner protocols** (`h27_fixabl_pE_summary`, `h27_fixabl_p3_summary`, `protocol_study.json`):
- Five-corner −10.5 [−17.9, −3.6] at 0.031, W/T/L 8/25/2. TT-gated 23.8 (4.1e-04) with 100% TT pass. Fixed set
  25.7 (8.9e-04). Full grid 12.4 (<1e-4) with 46.7% TT pass.
- Random order 43.8 (0.551); no forecast 53.3; no guard band 50.5.
- External rows: TT-gated is significant for all three rows that ran it, the full grid for both, the five-corner
  set for none ($p_\mathrm{H}$ ≥ 0.594).
- Against the fixed set: GLOVA goes from 20.0 to 52.9 (1.5e-04), moving from ninth to first. The other rows
  change by −11.4 to +12.9, none significantly. The external mean goes from 28.1 to 34.8.

**Factorial** (`factorial_f.json`): all four simple effects, their significance pattern, the interaction −4.8
(n.s.), the main effects and the units.

**Ablations:**
- Fixed-topology ablations on seeds 0–2 and 0–1: none significant.
- End to end on seed 0: no `lut.size` 50.8 against 32.2 (raw 0.013, $p_\mathrm{H}$ 0.064); no Refine 42.4 at 64
  units; adaptive 37.3.

**Backbones:** Opus ties at 72.9 / 72.9 with 207 against 86 units; the generator leads with Haiku and Sonnet.

**AnalogGym:** 48.4 against AutoSizer 64.5 (0.090); with the word filter three rows are significantly ahead.
Spearman 0.64 (p 0.047) over all rows and 0.21 over the 7 model-based rows, recomputed.

**Other:**
- All-pairs separation 16/45 and 1/6. The pairs ADO–AutoSizer, GLOVA–{ATLAS, AnalogCoder, TPE} and
  SPECTRA–{AnalogCoder, ATLAS} are correct.
- Template-level test: seven rows ahead on all tasks (≤ 0.018), two without the flagged tasks.
- Bootstrap first-rank probabilities 47 / 28 / 25%.
- Development reversal 92.4 against 83.2.
- Mismatch Monte Carlo values; the failure profile (590 designs, median 20, ff/125/1.98 at 77%).
- Corner-forecast ranks 3.5 / 3.8.
- The op-amp example targets in the ICML introduction (75 dB, 10 MHz, 56°, 290 µW, six more, polarity) match
  H-opamp-00.
