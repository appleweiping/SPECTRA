# Competitor digest: arXiv 2411.13560 (AMSnet-KG / AMSgen)

## 0. Identity
- **Title:** *AMSnet-KG: A Netlist Dataset for LLM-based AMS Circuit Auto-Design Using Knowledge Graph RAG* (the TODAES version writes "Auto-design").
- **Authors (12):** Yichen Shi\* (EIT Ningbo; SJTU in the final version), Zhuofu Tao\* (UCLA), Yuhao Gao (BTD Inc.), Tianjia Zhou, Cheng Chang, Yaxing Wang (spelled "Yaxin" in the final version), Bingyu Chen, Genhao Zhang (all UCLA), Alvin Liu (BTD Inc.), Zhiping Yu (Tsinghua), Ting-Jung Lin (EIT Ningbo), and Lei He (UCLA, corresponding author). \*Equal contribution.
- **arXiv:** v1, 7 Nov 2024. Categories: cs.AI, cs.AR, cs.ET, eess.SP. There is only a v1.
- **Final venue (confirmed):** **ACM Transactions on Design Automation of Electronic Systems (TODAES), Vol. 30, Issue 6, Article 94, pp. 1–37.** DOI 10.1145/3736166. Received 2024-10-01, accepted 2025-04-30, published online 2025-10-18, issue dated Nov 2025. Sources: Crossref metadata and the University of Nottingham Ningbo research portal. It is a journal paper, not DAC or ICCAD. The final version has 51 references versus 37 in arXiv, so the related work was probably expanded. I could not get the TODAES full text past the ACM Cloudflare check, so I cannot say whether experiments were added.
- **Lineage:** this paper builds on AMSnet 1.0 (arXiv 2405.09045; my unverified recollection is that it appeared at the IEEE LLM-Aided Design workshop, LAD 2024). AMSnet 2.0 (arXiv 2505.09155, 2,686 circuits, Spectre netlists) came after it. All three come from the Lei He group.

## 1. Problem, pipeline, and components
**Problem.** The paper argues that LLMs hallucinate when they write AMS netlists directly, because public SPICE data is scarce. Fig. 2 shows GPT writing a 5T-OTA netlist with missing nodes and wrong terminals. The same model describes the building blocks correctly. The authors therefore use the LLM for **design strategy**, meaning a description at the block level, and take the **topology** from a curated knowledge graph of human-drawn circuits.

