# Framework figure brief (Figure 1/2 of all three manuscripts)

This brief is for the image-generation pass. The figure must match the method as written in
`paper/iccad2027/sections/method.tex`. Every input image below is a real artifact from this
repository (simulator output, lookup table, benchmark task, program written during a run); none
is AI-generated, and none may be replaced by a generated picture.

## Canvas and style

- Full text width of a two-column paper: about 7.0 in x 2.6 in (aspect about 2.7:1). Export PDF
  (vector) plus a 600 dpi PNG.
- **White background.** No gradients, shadows, glow, 3-D bevels or glossy ("plastic") fills.
- Module boxes: rounded rectangles, 1.0 pt dark-grey (#4a4a4a) border, corner radius about 6 pt,
  white or very light tint fill (5-8% of the module accent colour). Same border and radius on every box.
- Accent colours (one per module, used for the icon and a thin top strip only):
  blue #257de0, orange #f47230, aqua #00b894, violet #6a4ce2, green #008a17, red #ec4647.
- Arrows: 1.0 pt dark grey, simple triangular heads; the repair loop arrow is dashed.
- Font: a sans-serif matching the paper (Linux Biolinum / Helvetica-like), 7-8 pt, sentence case.
- **Text on the figure is limited to the module names listed below** plus at most three
  one-word arrow labels (Edit, Refine, verify). All explanations belong in the caption.
- Icons: flat line icons, 1.0 pt stroke, one icon per module, each icon different; no icon may
  appear more than twice in the whole figure.

## Layout (left to right, one row with a feedback loop)

1. **Specification** (input). Icon: document/page. Embed `paper/figs/assets/spec_card.png`
   (a real held-out task specification, cropped to 3-4 lines).
2. **Design-Intent Program** (LLM). Icon: code brackets `{ }`. Embed
   `paper/figs/assets/program_snippet.png` (a real intent program excerpt from a run).
3. **gm/Id LUT Sizing + ERC**. Icon: table/grid. Embed `paper/figs/assets/lut_gmid_nfet.png`
   (real SKY130 BSIM4 gm/Id curves).
4. **SPICE Evaluation** (active corners). Icon: waveform. Embed `paper/figs/assets/bode.png`
   (real simulated AC response of a SPECTRA design).
5. **Four-Channel Diagnosis**. Icon: magnifier or stethoscope. Show four small stacked bars
   labelled only "1 2 3 4" (no words).
6. **Hierarchical Repair**. Icon: wrench. Two outgoing arrows labelled "Edit" (dashed, back to 2)
   and "Refine" (solid, into a small trust-region circle drawn next to 4).
7. **Lazy Corner Exchange** (placed below 4-6, spanning them). Icon: checkerboard.
   Embed `paper/figs/assets/corner_grid.png` (real 5 x 9 grid of pass/fail per process x
   temperature/supply condition recorded during one run) with a small arrow "verify".
8. **Verified Netlist** (output). Icon: shield with check mark. Embed
   `paper/figs/assets/netlist_snippet.png` (real SKY130 subcircuit excerpt).

## Legibility at print size
The draft's code and netlist insets are unreadable at column width (Round 3 review). Crop `program_snippet.png`
and `netlist_snippet.png` to their first three or four lines and the spec card to three lines, so that inset text is
at least 6 pt at the final 7.0 in width; keep the gm/Id and Bode insets as plots without axis-tick text if needed.
Cropping is allowed; editing the content is not.

## Checks before delivery

- Module names exactly: Specification; Design-Intent Program; gm/Id LUT Sizing + ERC; SPICE
  Evaluation; Four-Channel Diagnosis; Hierarchical Repair; Lazy Corner Exchange; Verified
  Netlist.
- The loop goes Diagnosis -> Repair -> (Edit) Program or (Refine) search around SPICE Evaluation;
  Corner Exchange sits between SPICE Evaluation and Verified Netlist.
- No icon repeated more than twice; no extra text; white background; identical borders.
- Nothing in the figure contradicts the method section (e.g. no "training", no "fine-tuning",
  no "dataset of reference circuits").

## Provenance of the embedded images

All insets in `paper/figs/assets/` are rendered by `scripts/make_figure_assets.py` from the held-out result
cell `results/raw/H27_FIX/spectra@claude-sonnet-5-5/H-opamp-02/s1.json` (SPECTRA, fixed-topology view, seed 1)
and its task in `data/bench/heldout_tasks.jsonl`: the task's specification text (`spec_card`), the intent
program the run wrote (`program_snippet`, lookup-table calls highlighted), the final netlist
(`netlist_snippet`), the differential AC response of that netlist re-simulated with the benchmark testbench
(`bode`, from `ac_dm.txt`), and the 45-condition pass map from the independent verifier with the run's final
active set outlined (`corner_grid`: 45/45 pass, 4 conditions simulated during search). `lut_gmid_nfet` is the
SKY130 nFET gm/Id table. `PROVENANCE.json` in the same folder records the exact inputs.

## Draft in the manuscripts

`scripts/make_framework_figure.py` draws a draft to this brief (vector PDF plus 600 dpi PNG in
`paper/shared/figs/framework.{pdf,png}`), which the ICCAD and ICML manuscripts include until the final
figure replaces it. The final figure may change the drawing but not the module names, the flow or the insets.

## Prompt for the image model (paste together with the six inset files)

Attach `spec_card.png`, `program_snippet.png`, `lut_gmid_nfet.png`, `bode.png`, `corner_grid.png` and
`netlist_snippet.png` from `paper/figs/assets/`, plus `paper/shared/figs/framework.png` as the layout reference, and send:

> Redraw the attached layout reference as a clean, publication-quality method overview figure for a two-column
> paper, 7.0 x 2.6 inches, white background. Keep the eight modules, their positions and the arrows of the
> reference exactly: Specification -> Design-Intent Program -> gm/Id LUT Sizing + ERC -> SPICE Evaluation ->
> Four-Channel Diagnosis -> Hierarchical Repair; a dashed arrow labelled "Edit" from Hierarchical Repair back to
> Design-Intent Program; a solid arrow labelled "Refine" from Hierarchical Repair to a small trust-region circle
> next to SPICE Evaluation; a double arrow labelled "verify" between SPICE Evaluation and Lazy Corner Exchange;
> Lazy Corner Exchange -> Verified Netlist. Place each attached image unchanged inside its module (spec card in
> Specification, program snippet in Design-Intent Program, gm/Id curves in gm/Id LUT Sizing + ERC, Bode plot in
> SPICE Evaluation, pass/fail grid in Lazy Corner Exchange, netlist in Verified Netlist); do not redraw, restyle or
> invent their content. Four-Channel Diagnosis shows four small horizontal bars numbered 1-4 and nothing else.
> Style: flat vector look; rounded rectangles with identical 1 pt dark-grey borders and corner radius; white or
> 5-8% tinted fills; one thin accent strip per module in blue #257de0, orange #f47230, aqua #00b894, violet
> #6a4ce2, green #008a17, red #ec4647; one flat line icon per module, all different; sans-serif text in sentence
> case. The only words allowed are the eight module names and the arrow labels Edit, Refine, verify. No
> gradients, shadows, glow, 3-D, glossy or plastic surfaces, no people, robots, brains or circuit-board
> textures, no decorative elements, no extra captions or titles.

Check the result against the list under "Checks before delivery" and that every inset is pixel-identical to its
source file; regenerate otherwise.

## Shipped figure (2026-11-30)
`paper/shared/figs/framework.{pdf,png}` (drawn by `scripts/make_framework_figure.py`) is the figure in all three
submission PDFs and satisfies every check above: white background; identical 1 pt dark-grey borders and corner radius
on every box; eight different flat line icons, each used once (document, braces, table, waveform, magnifier, wrench,
checkerboard, shield); the only text is the eight module names, the diagnosis channel numbers 1-4 and the arrow labels
Edit, Refine, verify; every inset is a real artifact of the held-out run recorded in `paper/figs/assets/PROVENANCE.json`
(no generated imagery); the code inset shows four lines so it stays legible at print size. A redraw from the prompt
above is an optional polish; it must keep the module names, the flow and the insets.
