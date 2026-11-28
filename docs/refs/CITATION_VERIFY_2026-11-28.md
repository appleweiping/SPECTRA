# SPECTRA citation verification and 2025-2026 literature update

Check date: 2026-11-28. No repository files were edited.

How each entry was checked:
- **arXiv:** the official arXiv API for all 35 arXiv IDs in refs.bib and the docs, plus a direct fetch of each 2025-2026 `arxiv.org/abs/<id>` page (title, comments, submission date).
- **DOIs:** Crossref `api.crossref.org/works/<doi>` for every DOI, and doi.org handle resolution for the DOIs Crossref did not have.
- **ML venues:** PMLR volume indexes for v235, v267 and v306, plus OpenReview records for the NeurIPS and ICLR venue labels.
- **Repositories:** GitHub pages, fetched through WebFetch.
- **Books:** Open Library ISBN records.
- **Other:** the NeurIPS 2011 proceedings page, and the arXiv HTML full text for the claims checked in CRAFT, AnalogScout, AnalogAgent and AgenticSizing.

Limits of this check:
- IEEE Xplore pages and the IEEE REST API could not be used, so where an IEEE paper had no public abstract, only its Crossref and Semantic Scholar metadata was checked.
- The `ngspice.sourceforge.io` page returned 403 when fetched directly. The ngspice manual was confirmed through a web-search index instead.

Summary:
- **refs.bib has 72 entries.** 42 are cited in `paper/*.tex`, and every cited key exists in the bib. The other 30 entries are not cited anywhere.
- **No entry is fabricated or NOT FOUND.** Every title and first author matches its primary record.
- **4 entries are MISMATCH because the venue or title is out of date:**
  - `bao2026analogagent` is now KDD 2026.
  - `poddar2025heart` is now ICLAD 2026.
  - `kim2026analogtobi` is now NeurIPS 2026.
  - `chen2025analogseeker` has a non-standard title field and is now ACM TODAES 2026.
- **2 entries carry DOIs that do not resolve yet:**
  - `oh2026atlas`: `10.1145/3831252.3834039`.
  - `leibl2026loadbench`: `10.1145/3831599.3840321`.
  - Neither DOI is in Crossref, and doi.org returns "handle not found".
- **3 entries are correct but incomplete:**
  - `pan2025crop`: missing its DOI.
  - `mehradfar2025falcon`: missing its DOI and pages.
  - `pelgrom1989matching`: last page is 1440 in the bib but 1439 in Crossref.
- **Problems in the two docs:**
  - **GFlow-SAEA:** the DOI is malformed and does not exist.
  - **AnalogVerifier:** the "landing page" is an unrelated third-party demo site.
  - **NEMESIS2.0:** the "code" link points to the NEMESIS v1 repository.
  - **AnalogAgent:** the artifact URL returns 404.
- **CITATION_AUDIT.md is partly out of date.** It marks `bao2026analogagent` as arXiv-only, and it marks the ATLAS DOI "Verified" although that DOI does not resolve. It also covers only the 42 cited keys.

---

## 1. refs.bib verification table (all 72 entries)

Legend:
- **VERIFIED:** title, first author, year and venue match the primary record.
- **VERIFIED\*:** verified, with a minor or optional fix.
- **MISMATCH:** something in the entry needs correcting.
- **NOT FOUND:** none of the entries fell in this class.

