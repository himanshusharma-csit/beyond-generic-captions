# Review protocol — *Beyond Generic Captions: A Survey of Domain, Language, and Style Adaptation in Image Captioning*

Structure follows PRISMA 2020 (Page et al., BMJ 2021;372:n71) and PRISMA-S for the search. Changes after this date are logged as numbered deviations in §12, with their date and reason. **Registration:** not registered; the protocol, search logs, and scripts are released with the paper instead (Data availability).

## 1. Review type and rationale
A systematic review with a **two-tier design**:
- **Tier 1 — systematic map.** Every record from the logged searches that meets the eligibility criteria (§4) is included and coded from title, abstract and keywords (sub-domain, task, caption language, caption style, year, MLLM use). **All counts, shares, trends and the PRISMA diagram come from Tier 1.**
- **Tier 2 — in-depth review.** A subset selected by an explicit rule (§8) is read in full and extracted into the framework and performance tables.

The design lets every count come from a reproducible search without requiring several thousand frameworks to be compared parameter by parameter.

## 2. Research questions
- **RQ1** How can IC research be organised across generic and domain-adapted settings so that the application domain, the caption language and the caption style are kept apart?
- **RQ2** How do architectures, datasets, evaluation metrics and **reported performance on shared benchmarks** differ between GIC and the DAIC sub-domains, and how far have multimodal large language models (MLLMs) been adopted in each?
- **RQ3** How are the eligible studies distributed across the taxonomy and over time **within the search scope**, and how sensitive is that distribution to the granularity of the taxonomy?
- **RQ4** Which problems remain open in each sub-domain, and what has been attempted for each?
(RQ1–RQ4 are stated in Section 2.1 of the manuscript.)

## 3. Information sources (PRISMA-S items 1–5)
| Source | Interface | Role | Date run |
|---|---|---|---|
| Scopus — S4 | scopus.com, Advanced search (Bennett University licence) | search of record | 2026-10-16 (re-export with abstracts; date confirmed by the authors) |
| Scopus — S5 | same | gap query for domain-native terms | 2026-10-16 (3,087 records) |
| Scopus — S6 | same | review articles → Table 1 only | 2026-10-16 (139 records) |
| arXiv — A1 | export.arxiv.org API | MLLM-era preprints | 2026-10-16 07:42 UTC |
| Backward citation chaining | reference lists of included studies and Table 1 surveys | other methods | during full-text stage |
Not searched: Web of Science (no institutional access); IEEE Xplore, ACM DL, ScienceDirect, SpringerLink separately (indexed in Scopus). Exact strings: `search_strings.md`. Exploratory runs S1–S3 (2026-10-13) are logged but not screened.

## 4. Eligibility criteria (operational; applied identically in every sub-domain)
A record is **eligible for the Tier-1 map** if all of the following hold:
1. **Task.** It proposes, adapts or evaluates a model whose output is a natural-language description of a still image (reason code I-F), or introduces a captioning dataset/benchmark (I-D) or a captioning evaluation metric (I-M). Included as captioning: dense, paragraph and region captioning; change captioning of a bitemporal image pair; report generation from medical images; captioning by prompting an MLLM when captioning is evaluated as such.
2. **Not a related task.** Records whose primary output is not a description (VQA, image–text retrieval, grounding, classification, text-to-image generation, attribute extraction, semantic communication) are coded R: listed only where the text discusses them, never counted.
3. **Modality.** Video, 3D, point-cloud and audio captioning are excluded (E2). A record covering images *and* video is eligible only if it reports an image-captioning evaluation separately.
4. **Publication.** Research contribution (not editorial, front matter, erratum or abstract only: E3); English full text (E4); published 2021–2026 (E5). Preprints are eligible and flagged.
5. **Surveys** of image captioning (I-S) go to the related-work comparison (Table 1), not to the framework map.
Reason codes are listed on the *Reasons* sheet of `screening.xlsx`. At full text, E6 (not obtainable), E7 (duplicate/superseded version) and E8 (insufficient description) are added.

**Pre-2021 works** (foundational frameworks, datasets, metrics) enter only through backward citation chaining. They appear in the tables marked *foundational* and are **excluded from every count and percentage**.

## 5. Selection process (PRISMA items 8, 16a)
1. **De-duplication** (`tools/dedup_records.py`): same DOI; same normalised title and year within Scopus; arXiv records matching a Scopus record by DOI or title are removed in favour of the peer-reviewed version. Every removed record and its match are kept in `data/records_all.csv`.
2. **Title/abstract screening** in `screening.xlsx`:
   - a **random 20% sample** of each source (seed 20261016; 1,571 records) is screened **independently** by Screener A (M. Jasrotia) and Screener B (H. Sharma), who do not see each other's decisions;
   - Screener A screens the remaining 80%; Screener B re-checks every *Uncertain*  (`make_screening.py --audit`);
   - *Uncertain* records proceed to the next stage.
3. **Agreement**: Cohen's κ with 95% CI on the dual sample, for the three-way and the binary (exclude vs. proceed) decision (`tools/kappa.py` → `kappa_report.txt`). If binary κ < 0.60, the screeners discuss the disagreements, refine the reason definitions, re-screen a fresh 10% sample, and report both values.
4. **Conflict resolution**: disagreements in the dual sample are resolved by discussion between A and B; unresolved cases are decided by the third author (A. Kumar). The consensus decision and reason are recorded in the *consensus* columns.
5. **Full text** (Tier-2 candidates, §8): the two screeners assess independently; κ is reported for this stage too.