**A. AMSnet-KG construction (Sec. 3)**
1. *Data collection:* schematic images come from textbooks (Fig. 3 shows Razavi's book) and from papers gathered by a web crawler. A semi-supervised object detector (YOLOv8) finds the schematics on each page.
2. *Component detection:* a single template per component type and orientation is matched (OpenCV `TM_CCOEFF_NORMED`, tolerance 0.75–0.85). A detector is then trained on the template-matched labels. Subcircuit symbols such as op-amp triangles are labeled by hand, and GPT-4 identifies their pins (Fig. 4). Reported recall: **97%**.
3. *Net detection:* a BFS over wire pixels starts at each bounding-box edge, and each cluster becomes a net. There are four cases. A cluster with one component has no connection. A cluster with two components is a connection. An odd cluster larger than two is flagged for manual repair, because a junction dot was probably omitted. An even cluster larger than two is treated as crossing wires: a 2-D convolution finds the densest point, an "intersection" pseudo-component is inserted there, and the grouping repeats. Pin order (D, G, S, B) comes from angle ranges around oriented boxes. Reported net-labeling accuracy: **96%**, with errors corrected by hand.
4. *Annotation (Sec. 3.3, Fig. 8):* **local** annotations are hand-labeled. They cover net roles (input, bias, output), building-block groupings, and **sizing constraints**: symmetry and equal or ratioed W/L, which the paper calls "expert insights". **Global** annotations are produced by a multimodal LLM from the schematic plus the text around it in the source. They are key-value pairs such as `{gain: high}` and `{load: current mirror}`, stored as JSON.
5. *Knowledge graph (Sec. 3.4, Fig. 9):* built in Neo4j. Entities are either strings or circuit objects (schematic, netlist, bounding boxes, net marks, local annotations). Relations are strings, and equivalent annotations are merged. Testbenches (DM gain, CM gain, and so on) are nodes in the same graph.
6. *Size:* AMSnet holds 894 circuits. **The paper never says how many circuits are in the KG subset.** It only lists the categories: op-amps, comparators, bandgaps, LDOs, and ADCs, plus their testbenches.

**B. AMSgen flow (Sec. 4, Fig. 10).** The loop is: Spec → (LLM) design strategy → (LLM) extract triplets → KG-RAG retrieval → assemble circuit and testbench → BO sizing → "Meet spec?" → if no, regenerate the topology.
1. *Strategy generation (Sec. 4.1, Fig. 11):* one prompt combines in-context learning and chain-of-thought. The few-shot example is a different circuit class on purpose, so that its numbers don't leak: an op-amp request gets a comparator example and the reverse. The prompt structure is Requirements → Analyses (per-constraint chain-of-thought) → Circuit structure.
2. *Triplet extraction (Fig. 12):* a second LLM call with a few-shot example turns the strategy into `<{}, relation, object>` triplets, for example `<{}, input, differential input pair>` and `<{}, load, PMOS current mirror>`. These become Cypher `MATCH (node:circuit{input:'Differential'}) RETURN node ORDER BY ...` queries, which replace embed-and-rerank. If several topologies match, a third LLM call breaks the tie (Fig. 31: strong-arm versus double-tail, and it picks strong-arm).
3. *Assembly:* sub-blocks are joined by **matching net-name annotations**, for example first-stage `Vout` to second-stage `Vin`. Testbenches attach the same way.
4. *Constraint-augmented sizing (Sec. 4.2, Alg. 1):* the paper maximizes FoM(x) subject to g_j(x) ≤ 0 (Eq. 1). The FoM is a weighted sum of capped, min-max-normalized metrics (Eq. 2):
   `FoM = Σ_i w_i · (min(f_i(x), f_i^bound) − f_i^min) / (f_i^max − f_i^min)`.
   Here f^min and f^max come from an initial random sample of 100 simulations. BO is "GP + EI" (Appendix A, Eqs. 6–10) and is implemented with **Optuna**. The paper does not name the sampler, and Optuna's default is TPE, not a GP. The local annotations tie symmetric devices together, which cuts the dimension: **19→15** (initial op-amp), **27→19** (regenerated op-amp), **22→10** (comparator).
   - Op-amp FoM (Eq. 4) has capped terms for gain (80 dB), CMRR, and PSRR, a term in log10(GBW) capped at 7, and a penalty of −|PM − 60°| / range.
   - Comparator FoM (Eq. 5) is the negated sum of log-scaled offset (floor −4), delay (floor −9), and power (floor −4).
5. *Topology regeneration (Sec. 4.3):* the key idea. The failed design is **relabeled in hindsight** as a successful few-shot example: "I wanted 66.21 dB gain and 319 MHz GBW, and I got circuit A". The prompt then asks again with the real spec (80 dB). The LLM now has a quantitative anchor for this technology and moves to a higher-gain topology. The loop repeats until the spec is met or every topology has been tried ("label as impossible").

## 2. Benchmarks
- **No benchmark suite.** There are **2 case studies, each with 1 spec**:
  - **Op-amp:** Gain > 80 dB, CMRR > 80 dB, PSRR > 80 dB, GBW > 10 MHz, PM > 60°, C_L = 100 pF. The LLM prompt in Fig. 19 leaves out C_L.
  - **Comparator:** f_s = 1 GHz, V_os < 100 µV, t_pd ≤ 1 ns, P ≤ 100 µW.
- **Topologies produced:** a two-stage Miller op-amp (5T first stage, CS second stage, RC Miller compensation, bias), regenerated as a telescopic-cascode first stage plus the same CS stage. The comparator is a strong-arm latch.
- **Technology:** SMIC 28 nm, which is proprietary. Ranges: L ∈ [30 nm, 1 µm], W ∈ [100 nm, 3 µm], fingers ∈ [1, 100].
- **Simulator:** Cadence Spectre, which is commercial.
- No power or area spec for the op-amp. Only TT/nominal is simulated: no PVT, no Monte Carlo, no layout or parasitics.

## 3. Baselines
- **Zero external baselines.** The only comparison is an internal ablation: BO with local annotations versus BO without them, on each topology.
- The paper cites the following but does not compare against them:
  - Artisan (DAC 2024)
  - AnalogCoder (arXiv 2405.14918, later AAAI 2025)
  - LADAC (Authorea preprint, 2024)
  - ADO-LLM (arXiv 2406.18770, later ICCAD 2024)
  - KATO (arXiv 2404.14433)
  - GCN-RL (DAC 2020)
  - tSS-BO (DATE 2024)
  - sparse-GP BO (DATE 2020)
  - D3PBO (TODAES 2024)
- There is no comparison with plain GPT-4 netlist generation, with an embedding RAG, or with a random or template topology library.

## 4. Metrics, seeds, budgets, statistics
- **Metric:** the custom FoM (Eqs. 2, 4, 5) and the raw performance values. "Success" is judged by eye against the spec row.
- The normalization range comes from 100 random samples **per topology**, so FoM values cannot be compared across topologies. The paper compares them anyway (3.40 vs 3.60).
- No success rate, pass@k, simulations-to-success, wall-clock time, token count, or cost.
- **Seeds/trials: 1 run per configuration.** No error bars, no repeated LLM sampling, no statistical tests.
- **Budget:** a cap of 2000 simulations per sizing run, with 100 initial samples. Fig. 14 shows trajectories over 0–2000 iterations.
- LLM calls are not reported. From the transcripts, I count about 2 per topology plus 1 tie-break: roughly 4 for the op-amp across two topologies and 3 for the comparator.
- **LLM:** GPT-4 only. There is no backbone comparison, no temperature setting, and no model version.

## 5. Results
**Table 1 (op-amp; FoM, gain dB, GBW Hz, CMRR dB, PSRR dB, PM °):**
| Row | Topology | BO constraint | FoM | Gain | GBW | CMRR | PSRR | PM |
|---|---|---|---|---|---|---|---|---|
| Spec | | | – | 80 | 1e7 | 80 | 80 | 60 |
| (a) | 2-stage | w/o local annotations | 2.73 | 60.06 | 3.91e7 | 17.15 | 34.47 | 73.15 |
| (b) | 2-stage | w/ local annotations | 3.40 | 66.21 | 3.19e8 | 54.20 | 69.82 | 63.63 |
| (c) | 2-stage high-gain | w/o local annotations | 2.55 | 45.95 | 5.05e7 | 20.62 | 59.89 | 63.24 |
| (d) | 2-stage high-gain | w/ local annotations | **3.60** | 80.85 | 1.43e7 | 99.04 | 91.76 | 60.48 |

Row (d) meets every spec. Rows (a), (b), and (c) fail.

**Table 2 (strong-arm comparator):**
| Row | BO constraint | FoM | V_os (V) | t_pd (s) | Power (W) |
|---|---|---|---|---|---|
| Spec | | – | 1e-4 | 1e-9 | 1e-4 |
| (a) | w/o local annotations | 1.61 | 7.98e-4 | 5.81e-10 | 3.42e-4 |
| (b) | w/ local annotations | 2.89 | 3.50e-5 | 1.19e-11 | 8.84e-5 |

Row (b) meets every spec.

**Ablation:** local-annotation constraints converge faster and reach a higher final FoM in all 3 BO pairs (Figs. 14, 16, 18). The run without constraints on the regenerated op-amp "did not produce an acceptable design" within 2000 iterations.

**Other experiments:** Fig. 2 is a qualitative example of a vanilla LLM failing. The dataset pipeline reports 97% recall and 96% net accuracy. The appendix (Figs. 19–31) gives full LLM transcripts. There is no efficiency study, generalization study, scaling study, or backbone comparison.

## 6. Paper structure and presentation
- **arXiv:** 34 pages in the ACM "manuscript" acmart template, single column, letter size. Pages 1–18 are the body, 19–20 the references (37 entries), and 21–34 the appendices. **TODAES:** 37 pages, 51 references.
- **Sections:**
  - 1 Introduction
  - 2 Related Work (2.1 Analog Circuit Dataset; 2.2 ML for AMS Design; 2.3 Sizing)
  - 3 AMSnet-KG Construction (3.1 Data Collection; 3.2 Netlist Generation from Schematic Image; 3.3 Circuit Annotation; 3.4 KG Construction; 3.5 Dataset Summary)
  - 4 AMSgen (4.1 Topology Selection via KG-RAG; 4.2 Constraint-Augmented Sizing, including 4.2.1 Problem Formulation; 4.3 Topology Regeneration)
  - 5 Experiments (5.1 Setup; 5.2 Op-amp case study, split into 5.2.1 selection, 5.2.2 sizing, 5.2.3 regeneration; 5.3 Comparator case study, split into selection and sizing)
  - 6 Conclusions and Discussions
  - Appendix A: BO, GP, and acquisition-function background
  - Appendix B: complete LLM conversations
- **Figures (31):**
  - **Fig. 1 (framework / teaser).** Wide and mostly white, with thin black boxes. *Left:* a stack of schematic thumbnails feeds an "AMSnet dataset" cylinder, and a dotted zoom opens a box with three panels: (a) netlist as stacked **light-blue** cards of SPICE text, (b) annotation as stacked **pale-yellow** cards of JSON, and (c) a small knowledge graph with **blue and yellow circle nodes**. *Right:* a vertical stack of white boxes, specifications → design strategy → circuit component retrieval and assembly → sizing, with side arrows labeled "generate triplet" and "KG-RAG".
  - Fig. 2: vanilla LLM versus block description. A red dashed box with a red ✗ sits next to a green dashed box with a green ✓.
  - Fig. 3: dataset construction pipeline. An orange "manual collection" panel shows a textbook cover, a blue "web crawler" panel shows paper pages, and steps (a)–(d) run left to right with pink component tags.
  - Fig. 4: GPT-4 pin identification, an orange callout.
  - Figs. 5–7: net-grouping, intersection, and pin-ordering diagrams.
  - Fig. 8: labeling and JSON.
  - Fig. 9: small KG example.
  - **Fig. 10 (method pipeline).** A one-row flowchart: a green "Spec" box, orange "Design strategy" and "Extract triplet" boxes **each with an OpenAI logo**, then "KG-RAG", "Assemble circuit and testbench", "Sizing", a **yellow "Meet specification?" diamond**, and a green "Sized topology" box, with a "Topology regeneration" arrow looping back.
  - Fig. 11: prompt template. Rounded boxes carry dark "Prompt" and "Few-Shot ICL" tabs, and placeholders are colored: orange [CIRCUIT TYPE], gold [TECH NODE], blue constraints, green chain-of-thought.
  - Fig. 12: triplet conversation.
  - Figs. 13 and 15: retrieved blocks on pastel backgrounds (bias orange, first stage blue, Miller yellow, second stage green), the assembled circuit with dashed colored outlines, purple dashed connection arrows, and color-matched symmetric transistors.
  - Figs. 14, 16, and 18: FoM-versus-iteration curves, two lines each (with and without local annotations).
  - Fig. 17: strong-arm schematic.
  - Figs. 19–31: transcripts.
- **Tables:** only 2.
- **Equations:** 10, plus Algorithm 1.
- **Writing quality is weak:**
  - Template leftovers in the arXiv version: "Make sure to enter the correct conference title from your rights confirmation emai", 2018, Woodstock NY, and a DOI of XXXXXXX.
  - Typos: "Datset", "Disscussions", "Telescpoic", "verion".
  - A duplicated reference (Sağlican and Afacan 2023).
  - Fig. 7 is cited where Figs. 5 and 6 are meant.
  - **Appendix B.2 ("Opamp Regenerated Design") Figs. 23–24 are copies of the comparator conversation (Figs. 27–28).** The paper's own key regeneration prompt never actually appears.
  - The text says the regenerated FoM is "almost zero, indicating that we met every design goal", but Table 1 reports 3.60.

## 7. Weaknesses a reviewer would attack, and where SPECTRA can clearly win
1. **Scale:** n = 2 specs and 3 topologies, all from hand-picked case studies. SPECTRA should report tens of specs across several circuit classes (OTA, two-stage, folded cascode, LDO, bandgap, comparator, and so on) with spec sweeps of varied difficulty.
2. **No baselines and no statistics.** SPECTRA should compare against vanilla LLM, AnalogCoder-style codegen, ADO-LLM-style LLM+BO, pure BO/TuRBO, and an **AMSgen-like KG-RAG+BO re-implementation**. Use ≥5 seeds, report mean ± std or CI, and run Wilcoxon or bootstrap tests.
3. **Nominal-only robustness.** AMSgen has no PVT, no Monte Carlo, and no mismatch. Its comparator offset of 35 µV and delay of 11.9 ps are suspicious, because offset without mismatch MC is a systematic number with no real meaning. SPECTRA's **45-corner PVT closure** answers this directly. Adding MC offset would strengthen it further.
4. **Proprietary stack:** SMIC 28 nm and Spectre mean no one can reproduce the results. SPECTRA uses SKY130 + ngspice and should advertise full reproducibility.
5. **No code release.** The only artifact is the AMSnet 1.0 website repo (cloned and inspected; details below). It has no KG, no annotations, no AMSgen, no BO, and no testbenches. The paper's "dataset will be open-sourced" claim has, as far as I can find, been met only by the 1.0 netlists.
6. **Black-box, expensive sizing.** Up to 2000 Spectre simulations per topology, with a FoM that has no power or area term. SPECTRA's gm/Id design-intent programs should hit specs in about 10–100 simulations. Report simulations-to-success and cost.
7. **Shallow diagnosis.** Regeneration sees only aggregate metrics and swaps whole blocks. Nothing attributes a failure to a device or block, and nothing repairs locally. SPECTRA's causal diagnosis and hierarchical repair can show finer and cheaper fixes; quantify the repair-level distribution.
8. **No correctness gate on assembly.** Blocks are joined by net-name string matching, with no ERC and no check for floating nodes or bias validity. SPECTRA's static ERC is a clean differentiator; report ERC catch rates.
9. **Fragile retrieval.**
   - Triplets have empty subjects (`<{}, ...>`) and include noise ("common centroid", "28nm technology").
   - Cypher matching on exact keys is brittle, and there is no measure of retrieval precision.
   - The size of the KG subset is never stated.
10. **Metric issues.**
    - The FoM is normalized per topology, so it cannot be compared across them.
    - There is no success-rate definition.
    - The text contradicts the table.
    - BO details are vague (sampler, kernel, seeds).
11. **One LLM backbone** (GPT-4, version unknown) and no ablation of the prompt or regeneration components. SPECTRA should include a backbone comparison and component ablations.

**Ideas worth taking:**
- (i) Symmetry and ratio "local annotations" to cut search dimension (19→15, 22→10). SPECTRA's programs can encode these explicitly.
- (ii) **Hindsight-relabeled few-shot** for topology escalation, a cheap trick worth trying as an ablation inside the repair loop.
- (iii) Capped and log-scaled FoM terms with a PM-distance penalty.
- (iv) An LLM tie-break among retrieved candidates.
- (v) Fig. 2-style "vanilla LLM fails versus structured intent succeeds" teaser figure.

**Repository inspection** (`/tmp/claude-0/-home-user-SPECTRA/376329bf-f856-5aaf-ab9e-7db51acd33d5/scratchpad/competitor_repo`, cloned from `github.com/AMS-Net/ams.net.github.io`, GPL-3.0, last commit 2024-06-29). It is not executed and is treated as untrusted. Contents:
- A README.
- A Colab notebook `AMSNet_1_1.ipynb`: template matching, BFS net tracing, and angle-based pin ordering, with hard-coded Google Drive paths.
- `amsnet_1.0.zip`, which holds **734** circuits, not 894. The run loop iterates page ids 0–893 and silently drops exceptions.

Every netlist is sized W = 1u, L = 1u with Level-1 dummy models (VTO = 1, KP = 1e-4), not real devices. A static parse I ran finds **81/734 netlists (11%) with malformed MOSFET lines**: 143 of 1,834 MOS lines have the wrong terminal count, for example `M1 2 1 0 10 10 NMOS`. The netlists are also small (median 4 elements; max 20). The README says "we are currently cleaning the dataset". No AMSnet-KG or AMSgen code was found on GitHub or the web.

## 8. BibTeX
Google Scholar style, arXiv:
```bibtex
@article{shi2024amsnet,
  title={AMSnet-KG: A Netlist Dataset for LLM-based AMS Circuit Auto-Design Using Knowledge Graph RAG},
  author={Shi, Yichen and Tao, Zhuofu and Gao, Yuhao and Zhou, Tianjia and Chang, Cheng and Wang, Yaxing and Chen, Bingyu and Zhang, Genhao and Liu, Alvin and Yu, Zhiping and Lin, Ting-Jung and He, Lei},
  journal={arXiv preprint arXiv:2411.13560},
  year={2024}
}
```
Final venue (preferred citation):
```bibtex
@article{shi2025amsnet,
  title={AMSnet-KG: A Netlist Dataset for LLM-based AMS Circuit Auto-design Using Knowledge Graph RAG},
  author={Shi, Yichen and Tao, Zhuofu and Gao, Yuhao and Zhou, Tianjia and Chang, Cheng and Wang, Yaxin and Chen, Bingyu and Zhang, Genhao and Liu, Alvin and Yu, Zhiping and Lin, Ting-Jung and He, Lei},
  journal={ACM Transactions on Design Automation of Electronic Systems},
  volume={30},
  number={6},
  articleno={94},
  pages={1--37},
  year={2025},
  publisher={ACM New York, NY},
  doi={10.1145/3736166}
}
```
Author spellings follow each version: "Yaxing" in arXiv, "Yaxin" in Crossref. The `articleno` and `doi` fields go beyond a strict Google Scholar export; drop them if the bib style must match exactly.

Sources: arxiv.org/abs/2411.13560, arxiv.org/html/2411.13560, the arXiv PDF (34 pp.), api.crossref.org/works/10.1145/3736166, research.nottingham.edu.cn (Article 94), ams-net.github.io, github.com/AMS-Net/ams.net.github.io, and arxiv.org/abs/2505.09155 (AMSnet 2.0).
