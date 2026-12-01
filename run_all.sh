#!/usr/bin/env bash
# Regenerate the tables of the article and supplement from data/*.csv (written to Tables/) and check every
# number of the manuscript and supplement against the data (results/reproduced_numbers.csv).
set -euo pipefail
cd "$(dirname "$0")"
PY="python3 -I"
$PY tools/make_main_tables.py         # Table 1, Tables 2-4, list of other GIC frameworks in Table S3
$PY tools/make_mllm_table.py          # Table 5
$PY tools/technique_matrix.py         # Table 6
$PY tools/build_tables.py             # Tables S3, S6, S8, S9, S11-S14, S16-S18
$PY tools/make_gic_results.py         # Table S4
$PY tools/make_assignment_table.py    # Table S5
$PY tools/make_results_tables.py      # Tables S7, S10, S15
$PY tools/reproduce.py                # results/reproduced_numbers.csv