## 6. Data collection and coding (PRISMA items 9–10)
- **Tier 1 coding** from title, abstract and keywords: sub-domain (assignment rules R1–R4, manuscript Section 4.2), task, caption language, caption style, year, venue type, MLLM use (yes/no). A script may pre-fill these from keywords; every pre-filled value is confirmed or corrected by Screener A, and B checks the same 20% sample.
- **Tier 2 extraction** from the full text into `data/frameworks.csv`: visual encoder, language decoder (1–2 words), architecture type (one word), datasets, metrics, clinical-efficacy metrics, language, style, training regime, and **every reported score with its page/table** (`data/results_*.csv`). Extraction by M. Jasrotia; H. Sharma checks a 20% random sample of rows against the PDFs.
- **Landmark coverage check:** widely cited landmark models (Oscar, LEMON, PaLI, mPLUG, Florence-2; R2GenCMN, METransformer, PromptMRG, MAIRA-1/2; Visual News; Chg2Cap) are checked against the Tier-1 map; any not retrieved is added via citation chaining and logged.

## 7. Quality appraisal (PRISMA item 11)
Five 0/1 items per Tier-2 framework (`quality.xlsx`, sheet *checklist*): Q1 peer-reviewed; Q2 standard public benchmark/split; Q3 at least two published baselines on the same data and metric; Q4 code, model or data publicly available; Q5 method fully specified (encoder, decoder, data, training regime, metrics). Q1–Q2 are pre-filled from the extraction data with their provenance; Q3–Q5 are assessed from the full text. The score is shown in the tables; entries scoring ≤ 2 are flagged *low evidence* in the text; **no entry is excluded on its score alone**.

## 8. Tier-2 selection rule
**Status:** approved by the authors in principle on 26 Oct 2026 but not applied (deviations D2 and D5); the frameworks reviewed in depth are an author selection.

A Tier-1 captioning framework is reviewed in depth if (a) **and** (b) **and** (c) hold:
- (a) peer-reviewed (Q1 = 1);
- (b) reports results on at least one public benchmark of its sub-domain (Q2 = 1);
- (c) it is among the **N = 3 most-cited** eligible frameworks of its sub-domain *and publication year* (Scopus "Cited by" in the S4/S5 export of 2026-10-16), **or** it is a landmark named in §6, **or** its sub-domain–year cell has ≤ 3 eligible frameworks (then all are taken).
For GIC, the inclusion criterion of manuscript Section 2.3 (`tools/gic_selection.py`) replaces (c). Ranking within year avoids penalising recent work for having had less time to be cited. Expected size: about 10 sub-domain/attribute groups × 6 years × 3 ≈ 180, plus landmarks and small cells. Frameworks in the current manuscript that fail the rule stay in the Tier-1 counts and may still be cited in the text, but leave the tables (a removal the authors approve case by case).

## 9. Synthesis (PRISMA items 13a–13f)
- Tier 1: counts and shares by sub-domain, task, year, language, style, MLLM use; sensitivity to taxonomy granularity (Table 15). Counts are described as **publication activity within the stated search scope** (Scopus + arXiv, 2021–2026, title/abstract/keyword terms in `search_strings.md`), not as the size of each research field.
- Tier 2: structured comparison tables and, where a shared benchmark exists, performance tables built only from reported numbers, with split, training regime and metric scale stated; no value is imputed.
- Statements of absence are worded "we found no study in the reviewed corpus that …" and checked against the Tier-1 map.

## 11. Limitations recorded in advance
Single bibliographic database (Scopus) plus arXiv; no Web of Science; English only; title/abstract/keyword search terms may still miss papers that describe captioning in other words (mitigated by S5 and citation chaining); dual screening on a 20% sample rather than all records; Tier 2 is a selection, so the tables are not exhaustive, while the counts come from Tier 1 (see D3–D5 for what was carried out).

## 12. Deviations from this protocol
Each deviation is listed below with its date and reason; earlier entries are never edited.

### Deviation D1 (25 Oct 2026): two-round title/abstract screening
- Round 1 (`screening_completed.xlsx`): disagreement resolution.
- Response: the criteria were revised (boundary between captioning and related tasks stated more explicitly; new exclusion code **E9**: captioning paper without a substantive contribution — existing pipelines, configuration comparisons or benchmarking only, no new method, technique, dataset, metric or finding) and all unresolved records were re-screened **jointly** by the two screeners (`screening_new.xlsx`, consensus column = final decision). 

### Deviation D2 (27 Oct 2026): reliability and verification checks as completed
- The audit of the round-2 exclusions coded R or E1 was prepared (382 of 923 carry a captioning term) but not carried out; these exclusions are reported as a limitation.
- Quality appraisal (§7): only Q1 (peer review) and Q2 (public benchmark) were assessed; the article reports them as publication type and benchmark availability, not as a quality appraisal.
- Frameworks whose own description is close to E9 (Elbedwehy et al. 2023; Elbedwehy & Medhat 2023; Poddar et al. 2023) remain in the in-depth tables and are listed as borderline in the article.
