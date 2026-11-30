# Submission plan (2027)

The three manuscripts share one experimental record (the held-out suite, the nine re-implemented rows, Addenda A-F).
All three Round 3 internal reviewers flagged dual submission as a risk: the ICML and ICCAD papers lead with the same
result (lazy corner exchange against the five-corner set and TT-gated verification, and the Addendum F factorial),
and the NeurIPS paper reports the same protocol study as its headline. Every venue below forbids submitting
substantially the same work while it is under review elsewhere. Typical windows (check each 2027 call):
ICML submission late January, decisions early May; ICCAD submission mid April; NeurIPS submission mid May;
DAC submission mid November.

## Plan of record (adopted unless the authors decide otherwise)
1. **ICML 2027 (January): the method paper** (`paper/submission/spectra_icml2027.pdf`). Primary claim: lazy corner
   exchange as lazy constraint generation with a charged, early-exit oracle; the factorial identifies both parts.
2. **NeurIPS 2027 Evaluations & Datasets (May): the benchmark paper**
   (`paper/submission/spectra_bench_neurips2027_ed.pdf`). Primary claim: the certified held-out suite, the budgeted
   harness and the finding that the corner protocol changes which method leads. It must cite the ICML submission as
   anonymous concurrent work and upload it as supplementary material, and its text should present the corner
   protocol as an evaluation variable, not as the method contribution.
3. **ICCAD (EDA version): hold until the ICML decision.** The ICCAD 2027 deadline falls inside the ICML review
   period, so submitting both would put the same headline under two concurrent reviews. If ICML rejects, send the
   ICCAD version (`paper/submission/spectra_iccad2027.pdf`, full version with appendix as supplement) to the next
   EDA deadline after the decision (DAC 2028 or ICCAD 2028), updated with the ICML reviews. If you prefer the EDA
   venue for the method, swap steps 1 and 3: submit ICCAD 2027 in April and do not submit the method to ICML.

## Before uploading
- Anonymized archive: `bash scripts/make_supplementary.sh <out.tar.gz> --lite` (2.8 MB; code, tasks, certificates,
  aggregated results, macros and tables) for conference upload; the full archive (about 220 MB, with raw cells,
  model-response cache and lookup tables) for an anonymous hosting service. The script fails if any included file
  contains an identifying string. Add the hosting URL to the NeurIPS release section and checklist.
- Final framework figure: produce it from `docs/FIGURE_BRIEF.md` (prompt at the end) and replace
  `paper/shared/figs/framework.{pdf,png}`; the module names and insets must stay as in the brief.
- ICCAD: the submission build omits the appendix (`latexmk -pdf -usepretex="\def\SPECTRASUBMISSION{}" main.tex`);
  the default build with the appendix is the supplementary full version.
- Rebuild after any edit and check: 0 errors, 0 overfull boxes, 0 undefined references, main body within
  8 (ICML, ICCAD) or 9 (NeurIPS) pages.