| # | Key | Cited | Primary evidence checked | Status | Notes |
|---|---|---|---|---|---|
| 1 | lai2025analogcoder | yes | Crossref 10.1609/aaai.v39i1.32016 (AAAI 39(1):379-387); arXiv 2405.14918 | VERIFIED | |
| 2 | lai2026analogcoderpro | yes | Crossref 10.1109/TCAD.2026.3673493 (TCAD 45(11):5149-5162, Nov 2026); arXiv 2508.02518 | VERIFIED | arXiv uses "Multi-modal"; publisher and bib both use "Multimodal" |
| 3 | bao2026analogagent | yes | arXiv 2603.23910; Crossref 10.1145/3770855.3818993 | **MISMATCH** | Now published at KDD 2026, *Proc. 32nd ACM SIGKDD Conf. (V.2)*, pp. 10419-10429. The bib still has it as an arXiv preprint. |
| 4 | chen2025menter | yes | Crossref 10.1109/ICLAD65226.2025.00015 (pp. 124-132) | VERIFIED | arXiv 2505.22990 |
| 5 | zhang2025analogxpert | yes | Crossref 10.1109/ISEDA65950.2025.11100627 (pp. 772-777) | VERIFIED | |
| 6 | chen2024artisan | yes | Crossref 10.1145/3649329.3655903 (DAC'24, pp. 1-6) | VERIFIED | |
| 7 | shen2026atelier | yes | Crossref 10.1109/TCAD.2025.3573228 (TCAD 45(1):31-44) | VERIFIED | |
| 8 | liu2024ampagent | yes | arXiv 2409.14739 | VERIFIED | No published version found |
| 9 | wang2025analogsage | yes | arXiv 2512.22435 | VERIFIED | |
| 10 | habib2026aallm | yes | arXiv 2608.13472 (13 Aug 2026) | VERIFIED | |
| 11 | huang2026saftac | yes | arXiv 2611.08543 ("Accepted to NeurIPS 2026"); OpenReview 8VwAj1accS ("NeurIPS 2026 poster") | VERIFIED | |
| 12 | zhang2026panda | yes | Crossref 10.1145/3770743.3807767 (DAC'26, pp. 1-5) | VERIFIED | Crossref title starts with "Special Research Session:" (a session label). arXiv 2606.15052 |
| 13 | vijayaraghavan2026hrltopo | yes | Crossref 10.1145/3770743.3807772 | VERIFIED | Same "Special Research Session" label |
| 14 | wang2026anautomate | yes | Crossref 10.1145/3770743.3807768 | VERIFIED | Same label |
| 15 | saxena2026opera | yes | arXiv 2610.39395 (29 Oct 2026; "submitted to ISCAS 2027") | VERIFIED | |
| 16 | shi2025amsnetkg | no | Crossref 10.1145/3736166 (TODAES 30(6):1-37) | VERIFIED | |
| 17 | tao2024amsnet | no | Crossref 10.1109/LAD62341.2024.10691781 | VERIFIED | |
| 18 | vungarala2024spicepilot | no | Crossref 10.1109/ICRC64395.2024.10937006 | VERIFIED | |
| 19 | yin2024adollm | yes | Crossref 10.1145/3676536.3676816 (ICCAD'24, pp. 1-9) | VERIFIED | |
| 20 | kochar2025ledro | yes | Crossref 10.1109/ICLAD65226.2025.00011 (pp. 141-148) | VERIFIED | |
| 21 | ahmadzadeh2025anaflow | yes | Crossref 10.1109/ICCAD66269.2025.11240818 (pp. 1-7); arXiv 2511.03697 (journal-ref ICCAD 2025) | VERIFIED | Labelled "(Invited Paper)" in Crossref |
| 22 | xing2025astra | no | Crossref 10.1109/ICCAD66269.2025.11240675 | VERIFIED | |
| 23 | somayaji2025kgagents | no | Crossref 10.1109/ICCAD66269.2025.11240770 | VERIFIED | |
| 24 | wang2025multiagentgen | no | Crossref 10.1109/ICCAD66269.2025.11240792 | VERIFIED | Labelled "Invited Paper:" |
| 25 | somayaji2026llmuso | no | Crossref 10.1109/TCAD.2025.3604643 (TCAD 45(4):1907-1920) | VERIFIED | arXiv 2502.02764 |
| 26 | liu2026eesizer | yes | Crossref 10.1109/TCSI.2025.3646359 (TCAS-I 73(6):3825-3834) | VERIFIED | arXiv 2509.25510 |
| 27 | liu2025llmsizingagent | no | Crossref 10.1109/NEWCAS64648.2025.11107079 (pp. 90-94) | VERIFIED | arXiv 2504.11497 |
| 28 | yu2026autosizer | yes | PMLR v306 yu26aw (306:151161-151186); arXiv 2602.02849 | VERIFIED | Repo yuxi120407/AutoSizer exists (24 circuits; no license stated) |
| 29 | hao2026agenticsizing | yes | arXiv 2609.25873 | VERIFIED | Repo aprilaihub/agentic-analog-sizing exists (Apache-2.0) |
| 30 | long2026analogscout | yes | arXiv 2610.37319 ("Submitted to IEEE ISCAS 2027") | VERIFIED | |
| 31 | wei2026toposizing | no | Crossref 10.1109/TCAD.2026.3685525 (TCAD 45(11):5136-5148) | VERIFIED | arXiv 2509.14169 |
| 32 | wu2025easysize | no | arXiv 2508.05113 | VERIFIED | |
| 33 | poddar2025heart | no | arXiv 2511.19669; Crossref 10.1109/ICLAD71857.2026.00017 | **MISMATCH** | Now published at ICLAD 2026, pp. 73-81. The bib still has it as an arXiv preprint. |
| 34 | li2026sable | no | arXiv 2607.03701 | VERIFIED | |
| 35 | wei2026cascode | no | arXiv 2611.11710 | VERIFIED | |
| 36 | oh2026atlas | yes | arXiv 2610.10985; GitHub youngmin0oh/atlas README ("ICCAD '26", BibTeX with this DOI) | VERIFIED\* | DOI `10.1145/3831252.3834039` does **not resolve** (not in Crossref; doi.org returns "handle not found"). The ICCAD 2026 venue is supported only by the authors' README; the arXiv comment field is empty. Drop the DOI until it registers. |
| 37 | kim2025glova | yes | Crossref 10.1109/DAC63849.2025.11132461 (pp. 1-7); arXiv 2505.11208 | VERIFIED | |
| 38 | dong2023cktgnn | yes | arXiv 2308.16406 ("Accepted by ICLR 2023") | VERIFIED | |
| 39 | chang2024lamagic | yes | PMLR 235:6253-6262 (chang24c) | VERIFIED | Extended journal version: TODAES 31(5):1-21, 2026, DOI 10.1145/3799428 (optional to cite) |
| 40 | chang2025lamagic2 | yes | PMLR 267:7351-7360 (chang25b) | VERIFIED | |
| 41 | vijayaraghavan2025autocircuitrl | no | PMLR 267:61498-61512 | VERIFIED | |
| 42 | gao2025analoggenie | yes | arXiv 2503.00205 ("ICLR 2025 camera ready"); OpenReview "ICLR 2025 Spotlight" | VERIFIED | |
| 43 | gao2025analoggenielite | no | PMLR 267:18277-18289 | VERIFIED | |
| 44 | mehradfar2025falcon | yes | arXiv 2505.21923; Crossref 10.52202/085713-1819 (NeurIPS 38, pp. 60631-60664) | VERIFIED\* | Add volume, pages and DOI |
| 45 | zhou2026explore | no | arXiv 2607.13416 ("MLCAD 26' accepted") | VERIFIED\* | Can be upgraded to MLCAD 2026 (no DOI registered yet) |
| 46 | kim2026analogtobi | no | arXiv 2603.08720; OpenReview gsxHqdgGnD ("NeurIPS 2026 poster") | **MISMATCH** | Accepted at NeurIPS 2026. The bib still has it as an arXiv preprint. |
| 47 | islam2026circuitformer | no | arXiv 2605.05773 | VERIFIED | |
| 48 | li2026analogfed | no | Crossref 10.1109/ICLAD71857.2026.00039 (pp. 217-222) | VERIFIED | |
| 49 | li2024analoggym | yes | Crossref 10.1145/3676536.3697117; arXiv 2409.08534 | VERIFIED | |
| 50 | adbench2026longhorizon | yes | arXiv 2609.33356 (author "Analog Design Bench Team") | VERIFIED | Repo Arcadia-1/analog-design-bench exists (50 tasks; Apache-2.0 code, CC BY-NC 4.0 data) |
| 51 | rajabi2026analogportbench | yes | arXiv 2610.33088 | VERIFIED | Repo saeidrajabii/AnalogPortBench exists (MIT; 54 tasks) |
| 52 | leibl2026loadbench | no | arXiv 2610.21591 (comment: MLCAD '26; DOI field 10.1145/3831599.3840321) | VERIFIED\* | arXiv lists the DOI, but it is **not registered** (Crossref 404; doi.org "handle not found") |
| 53 | bhandari2024masalachai | no | arXiv 2411.14299 (v5) | VERIFIED | No published version found |
| 54 | chen2025analogseeker | no | arXiv 2508.10409 (v3 title); Crossref 10.1145/3820661 | **MISMATCH** | The title field "(formerly: AnalogSeeker ...)" is not a citation title. Correct title: *Dataset Construction for Training LLM to Learn Analog Circuit Knowledge*. Now in ACM TODAES (published online 27 Nov 2026; no volume or pages yet). |
| 55 | chen2025analogtester | no | Crossref 10.1109/ISEDA65950.2025.11100397 (pp. 201-207) | VERIFIED | |
| 56 | matsuo2025schemato | no | Crossref 10.1109/MLCAD65511.2025.11189059 | VERIFIED | |
| 57 | yoshioka2026vibetapeout | no | arXiv 2610.15240 | VERIFIED | |
| 58 | settaluri2020autockt | yes | Crossref 10.23919/DATE48585.2020.9116200 (pp. 490-495) | VERIFIED | |
| 59 | wang2020gcnrl | yes | Crossref 10.1109/DAC18072.2020.9218757 | VERIFIED | |
| 60 | vijayaraghavan2024circuitsynth | no | Crossref 10.1109/LAD62341.2024.10691716 | VERIFIED | |
| 61 | yang2025circuitagent | no | Crossref 10.1109/AICAS64808.2025.11173131 | VERIFIED | |
| 62 | pan2025crop | no | arXiv 2507.02128; Crossref 10.1109/ICCAD66269.2025.11240643 (pp. 1-9) | VERIFIED\* | Add the DOI and pages |
| 63 | jespers2017gmid | yes | Open Library ISBN 9781107192256 (CUP, 2017); Crossref DOI prefix 10.1017/9781108125840 | VERIFIED | |
| 64 | hansen2016cma | yes | arXiv 1604.00772 | VERIFIED | |
| 65 | bergstra2011tpe | yes | NeurIPS proceedings page and BibTeX (NIPS 24, 2011) | VERIFIED | The official BibTeX has no pages; 2546-2554 is the usual printed range |
| 66 | akiba2019optuna | yes | Crossref 10.1145/3292500.3330701 (KDD'19, pp. 2623-2631) | VERIFIED\* | Optional: add the DOI |
| 67 | razavi2017design | yes | Open Library ISBN 9780072524932 (McGraw-Hill Education; printed 2016) | VERIFIED | 2nd ed., copyright 2017; 2017 is acceptable |
| 68 | allen2012cmos | yes | Open Library ISBN 9780199765072 (OUP; printed 2011) | VERIFIED | 3rd ed., copyright 2012 |
| 69 | ngspice42 | yes | Search index: official docs page lists a "Ngspice user's manual (version 42)" by Vogt, Atkinson and Nenzi | VERIFIED | The ngspice site returned 403 to direct fetch |
| 70 | sky130pdk | yes | GitHub google/skywater-pdk ("Copyright 2020 SkyWater PDK Authors") | VERIFIED | |
| 71 | pelgrom1989matching | yes | Crossref 10.1109/JSSC.1989.572629 (JSSC 24(5), Oct 1989) | VERIFIED\* | Crossref gives pp. 1433-**1439**; the bib has 1433-1440 (a common variant). Optional: add the DOI. |
| 72 | park2026craft | yes | arXiv 2611.25908 (19 Nov 2026) | VERIFIED | |

Totals (72 entries):
- 61 VERIFIED.
- 7 VERIFIED\*:
  - 2 with DOIs that do not resolve: ATLAS and LOADBench.
  - 5 with optional fixes or additions: FALCON, EXPLORE, CROP, Optuna and Pelgrom.
- 4 MISMATCH.
- 0 NOT FOUND.

### 1b. Extra references named in LIT_SURVEY_2026_ADDENDUM.md and TOPCONF_LITERATURE_AUDIT.md

| Work | Record checked | Status | Notes on the docs' claims |
|---|---|---|---|
| AnalogScout | arXiv 2610.37319: Yichen Long and Keren Zhu, 27 Oct 2026, submitted to ISCAS 2027 | VERIFIED | Confirmed in the full text: three SKY130 OTAs (Miller 2-stage, folded cascode, 3-stage NMC), 16k-simulation budget, nine PVT corners, Monte Carlo mismatch yield, and LAS-style and ACP-style LLM baselines. Code is described only as "will be released". |
| CRAFT | arXiv 2611.25908: Hyunjun Park et al. | VERIFIED | Confirmed in the full text: 60 runs (Opus 5.5, Opus 5 and Sonnet 5; 5 runs per circuit), CMA-ES, TPE, TuRBO and GP-BO controls, verification at TT/25 °C only, 8-37 transistors and 15-53 variables, and no code link. |
| PVTSizing 2.0 | arXiv 2611.22328: *A Fast and Reliable Analog Circuit Sizing Operator for Agentic EDA Workflows*. Zichen Kong, Minghuan Song, Xiyuan Tang, Ziming Wei, Yi Zhong, Yuan Wang | VERIFIED (not in refs.bib) | 4 benchmarks, 40 runs, 7.3× speedup, -39.9% runtime and -35.4% samples all match. No repository found. |
| NEMESIS2.0 | arXiv 2611.18995: Subhadip Ghosh, Ramesh Harjani, Sachin S. Sapatnekar (under review at TCAD) | VERIFIED (paper); **code link MISMATCH** | Claims match: 7 circuits in a commercial 65 nm process, 1000 variants each, 100 specification sets each, 83.3%, and 196-238×. However, the arXiv page has no repository link, and UMN-EDA/NEMESIS (BSD-3) cites **NEMESIS v1** (arXiv 2607.05657; ICLAD 2026 pp. 162-168, DOI 10.1109/ICLAD71857.2026.00030), not 2.0. |
| LOADBench | arXiv 2610.21591 (MLCAD '26) | VERIFIED | DOI not yet registered (see #52) |
| AnalogPortBench | arXiv 2610.33088 plus repository | VERIFIED | 54 tasks, ten circuits, five corners, six LLMs; MIT license |
| AgenticSizing | arXiv 2609.25873 plus repository | VERIFIED | Full text: DE, BO and MA-RL baselines, Cadence Spectre (PDK not named), no PVT corner sweep. The repository has LangGraph, a mock simulator and an optional Cadence backend; Apache-2.0. |
| Long-Horizon Analog Design Bench | arXiv 2609.33356 plus repository | VERIFIED | 50 tasks, 17 designers, 15 configurations, 2,250 two-hour attempts, 8.0-78.0%, +18.7 pp all match |
| AnalogAgent | arXiv 2603.23910; KDD 2026 DOI 10.1145/3770855.3818993 | VERIFIED; **venue out of date** | 30 tasks derived from AnalogCoder and AnalogCoder-Pro; SPICEPilot, AnalogCoder and AnalogCoder-Pro baselines; Pass@1/5 and time-to-first-success all confirmed. The artifact URL github.com/artifact-repro/analogagent-artifact (cited in the paper's Appendix B.2) returns **HTTP 404**. |
| AutoSizer (ICML 2026) | PMLR 306:151161-151186 | VERIFIED | |
| ATLAS (ICCAD 2026) | arXiv 2610.10985 plus repository | VERIFIED\* | The DOI does not resolve (see #36) |
| GLOVA (DAC 2025) | Crossref | VERIFIED | |
| AnaFlow (ICCAD 2025) | Crossref plus arXiv 2511.03697 | VERIFIED | Two circuits (abstract) |
| ADO-LLM, Artisan, AnalogCoder, AnalogGym, AnalogGenie | Crossref / arXiv / OpenReview | VERIFIED | |
| AnalogVerifier (ICML 2026) | PMLR 306:78868-78924 (liu26en): Yanfang Liu, Mingjun Wang, Peng Xu, Rongliang Fu, Bei Yu, Tsung-Yi Ho; OpenReview jTiplBUfn9 | VERIFIED (paper); **source link MISMATCH** | The docs cite `knot.forkjoin.ai/papers/analogverifier-...`. That page is a third-party "knot theory playground", not an official ICML or author page. Replace it with the PMLR URL. PMLR links no code, and the anonymous.4open.science repository could not be confirmed. The claims of five industrial circuits and an 82.3-100% pass rate match PMLR. |
| SAFTAC | arXiv plus OpenReview | VERIFIED | NeurIPS 2026 poster |
| **GFlow-SAEA** (TCAS-I 2026) | Cited DOI `10.1109/TCAS-I.2026.11684862` | **MISMATCH / NOT FOUND under this name** | The DOI is malformed and unregistered: IEEE TCAS-I DOIs use `TCSI.YYYY.NNNNNNN`. The number 11684862 is an IEEE Xplore *document number*. That document is the TCAS-I 2026 early-access paper **"A Physics-Guided Surrogate-Assisted Optimization Framework for Analog Circuit Sizing"** by Chunliang Zhao, Huaiyu Zhao, Dunwei Gong, Zhihao Xiao and Yi Xiang (DOI **10.1109/TCSI.2026.3728861**, pp. 1-14). No public record (Crossref, Semantic Scholar or web) uses the name "GFlow-SAEA". The "six topologies / 55 nm / LDO HV 0.847" details could not be checked because no abstract is public. |
| AnalogGym-Opt (TCAD 2026) | Crossref 10.1109/TCAD.2026.3733612 plus repository | VERIFIED (not in refs.bib) | Jintao Li et al.; GRPO with a relational-GNN policy; optional PVT; MIT license |

---

## 2. Corrected BibTeX entries

```bibtex
% (3) MISMATCH: now published at KDD 2026
@inproceedings{bao2026analogagent,
  author    = {Zhixuan Bao and Zhuoyi Lin and Jiageng Wang and Jinhai Hu and Yuan Gao and Yaoxin Wu and Xiaoli Li and Xun Xu},
  title     = {{AnalogAgent}: Self-Improving Analog Circuit Design Automation with {LLM} Agents},
  booktitle = {Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining V.2},
  pages     = {10419--10429},
  year      = {2026},
  doi       = {10.1145/3770855.3818993},
  eprint    = {2603.23910},
  archivePrefix = {arXiv}
}

% (33) MISMATCH: now published at ICLAD 2026 (key kept so nothing breaks)
@inproceedings{poddar2025heart,
  author    = {Souradip Poddar and Chia-Tung Ho and Ziming Wei and Weidong Cao and Haoxing Ren and David Z. Pan},
  title     = {{HeaRT}: A Hierarchical Circuit Reasoning Tree-Based Agentic Framework for {AMS} Design Optimization},
  booktitle = {2026 IEEE International Conference on LLM-Aided Design (ICLAD)},
  pages     = {73--81},
  year      = {2026},
  doi       = {10.1109/ICLAD71857.2026.00017},
  eprint    = {2511.19669},
  archivePrefix = {arXiv}
}

% (46) MISMATCH: accepted at NeurIPS 2026 (OpenReview gsxHqdgGnD)
@inproceedings{kim2026analogtobi,
  author    = {Seungmin Kim and Mingun Kim and Yuna Lee and Yulhwa Kim},
  title     = {{AnalogToBi}: Device-Level Analog Circuit Topology Generation via Bipartite Graph and Grammar Guided Decoding},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2026},
  eprint    = {2603.08720},
  archivePrefix = {arXiv}
}

% (54) MISMATCH: clean title; now in ACM TODAES (volume/pages not yet assigned)
@article{chen2025analogseeker,
  author  = {Zihao Chen and Ji Zhuang and Jinyi Shen and Xiaoyue Ke and Xinyi Yang and Mingjie Zhou and Zhuoyao Du and Xu Yan and Zhouyang Wu and Zhenyu Xu and Jiangli Huang and Li Shang and Xuan Zeng and Fan Yang},
  title   = {Dataset Construction for Training {LLM} to Learn Analog Circuit Knowledge},
  journal = {ACM Transactions on Design Automation of Electronic Systems},
  year    = {2026},
  doi     = {10.1145/3820661},
  note    = {Earlier arXiv versions titled ``{AnalogSeeker}: An Open-source Foundation Language Model for Analog Circuit Design''},
  eprint  = {2508.10409},
  archivePrefix = {arXiv}
}

% (36) DOI does not resolve as of 2026-11-28: drop it until it registers
@inproceedings{oh2026atlas,
  author    = {Youngmin Oh and Jihwan Won and Yuntae Park and Bosun Hwang and Suwan Kim},
  title     = {{ATLAS}: Adaptive {TDA}-guided Landscape-Aware Transistor Sizing},
  booktitle = {IEEE/ACM International Conference on Computer-Aided Design (ICCAD)},
  year      = {2026},
  eprint    = {2610.10985},
  archivePrefix = {arXiv}
}

% (52) DOI listed on arXiv but not registered yet: drop it, or check before camera-ready
@inproceedings{leibl2026loadbench,
  author    = {M. Leibl and F. Azevedo and S. Uhlich and A. Bonetti and A. Venkitaraman and C. Hsieh and P. Pham and L. Servadei and H. Graeb and R. Martins},
  title     = {{LOADBench}: A Large Open Analog Dataset and Benchmark for Machine Learning in {IC} Design},
  booktitle = {Proceedings of the 8th ACM/IEEE International Symposium on Machine Learning for CAD (MLCAD)},
  year      = {2026},
  eprint    = {2610.21591},
  archivePrefix = {arXiv}
}

% (44) Completed
@inproceedings{mehradfar2025falcon,
  author    = {Asal Mehradfar and Xuzhe Zhao and Yilun Huang and Emir Ceyani and Yankai Yang and Shihao Han and Hamidreza Aghasi and Salman Avestimehr},
  title     = {{FALCON}: An {ML} Framework for Fully Automated Layout-Constrained Analog Circuit Design},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {38},
  pages     = {60631--60664},
  year      = {2025},
  doi       = {10.52202/085713-1819},
  eprint    = {2505.21923},
  archivePrefix = {arXiv}
}

% (62) Completed
@inproceedings{pan2025crop,
  author    = {Jingyu Pan and Isaac Jacobson and Zheng Zhao and Tung-Chieh Chen and Guanglei Zhou and Chen-Chia Chang and Vineet Rashingkar and Yiran Chen},
  title     = {{CROP}: Circuit Retrieval and Optimization with Parameter Guidance using {LLMs}},
  booktitle = {2025 IEEE/ACM International Conference On Computer Aided Design (ICCAD)},
  pages     = {1--9},
  year      = {2025},
  doi       = {10.1109/ICCAD66269.2025.11240643},
  eprint    = {2507.02128},
  archivePrefix = {arXiv}
}

% (45) Optional upgrade
@inproceedings{zhou2026explore,
  author    = {Guanglei Zhou and Chen-Chia Chang and Yikang Shen and Jonathan Ku and Isaac Jacobson and Jingyu Pan and Yiran Chen and Xin Zhang},
  title     = {{EXPLORE}: Exploration with Guided Search for Analog Topology Generation using Language Models},
  booktitle = {Proceedings of the 8th ACM/IEEE International Symposium on Machine Learning for CAD (MLCAD)},
  year      = {2026},
  eprint    = {2607.13416},
  archivePrefix = {arXiv}
}

% (71) Publisher page range and DOI
@article{pelgrom1989matching,
  author  = {Pelgrom, Marcel J. M. and Duinmaijer, Aad C. J. and Welbers, Anton P. G.},
  title   = {Matching Properties of {MOS} Transistors},
  journal = {IEEE Journal of Solid-State Circuits},
  volume  = {24},
  number  = {5},
  pages   = {1433--1439},
  year    = {1989},
  doi     = {10.1109/JSSC.1989.572629}
}

% (66) Optional: add DOI
%   doi = {10.1145/3292500.3330701}  -> akiba2019optuna

% Docs-only: correct record for the "GFlow-SAEA" row (the name itself is unconfirmed)
@article{zhao2026physicssaea,
  author  = {Chunliang Zhao and Huaiyu Zhao and Dunwei Gong and Zhihao Xiao and Yi Xiang},
  title   = {A Physics-Guided Surrogate-Assisted Optimization Framework for Analog Circuit Sizing},
  journal = {IEEE Transactions on Circuits and Systems I: Regular Papers},
  pages   = {1--14},
  year    = {2026},
  doi     = {10.1109/TCSI.2026.3728861},
  note    = {Early access}
}
```

---

## 3. New 2025-2026 literature not in refs.bib (25 entries, each checked against its primary page)

Each entry gives its venue and ID, a one-line method summary, the benchmark scale, and whether code is public. "Code: not stated" means that neither the paper page nor its abstract gives a repository link.

### A. LLM and agent-based sizing

1. **SLIC: Reinforcement Fine-Tuning Small LMs for Multi-Turn Analog Circuit Optimization**
   - Authors: Yan Xu, Zhengqi Gao, Ching-Yun Ko, Zhang-Wei Hong, Wenjie Lu, Tao Yu, Xin Zhang, Duane S. Boning, Ruonan Han.
   - Venue: **NeurIPS 2026** (OpenReview NwEmt4o0zc; arXiv 2611.13452).
   - Method: RL fine-tuning of a 4B, locally deployable LM for closed-loop multi-turn sizing, using discretized relative updates, gated multi-objective rewards and reward-guided rollout steering.
   - Scale: open benchmark of 41 amplifier topologies (35 seen, 6 held out; 1,080 evaluation tasks); 65 nm PTM plus 5 unseen nodes and TSMC 65 nm; 87.1% Pass@1 in-distribution.
   - Code: **yes** (github.com/slic-agent/slic-agent, plus huggingface.co/slic-agent).

2. **PVTSizing 2.0: A Fast and Reliable Analog Circuit Sizing Operator for Agentic EDA Workflows**
   - Authors: Zichen Kong, Minghuan Song, Xiyuan Tang, Ziming Wei, Yi Zhong, Yuan Wang.
   - Venue: arXiv 2611.22328 (Nov 2026).
   - Method: agent-wrapped, loss-guided numerical optimizer with critic-guided local refinement across PVT corners, plus an optional LLM parameter-relationship adviser.
   - Scale: 4 circuit benchmarks, 40 runs; 7.3× faster than PVTSizing; knowledge injection cuts runtime by 39.9% and samples by 35.4%.
   - Code: not stated.

3. **NEMESIS2.0: LLM-Aided Netlist-Driven Performance Equation Modeling for Accelerated Analog Circuit Sizing**
   - Authors: Subhadip Ghosh, Ramesh Harjani, Sachin S. Sapatnekar.
   - Venue: arXiv 2611.18995 (under review at TCAD). Companion v1: **NEMESIS**, ICLAD 2026, pp. 162-168, DOI 10.1109/ICLAD71857.2026.00030 (arXiv 2607.05657).
   - Method: the LLM derives SPICE-anchored performance equations that serve as fast surrogates inside population-based sizers, with a final SPICE check.
   - Scale: 7 circuits (5 OTAs and 2 comparators) in a commercial 65 nm process, 100 specification sets each; 83.3% one-shot pass; 196-238× speedup.
   - Code: yes for v1 (github.com/UMN-EDA/NEMESIS, BSD-3). The v2 paper claims to be open source, but no link is given.

4. **AnalogGym-Opt: An LLM-Oriented Optimization Infrastructure for Analog Circuit Sizing with GRPO**
   - Authors: Jintao Li, Haochang Zhi, Yongji Long, Weixuan Liu, Yanhan Zeng, Keren Zhu, Shui Yu, Yun Li.
   - Venue: **IEEE TCAD 2026** (early access), DOI 10.1109/TCAD.2026.3733612.
   - Method: GRPO with a relational-GNN policy, multi-objective reward, Pareto tracking and optional PVT verification.
   - Scale: AnalogGym op-amp and LDO tasks on SKY130 with ngspice.
   - Code: **yes** (github.com/Computing-Intelligent-Decision-Team/AnalogGym-Opt, MIT).

5. **White-Box Reasoning: Synergizing LLM Strategy and gm/Id Data for Automated Analog Circuit Design**
   - Authors: Jianqiu Chen, Siqi Li, Xu He.
   - Venue: arXiv 2508.13172 (Aug 2025).
   - Method: LLM (Gemini) design reasoning grounded in **gm/Id lookup tables**, with an ablation without gm/Id data.
   - Scale: one two-stage op-amp; TT met in 5 iterations, then extended to all PVT corners; compared against a senior engineer.
   - Code: not stated.

6. **A Self-Calibrating Framework for Analog Circuit Sizing Using LLM-Derived Analytical Equations**
   - Authors: Antonio J. Bujana, Aydin I. Karsilayan.
   - Venue: arXiv 2604.07387 (v3).
   - Method: the LLM writes a traceable Python sizing function from the netlist; process parameters are calibrated from a single DC operating-point simulation, with prediction-error feedback.
   - Scale: 8 topology families (6-30 transistors), 6 process nodes (32-180 nm), 5 LLMs, a matched TuRBO-1 baseline, 5 trials.
   - Code: not stated.

7. **LLM-Assisted Op-Amp Behavioral-Level Design via Agentic Human-Mimicking Reasoning (White-Op)**
   - Authors: Zihao Chen, Ziyi Sun, Jiayin Wang, Ji Zhuang, Jinyi Shen, Xiaoyue Ke, Li Shang, Xuan Zeng, Fan Yang.
   - Venue: arXiv 2601.21321.
   - Method: the agent reasons symbolically (pole-zero placement, hypothetical constraints) into a white-box optimization that is solved numerically, then refined in a loop driven by causes of simulation mismatch.
   - Scale: 9 op-amp topologies; 8.52% mean theoretical error; all designs keep functionality after transistor mapping.
   - Code: **yes** (github.com/zhchenfdu/whiteop, MIT; includes a gm/Id mapping module).

8. **VLM-CAD: VLM-Optimized Collaborative Agent Design Workflow for Analog Circuit Sizing**
   - Authors: Guanyuan Pan, Shuai Wang, Yugui Lin, Tiansheng Zhou, Pietro Liò, Zhenxin Zhao, Yaqi Wang.
   - Venue: arXiv 2601.07315 (v5; submitted to the NeurIPS 2026 AI for Chip Design workshop).
   - Method: VLM agents plus Image2Net schematic-to-graph parsing, plus ExTuRBO (explainable TuRBO warm-started from agent seeds, with ARD sensitivity analysis).
   - Scale: 12 sizing tasks, 6 circuits, 4 technology platforms; Strict Pass@1 23.3%, Relaxed Pass@1 91.7%.
   - Code: not stated.

9. **ORACLE: A Multi-Objective RL-Based Analog Circuit Design Optimizer with LLM-Guided Exploration**
   - Authors: Osei Brempong, Mohammed Ayman Habib, Vivan Poddar, Morteza Fayazi.
   - Venue: arXiv 2608.04999.
   - Method: preference-conditioned, vector-valued multi-objective RL, with an LLM filtering out actions likely to give poor designs.
   - Scale: multiple topologies, 2,000 test cases; 99.9% of specifications met; 20.4-104.4× lower runtime.
   - Code: described as open source, but no link is given.

10. **A Large Language Model-based Multi-Agent Framework for Analog Circuits' Sizing Relationships Extraction**
    - Authors: Chengjie Liu, Weiyu Chen, Huiyao Xu, Yuan Du, Jun Yang, Li Du.
    - Venue: **ISEDA 2025**, pp. 181-187, DOI 10.1109/ISEDA65950.2025.11101698 (arXiv 2506.18424).
    - Method: agents mine sizing relationships from papers to prune the optimizer's search space.
    - Scale: 3 circuit types; 2.32-26.6× efficiency gain.
    - Code: not stated.

11. **Towards Reliable AI-Assisted Analog Design: Template-Constrained LLM Agents for SAR ADC Generation**
    - Authors: Dimple Vijay Kochar, Hae-Seung Lee, Anantha P. Chandrakasan.
    - Venue: arXiv 2607.14165.
    - Method: a multi-step agent grounded in expert knowledge, with template-constrained generation of SAR ADCs. Note that the authors' framework is *also* named "ATLAS", which collides with `oh2026atlas`; disambiguate if both are cited.
    - Scale: SAR ADCs across technology nodes and input specifications (proof of concept).
    - Code: not stated.

### B. PVT- and variation-robust sizing (RL, BO and surrogates; useful non-LLM PVT baselines)

12. **PPAAS: PVT and Pareto Aware Analog Sizing via Goal-conditioned Reinforcement Learning**
    - Authors: Seunggeun Kim, Ziyi Wang, Sungyoung Lee, Youngmin Oh, Hanqing Zhu, Doyun Kim, David Z. Pan.
    - Venue: **ICCAD 2025**, pp. 1-9, DOI 10.1109/ICCAD66269.2025.11240795 (arXiv 2507.17003).
    - Method: goal-conditioned RL with Pareto-dominance goal sampling, conservative hindsight experience replay and skip-on-fail simulation across corners.
    - Scale: 4 testbenches (two-stage amplifier, cascode Miller amplifier and comparator on GF180; LDO on SKY130); about 1.6× better sample efficiency and about 4.1× better simulation efficiency.
    - Code: **yes** (github.com/SeunggeunKimkr/PPAAS; no license stated).

13. **RSizing: Robust Bayesian Optimization for Analog Circuit Sizing Under Process Variations**
    - Authors: Jindong Tu, Yapeng Li, Peng Xu, Tuo Li, Guoqing Li, Zushuai Xie, Bei Yu, Tinghuan Chen.
    - Venue: **ICCAD 2025**, pp. 1-8, DOI 10.1109/ICCAD66269.2025.11240990.
    - Method: three-phase robust BO (nominal pruning, then a heteroscedastic GP with Thompson sampling under Monte Carlo, then targeted Monte Carlo calibration).
    - Scale: 3 benchmark circuits.
    - Code: not stated.

14. **RASNIL: PVT-Robust Many-Objective Analog Sizing via Nested Hybrid Fidelity Framework with Incremental Learning**
    - Authors: Xingyu Tang, Sen Yin, Zhujun Yao, Bingzhang Huang, Xiaosen Liu, Yan Wang.
    - Venue: **DATE 2026**, pp. 1-7, DOI 10.23919/DATE69613.2026.11539738.
    - Method: sensitivity-based yield estimation, incremental hybrid-fidelity Kriging, and nested many-objective selection.
    - Scale: two real-world circuits, four or more objectives.
    - Code: not stated.

15. **AnaCraft: Duel-Play Probabilistic-Model-Based RL for Sample-Efficient PVT-Robust Analog Circuit Sizing Optimization**
    - Authors: Mohsen Ahmadzadeh, Jan Lappas, Norbert Wehn, Georges Gielen.
    - Venue: **IEEE TCAD 45(2):901-914, 2026**, DOI 10.1109/TCAD.2025.3582175.
    - Method: adversarial multi-agent SAC (sizing agents compete against a PVT adversary agent) combined with model-based policy optimization.
    - Scale: not given in the retrieved abstract.
    - Code: not stated. This is the same group as AnaFlow.

16. **HR²: A PVT Aware Hierarchical RL Based Sizing Framework for Robust Analog Circuit Design**
    - Authors: Jaeheon Jung, Dongwoo Lew, Jangseok Yu, Jongsun Park.
    - Venue: **MLCAD 2025**, pp. 1-7, DOI 10.1109/MLCAD65511.2025.11189231.
    - Method: multi-agent hierarchical RL with lightweight variation modelling and worst-corner rewards.
    - Scale: up to 76% fewer samples and 55× fewer Monte Carlo simulations (circuit count not in the abstract).
    - Code: not stated. This is the same group as GLOVA.

17. **A Physics-Guided Surrogate-Assisted Optimization Framework for Analog Circuit Sizing**
    - Authors: Chunliang Zhao, Huaiyu Zhao, Dunwei Gong, Zhihao Xiao, Yi Xiang.
    - Venue: **IEEE TCAS-I 2026** (early access), DOI 10.1109/TCSI.2026.3728861. This is the IEEE Xplore document behind the docs' "GFlow-SAEA" row.
    - Method: surrogate-assisted evolutionary sizing guided by device physics (from the title; no public abstract).
    - Scale: unknown.
    - Code: not stated.

18. **MOSTAR: Multi-Stage Hierarchical Bayesian Optimization for Substructure-Aware High-Dimensional Analog Circuit Sizing**
    - Authors: Weijian Fan, Haoyi Zhang, Weibin Lin, Runsheng Wang, Yibo Lin.
    - Venue: **ASP-DAC 2026**, pp. 653-659, DOI 10.1109/ASP-DAC66049.2026.11420667.
    - Method: a GNN identifies substructures and adds symmetry constraints, followed by additive-GP multi-stage BO with dynamic search-space adjustment.
    - Scale: 3 basic and 2 high-dimensional circuits; 1.04-4.13× gains.
    - Code: not stated.

### C. LLM topology generation and synthesis

19. **TopoSynth: Explainable and Sample-Efficient Topology Synthesis of AMS Circuits via an LLM-powered Multi-Agent System**
    - Authors: Jiaqi Wang, Georges G. E. Gielen.
    - Venue: **ISEDA 2026**, pp. 215-221, DOI 10.1109/ISEDA70083.2026.11751476.
    - Method: an LLM multi-agent design team with causal critique, plus a resource-manager agent that balances LLM heuristics against RL.
    - Scale: ΔΣ ADCs; more than 8,000 candidate topologies explored; up to 3.6× faster.
    - Code: not stated.

20. **Causally-Grounded Generation: LLM-Based Analog Circuit Synthesis via Causal Hierarchy**
    - Authors: Wenjin Mai, Xuan Zeng, Zhaori Bi.
    - Venue: **ISEDA 2026**, pp. 209-214, DOI 10.1109/ISEDA70083.2026.11751514.
    - Method: a multi-agent pipeline organised along Pearl's association, intervention and counterfactual levels, grounded by a simulator.
    - Scale: 4 benchmark circuits taken from publications; 3 of 4 reach 80% success.
    - Code: not stated.

21. **Spicing up Genetic Netlist Generation with LLMs (LLM-SPICEMixer)**
    - Authors: Stefan Uhlich, Yağız Gençer, Andrea Bonetti, Arun Venkitaraman, Chia-Yu Hsieh, Eisaku Ohbuchi, Lorenzo Servadei.
    - Venue: **MLCAD 2026** (arXiv 2608.23317; listed DOI 10.1145/3831599.3840324, not yet registered).
    - Method: an LLM "inspiration" operator (IGEL) inside genetic SPICE-netlist evolution.
    - Scale: one transistor-level synthesis task (an Iris discriminant circuit); 17 PVT corners evaluated.
    - Code: not stated.

### D. Benchmarks, datasets and verification

22. **Razavi-Bench: Tracking AI Progress in Analog Circuit Reasoning**
    - Authors: Zhishuai Zhang, Oscar Toomey, Taekwang Jang.
    - Venue: arXiv 2611.20935.
    - Method: 50 multimodal analog-reasoning questions graded against rubrics.
    - Scale: 73 multimodal LLMs released May 2024 to Nov 2026; top score rose from 28.8% to 98.3%.
    - Code: **yes** (github.com/Arcadia-1/razavi-bench; Apache-2.0 code, restricted data).

23. **SGAnalog: An End-to-End Circuit Benchmark from Open-Source Silicon Tapeouts**
    - Authors: Yueting Li, Weihang Ding.
    - Venue: **NeurIPS 2026 AI for Chip Design Workshop** (arXiv 2610.03934).
    - Method: benchmark built from commit-pinned Tiny Tapeout designs, covering schematic-to-netlist transcription and sizing.
    - Scale: 273 distinct designs; 66 transcription tasks and 17 sizing tasks; 7 models.
    - Code: **yes** (github.com/Li-Yueting/SGAnalog, Apache-2.0).

24. **AMSbench: A Comprehensive Benchmark for Evaluating MLLM Capabilities in AMS Circuits**
    - Authors: Yichen Shi, Ze Zhang, Hongyang Wang, Zhuofu Tao, Zhongyi Li, Bingyu Chen, Yaxin Wang, Zhen Huang, Xuhua Liu, Quan Chen, Zhiping Yu, Ting-Jung Lin, Lei He.
    - Venue: arXiv 2505.24138.
    - Method: multimodal-LLM evaluation of schematic perception, circuit analysis and circuit design.
    - Scale: about 8,000 questions; 8 models.
    - Data: released (according to the abstract).

25. **AnalogVerifier: A Neuro-Symbolic Framework for Analog Circuit Verification**
    - Authors: Yanfang Liu, Mingjun Wang, Peng Xu, Rongliang Fu, Bei Yu, Tsung-Yi Ho.
    - Venue: **ICML 2026**, PMLR 306:78868-78924.
    - Method: testbench generation through context serialization, port-dependency-graph scheduling, a symbolic threshold oracle and closed-loop repair.
    - Scale: 5 industrial circuits; 82.3-100% functional pass rate.
    - Code: not linked from PMLR.

**Also found but not in the top 25.** Each was confirmed via Crossref or OpenReview; they are lower relevance or have no public abstract:
- OSIRIS dataset (ICLR 2026; 87,100 circuit variants).
- AMS-IO-Bench/Agent (AAAI 2026, DOI 10.1609/aaai.v40i2.37134).
- ACEMARL (DATE 2026, DOI 10.23919/DATE69613.2026.11539706; up to 179 parameters).
- MARIO (DAC 2025, DOI 10.1109/DAC63849.2025.11132552).
- SpiceDiff Agent (TCAD 2026, DOI 10.1109/TCAD.2026.3729375).
- AnaSizeCoder (ISEDA 2025, DOI 10.1109/ISEDA65950.2025.11101179).
- LLMACD (ISEDA 2025, DOI 10.1109/ISEDA65950.2025.11101244).
- Priority-Based Graph-Enhanced RL for Robust Analog Circuit Optimization (AAAI 2026, Jintao Li et al.).
- LaMAGIC journal version (TODAES 31(5), 2026, DOI 10.1145/3799428).
- AnalogRetriever (arXiv 2604.23195, "ICCAD camera ready").
- RFChipAgent (arXiv 2610.10858).
- Analog-DB (arXiv 2609.01286).

### BibTeX for the new entries

```bibtex
@inproceedings{xu2026slic,
  author    = {Yan Xu and Zhengqi Gao and Ching-Yun Ko and Zhang-Wei Hong and Wenjie Lu and Tao Yu and Xin Zhang and Duane S. Boning and Ruonan Han},
  title     = {{SLIC}: Reinforcement Fine-Tuning Small {LMs} for Multi-Turn Analog Circuit Optimization},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2026},
  eprint    = {2611.13452},
  archivePrefix = {arXiv}
}

@article{kong2026pvtsizing2,
  author  = {Zichen Kong and Minghuan Song and Xiyuan Tang and Ziming Wei and Yi Zhong and Yuan Wang},
  title   = {{PVTSizing 2.0}: A Fast and Reliable Analog Circuit Sizing Operator for Agentic {EDA} Workflows},
  journal = {arXiv preprint arXiv:2611.22328},
  year    = {2026}
}

@article{ghosh2026nemesis2,
  author  = {Subhadip Ghosh and Ramesh Harjani and Sachin S. Sapatnekar},
  title   = {{NEMESIS2.0}: {LLM}-Aided Netlist-Driven Performance Equation Modeling for Accelerated Analog Circuit Sizing},
  journal = {arXiv preprint arXiv:2611.18995},
  year    = {2026}
}

@inproceedings{ghosh2026nemesis,
  author    = {Subhadip Ghosh and Ramesh Harjani and Sachin S. Sapatnekar},
  title     = {{NEMESIS}: {NEtlist}-Driven Modeling and Equation Synthesis with Inversion-Aware {SPICE} Anchoring},
  booktitle = {2026 IEEE International Conference on LLM-Aided Design (ICLAD)},
  pages     = {162--168},
  year      = {2026},
  doi       = {10.1109/ICLAD71857.2026.00030},
  eprint    = {2607.05657},
  archivePrefix = {arXiv}
}

@article{li2026analoggymopt,
  author  = {Jintao Li and Haochang Zhi and Yongji Long and Weixuan Liu and Yanhan Zeng and Keren Zhu and Shui Yu and Yun Li},
  title   = {{AnalogGym-Opt}: An {LLM}-Oriented Optimization Infrastructure for Analog Circuit Sizing with {GRPO}},
  journal = {IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems},
  year    = {2026},
  doi     = {10.1109/TCAD.2026.3733612},
  note    = {Early access}
}

@article{chen2025whitebox,
  author  = {Jianqiu Chen and Siqi Li and Xu He},
  title   = {White-Box Reasoning: Synergizing {LLM} Strategy and gm/{Id} Data for Automated Analog Circuit Design},
  journal = {arXiv preprint arXiv:2508.13172},
  year    = {2025}
}

@article{bujana2026selfcalibrating,
  author  = {Antonio J. Bujana and Aydin I. Karsilayan},
  title   = {A Self-Calibrating Framework for Analog Circuit Sizing Using {LLM}-Derived Analytical Equations},
  journal = {arXiv preprint arXiv:2604.07387},
  year    = {2026}
}

@article{chen2026whiteop,
  author  = {Zihao Chen and Ziyi Sun and Jiayin Wang and Ji Zhuang and Jinyi Shen and Xiaoyue Ke and Li Shang and Xuan Zeng and Fan Yang},
  title   = {{LLM}-Assisted Op-Amp Behavioral-Level Design via Agentic Human-Mimicking Reasoning},
  journal = {arXiv preprint arXiv:2601.21321},
  year    = {2026}
}

@article{pan2026vlmcad,
  author  = {Guanyuan Pan and Shuai Wang and Yugui Lin and Tiansheng Zhou and Pietro Li{\`o} and Zhenxin Zhao and Yaqi Wang},
  title   = {{VLM-CAD}: {VLM}-Optimized Collaborative Agent Design Workflow for Analog Circuit Sizing},
  journal = {arXiv preprint arXiv:2601.07315},
  year    = {2026}
}

@article{brempong2026oracle,
  author  = {Osei Brempong and Mohammed Ayman Habib and Vivan Poddar and Morteza Fayazi},
  title   = {{ORACLE}: A Multi-Objective Reinforcement Learning-Based Analog Circuit Design Optimizer with Large Language Models-Guided Exploration},
  journal = {arXiv preprint arXiv:2608.04999},
  year    = {2026}
}

@inproceedings{liu2025sizingrelations,
  author    = {Chengjie Liu and Weiyu Chen and Huiyao Xu and Yuan Du and Jun Yang and Li Du},
  title     = {A Large Language Model-based Multi-Agent Framework for Analog Circuits' Sizing Relationships Extraction},
  booktitle = {2025 International Symposium of Electronics Design Automation (ISEDA)},
  pages     = {181--187},
  year      = {2025},
  doi       = {10.1109/ISEDA65950.2025.11101698},
  eprint    = {2506.18424},
  archivePrefix = {arXiv}
}

@article{kochar2026saradc,
  author  = {Dimple Vijay Kochar and Hae-Seung Lee and Anantha P. Chandrakasan},
  title   = {Towards Reliable {AI}-Assisted Analog Design: Template-Constrained {LLM} Agents for {SAR ADC} Generation},
  journal = {arXiv preprint arXiv:2607.14165},
  year    = {2026}
}

@inproceedings{kim2025ppaas,
  author    = {Seunggeun Kim and Ziyi Wang and Sungyoung Lee and Youngmin Oh and Hanqing Zhu and Doyun Kim and David Z. Pan},
  title     = {{PPAAS}: {PVT} and Pareto Aware Analog Sizing via Goal-conditioned Reinforcement Learning},
  booktitle = {2025 IEEE/ACM International Conference On Computer Aided Design (ICCAD)},
  pages     = {1--9},
  year      = {2025},
  doi       = {10.1109/ICCAD66269.2025.11240795},
  eprint    = {2507.17003},
  archivePrefix = {arXiv}
}

@inproceedings{tu2025rsizing,
  author    = {Jindong Tu and Yapeng Li and Peng Xu and Tuo Li and Guoqing Li and Zushuai Xie and Bei Yu and Tinghuan Chen},
  title     = {{RSizing}: Robust {Bayesian} Optimization for Analog Circuit Sizing Under Process Variations},
  booktitle = {2025 IEEE/ACM International Conference On Computer Aided Design (ICCAD)},
  pages     = {1--8},
  year      = {2025},
  doi       = {10.1109/ICCAD66269.2025.11240990}
}

@inproceedings{tang2026rasnil,
  author    = {Xingyu Tang and Sen Yin and Zhujun Yao and Bingzhang Huang and Xiaosen Liu and Yan Wang},
  title     = {{RASNIL}: {PVT}-Robust Many-Objective Analog Sizing via Nested Hybrid Fidelity Framework with Incremental Learning},
  booktitle = {2026 Design, Automation \& Test in Europe Conference (DATE)},
  pages     = {1--7},
  year      = {2026},
  doi       = {10.23919/DATE69613.2026.11539738}
}

@article{ahmadzadeh2026anacraft,
  author  = {Mohsen Ahmadzadeh and Jan Lappas and Norbert Wehn and Georges Gielen},
  title   = {{AnaCraft}: Duel-Play Probabilistic-Model-Based Reinforcement Learning for Sample-Efficient {PVT}-Robust Analog Circuit Sizing Optimization},
  journal = {IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems},
  volume  = {45},
  number  = {2},
  pages   = {901--914},
  year    = {2026},
  doi     = {10.1109/TCAD.2025.3582175}
}

@inproceedings{jung2025hr2,
  author    = {Jaeheon Jung and Dongwoo Lew and Jangseok Yu and Jongsun Park},
  title     = {{HR}$^2$: A {PVT} Aware Hierarchical {RL} Based Sizing Framework for Robust Analog Circuit Design},
  booktitle = {2025 ACM/IEEE 7th Symposium on Machine Learning for CAD (MLCAD)},
  pages     = {1--7},
  year      = {2025},
  doi       = {10.1109/MLCAD65511.2025.11189231}
}

@article{zhao2026physicssaea,
  author  = {Chunliang Zhao and Huaiyu Zhao and Dunwei Gong and Zhihao Xiao and Yi Xiang},
  title   = {A Physics-Guided Surrogate-Assisted Optimization Framework for Analog Circuit Sizing},
  journal = {IEEE Transactions on Circuits and Systems I: Regular Papers},
  pages   = {1--14},
  year    = {2026},
  doi     = {10.1109/TCSI.2026.3728861},
  note    = {Early access}
}

@inproceedings{fan2026mostar,
  author    = {Weijian Fan and Haoyi Zhang and Weibin Lin and Runsheng Wang and Yibo Lin},
  title     = {{MOSTAR}: Multi-Stage Hierarchical {Bayesian} Optimization for Substructure-Aware High-Dimensional Analog Circuit Sizing},
  booktitle = {2026 31st Asia and South Pacific Design Automation Conference (ASP-DAC)},
  pages     = {653--659},
  year      = {2026},
  doi       = {10.1109/ASP-DAC66049.2026.11420667}
}

@inproceedings{wang2026toposynth,
  author    = {Jiaqi Wang and Georges G. E. Gielen},
  title     = {{TopoSynth}: Explainable and Sample-Efficient Topology Synthesis of Analog/Mixed-Signal Circuits via an {LLM}-powered Multi-Agent System},
  booktitle = {2026 International Symposium of Electronics Design Automation (ISEDA)},
  pages     = {215--221},
  year      = {2026},
  doi       = {10.1109/ISEDA70083.2026.11751476}
}

@inproceedings{mai2026cgg,
  author    = {Wenjin Mai and Xuan Zeng and Zhaori Bi},
  title     = {Causally-Grounded Generation: {LLM}-Based Analog Circuit Synthesis via Causal Hierarchy},
  booktitle = {2026 International Symposium of Electronics Design Automation (ISEDA)},
  pages     = {209--214},
  year      = {2026},
  doi       = {10.1109/ISEDA70083.2026.11751514}
}

@inproceedings{uhlich2026spicemixer,
  author    = {Stefan Uhlich and Ya{\u{g}}{\i}z Gen{\c{c}}er and Andrea Bonetti and Arun Venkitaraman and Chia-Yu Hsieh and Eisaku Ohbuchi and Lorenzo Servadei},
  title     = {Spicing up Genetic Netlist Generation with {LLMs}},
  booktitle = {Proceedings of the 8th ACM/IEEE International Symposium on Machine Learning for CAD (MLCAD)},
  year      = {2026},
  eprint    = {2608.23317},
  archivePrefix = {arXiv},
  note      = {DOI 10.1145/3831599.3840324 listed on arXiv, not yet registered}
}

@article{zhang2026razavibench,
  author  = {Zhishuai Zhang and Oscar Toomey and Taekwang Jang},
  title   = {{Razavi-Bench}: Tracking {AI} Progress in Analog Circuit Reasoning},
  journal = {arXiv preprint arXiv:2611.20935},
  year    = {2026}
}

@inproceedings{li2026sganalog,
  author    = {Yueting Li and Weihang Ding},
  title     = {{SGAnalog}: An End-to-End Circuit Benchmark from Open-Source Silicon Tapeouts},
  booktitle = {NeurIPS 2026 Workshop on AI for Chip Design},
  year      = {2026},
  eprint    = {2610.03934},
  archivePrefix = {arXiv}
}

@article{shi2025amsbench,
  author  = {Yichen Shi and Ze Zhang and Hongyang Wang and Zhuofu Tao and Zhongyi Li and Bingyu Chen and Yaxin Wang and Zhen Huang and Xuhua Liu and Quan Chen and Zhiping Yu and Ting-Jung Lin and Lei He},
  title   = {{AMSbench}: A Comprehensive Benchmark for Evaluating {MLLM} Capabilities in {AMS} Circuits},
  journal = {arXiv preprint arXiv:2505.24138},
  year    = {2025}
}

@inproceedings{liu2026analogverifier,
  author    = {Yanfang Liu and Mingjun Wang and Peng Xu and Rongliang Fu and Bei Yu and Tsung-Yi Ho},
  title     = {{AnalogVerifier}: A Neuro-Symbolic Framework for Analog Circuit Verification},
  booktitle = {Proceedings of the 43rd International Conference on Machine Learning (ICML)},
  series    = {Proceedings of Machine Learning Research},
  volume    = {306},
  pages     = {78868--78924},
  publisher = {PMLR},
  year      = {2026}
}
```

---

## Recommended actions

1. Replace the 4 MISMATCH entries with the Section 2 versions. `bao2026analogagent` is cited in the paper, so that one matters most.
2. Remove the unresolvable DOIs from `oh2026atlas` (cited) and `leibl2026loadbench`, or check them again before camera-ready.
3. In the two docs:
   - Replace the GFlow-SAEA DOI with 10.1109/TCSI.2026.3728861, and drop the name "GFlow-SAEA" unless the full text confirms it.
   - Replace the AnalogVerifier knot.forkjoin.ai link with the PMLR URL.
   - Mark the NEMESIS repository as v1 code.
   - Update AnalogAgent to KDD 2026.
4. Update CITATION_AUDIT.md to cover all 72 entries and to reflect the corrections above.
5. Candidates to add as cited baselines or related work:
   - **SLIC** (NeurIPS 2026; open code and benchmark).
   - **PVTSizing 2.0** and **PPAAS / RSizing / RASNIL / AnaCraft / HR²**, for PVT.
   - **White-Box Reasoning** and **White-Op**, for gm/Id and white-box LLM design.
   - **AnalogGym-Opt**, an open, matched AnalogGym framework.
   - **SGAnalog** and **Razavi-Bench**, as benchmarks.
