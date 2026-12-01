<!-- TODO before publishing: replace data/tier1_coding.csv with the final coding of the 2,659-record systematic map
     (and add the final phase-2 decision and reason of every record to data/records_ids.csv), then run ./run_all.sh
     until it reports 0 mismatches. -->
# Beyond Generic Captions: review data and scripts

Data and scripts for the article *Beyond Generic Captions: Domain, Language, and Style Adaptation in Image Captioning*
(M. Jasrotia, H. Sharma, A. Kumar; IEEE Access, under review) and its supplementary material.

## Reproducing the tables and numbers

```bash
pip install -r requirements.txt
./run_all.sh
```

`run_all.sh` writes every table of the article and supplement to `Tables/` (LaTeX, with the same citations as the
article) and ends with `tools/reproduce.py`, which recomputes each count, share, ratio, κ and table cell reported in the
article and writes `results/reproduced_numbers.csv` (manuscript value, recomputed value, status).

## Contents

| Path | What it is | Used in |
|---|---|---|
| `protocol.md` | Review protocol and its deviations | Sec. II-A; Table S2 (items 24b–24c) |
| `search_strings.md` | Exact query strings of S1, S2, S3 (Scopus) and A1 (arXiv) | Sec. II-B; Table S1 |
| `data/search_log.csv` | Search dates, filters and hit counts | Sec. II-B; Table S1 |
| `data/dedup_counts.json` | Identification and de-duplication counts | Sec. II-B; Fig. 1 |
| `data/records_ids.csv` | Every screened record (record ID, source, year, DOI or arXiv ID) with the independent phase-1 decisions and reasons of both screeners for the 20% sample | Sec. II-B, II-D; Fig. 1 |
| `tools/coding_rules.yaml`, `data/tier1_coding.csv` | Keyword rules and coding of the systematic map | Sec. II-A, VIII; Table 8 |
| `data/frameworks.csv` | Extraction data of the frameworks reviewed in depth (pre-2021 rows are foundational and not counted) | Tables 2–4, 6; Tables S3, S6, S8, S9, S11–S14, S16, S17 |
| `data/tier2_provenance.csv` | Whether each framework was retrieved by the searches (with its record ID) or added by the authors | Sec. II-E; Fig. 1 |
| `data/gic_selection.csv` | Inclusion decision of each GIC framework | Sec. II-E; Table S3 |
| `data/peer_review_benchmark.csv` | Whether each framework is peer-reviewed and reports results on a public benchmark | Sec. II-E; Fig. 1 |
| `data/assignment_cases.csv` | Papers that needed the domain-assignment rule (R1–R4) | Sec. IV-B; Table S5 |
| `data/mllm_adaptation.csv` | MLLM- and LLM-based frameworks, with source pages | Sec. V-D; Table 5 |
| `data/technique_matrix.csv` | Keyword rules and counts of the architectural components | Table 6 |
| `data/datasets.csv` | Datasets | Sec. VI; Table S18 |
| `data/gic_results.csv` | MS COCO results of landmark captioners, each with its source page or table | Sec. V-A; Table S4 |
| `data/results_mic.csv`, `data/results_other.csv` | Reported benchmark results, each with its source page or table | Tables S7, S10, S15 |
| `data/surveys.csv` | Prior surveys compared | Table 1 |
| `references.bib` | References of the article and supplement cited in the tables | — |

## Scripts

| Script | Output |
|---|---|
| `tools/make_main_tables.py` | Table 1, Tables 2–4, list of the other GIC frameworks in Table S3 |
| `tools/make_mllm_table.py` | Table 5 |
| `tools/technique_matrix.py` | Table 6 and `data/technique_matrix.csv` |
| `tools/build_tables.py` | Tables S3, S6, S8, S9, S11–S14, S16–S18 |
| `tools/make_gic_results.py` | Table S4 |
| `tools/make_assignment_table.py` | Table S5 |
| `tools/make_results_tables.py` | Tables S7, S10, S15 |
| `tools/reproduce.py` | `results/reproduced_numbers.csv` |
| `tools/code_tier1.py` | Applies `tools/coding_rules.yaml` to titles, abstracts and keywords. It needs the Scopus exports, which are not redistributed; its output is `data/tier1_coding.csv`. |

## Data that are not redistributed

Scopus content is not shared: titles, abstracts, keywords, author lists, venues, Scopus record identifiers and links,
citation counts, and the screening workbooks built from them. Records are identified by DOI or arXiv ID; the queries in
`search_strings.md` reproduce the Scopus results. Bibliographic data of the cited works are in `references.bib`.

## Licence

Code (`tools/`, `*.sh`): MIT (`LICENSE`). Data and documentation: CC BY 4.0 (`LICENSE-DATA.md`).

## Citation

See `CITATION.cff`.
