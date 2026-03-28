# Adverse Drug Event Signal Detection
### FDA FAERS Pharmacovigilance Analysis | Python · pandas · matplotlib · seaborn

---

## Overview

This project detects adverse drug event (ADE) safety signals from the FDA's Adverse Event 
Reporting System (FAERS) — the same public database used by pharmacovigilance teams at 
pharmaceutical and medical device companies.

The core methodology implements **Proportional Reporting Ratio (PRR)**, an industry-standard 
disproportionality analysis method used by regulatory bodies including the FDA and EMA to 
identify drug-reaction pairs that are reported more frequently than expected by chance.

---

## Dataset

- **Source:** FDA FAERS Public Dashboard — 2025 Q4 Quarterly Data Files
- **Scale:** ~1.9M drug-reaction records across 4,697 unique drugs and 12,724 unique reactions
- **Files used:** DRUG, REAC, DEMO quarterly ASCII files

---

## Methodology

### 1. Data Ingestion
- Loaded and merged three FAERS files (DRUG, REAC, DEMO) on `primaryid`
- Filtered to **Primary Suspect (PS)** drugs only — drugs most likely responsible for the reaction

### 2. Data Cleaning
- Standardized drug names (uppercase, strip whitespace) to resolve name inconsistencies
- Removed 565,699 duplicate drug-reaction pairs
- Filtered 228 records with impossible age values (outside 0–120 range)
- Final clean dataset: **1,332,537 records**

### 3. PRR Calculation

For each drug-reaction pair:
```
PRR = (a / (a+b)) / (c / (c+d))
```

| Variable | Meaning |
|----------|---------|
| a | Reports of drug X with reaction Y |
| b | Reports of drug X without reaction Y |
| c | Reports of all other drugs with reaction Y |
| d | Reports of all other drugs without reaction Y |

**Signal criteria:** PRR ≥ 2.0 AND report count ≥ 3

---

## Key Findings

### Strongest Signals Detected
| Drug | Reaction | Reports | PRR |
|------|----------|---------|-----|
| PARAGARD T 380A | Abnormal Uterine Bleeding | 200 | 8,013 |
| PARAGARD T 380A | Device Expulsion | 357 | 5,269 |
| FENFLURAMINE | Pulmonary Valve Incompetence | 57 | 5,797 |
| ALENDRONIC ACID | Atypical Femur Fracture | 3 | 5,345 |

> These signals align with known FDA safety communications — validating the PRR implementation.

### DUPIXENT (Dupilumab) — Deep Dive
Top signals for the most-reported drug in this dataset:

| Reaction | Reports | PRR |
|----------|---------|-----|
| Eyelid Skin Dryness | 43 | 174.9 |
| Eosinophilic Oesophagitis | 322 | 119.1 |
| Atopic Dermatitis | 4,886 | 83.9 |

> All three are documented adverse effects in Dupixent's FDA prescribing information.

---

## Visualizations

| Chart | Description |
|-------|-------------|
| `chart1_top_signals.png` | Top 20 drug-reaction signals ranked by PRR |
| `chart2_dupixent_signals.png` | DUPIXENT-specific signal deep dive |
| `chart3_heatmap.png` | Drug × Reaction PRR heatmap |
| `chart4_report_volume.png` | Report volume by top 15 drugs |
| `chart5_prr_vs_reports.png` | Signal strength vs evidence base scatter plot |

---

## Project Structure
```
faers-signal-detection/
├── data/                  # Raw and processed FAERS files (not tracked in git)
├── outputs/               # Generated charts
├── src/
│   ├── ingest.py          # Data loading and merging
│   ├── clean.py           # Data cleaning pipeline
│   ├── analysis.py        # PRR signal detection
│   └── visualize.py       # Chart generation
├── notebooks/
│   └── exploration.ipynb  # Initial data exploration
├── requirements.txt
└── README.md
```

---

## Setup & Usage
```bash
# Clone the repo
git clone https://github.com/AbhishekKale97/faers-signal-detection.git
cd faers-signal-detection

# Install dependencies
pip install -r requirements.txt

# Download FAERS quarterly data from:
# https://fda.gov/drugs/questions-and-answers-fdas-adverse-event-reporting-system-faers/fda-adverse-event-reporting-system-faers-latest-quarterly-data-files
# Place .txt files in the data/ folder

# Run pipeline
python src/ingest.py
python src/clean.py
python src/analysis.py
python src/visualize.py
```

---

## References
- FDA FAERS Public Dashboard: https://www.fda.gov/drugs/drug-approvals-and-databases/fda-adverse-event-reporting-system-faers
- Evans SJW et al. (2001) — Use of proportional reporting ratios for signal generation from spontaneous adverse drug reaction reports
