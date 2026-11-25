# A U.S. Sustainability Race

### Ranking Cities to Host the 2029 Super Bowl

**2025 High School Mathematical Contest in Modeling (HiMCM) — Finalist**

Team #17032

## Overview

This project develops a quantitative decision-making framework
for evaluating the environmental sustainability of potential
host cities for major sporting events.

The study evaluates 30 NFL cities using 16 sustainability
indicators across six environmental and socioeconomic categories.

![NFL City Distribution](figures/maps/nfl_city_star_map.png)

## Mathematical Methodology

- Min-max normalization of sustainability indicators
- Shannon entropy weighting
- CRITIC objective weighting
- Combined Weights Method (CWM)
- Pearson correlation analysis
- Linear regression forecasting for 2029
- TOPSIS comparative analysis
- Monte Carlo weight perturbation and Kendall's Tau
- Sensitivity analysis under 20% and 50% weight variations
- Geospatial analysis and visualization

## Research Results

The original competition model produced the following rankings:

| Rank | City | CWM Score |
|---|---|---:|
| 1 | New York | 65.60 |
| 2 | Los Angeles | 57.34 |
| 3 | Seattle | 46.59 |
| 4 | Santa Clara | 43.19 |
| 5 | Washington D.C. | 42.22 |

Seattle was identified as the strongest first-time host candidate.

The paper reports a mean Kendall's Tau of 0.993 for the
CWM model across 1,000 weight perturbation simulations.

The framework was also extended to international sporting
events, evaluating potential FIFA World Cup host countries.

![Sustainability Map](figures/maps/nfl_state_sustainability_map.png)

## Repository Structure

- `src/visualization/` — Python geospatial visualization scripts
- `data/raw/` — Original datasets and competition workbook
- `data/geospatial/` — Geographic boundary datasets
- `figures/maps/` — Geographic visualizations
- `paper/` — Original competition research paper
- `docs/` — Supplementary project materials

## Installation

```bash
python3 -m pip install -r requirements.txt
```

## Running Visualizations

Run from the repository root:

```bash
python3 src/visualization/citydots.py
python3 src/visualization/dots.py
python3 src/visualization/finalmap.py
```

## Research Paper

[Read the original HiMCM submission](paper/HiMCM_2025_Research_Paper.pdf)

[Original research workbook](data/raw/HiMCM%20Data.xlsx)

## Data Sources

Geographic boundary data:

- U.S. Census Bureau, 2018 Cartographic Boundary Files
- Natural Earth, Admin 0 Countries, version 5.1.1

Additional environmental and socioeconomic data sources
are documented in the research paper's references.

## Reproducibility

The geospatial visualization scripts have been runtime tested.

The original research workbook, reported numerical results,
and mathematical methodology are preserved. Some original
numerical modeling implementations are not currently included,
so full end-to-end numerical reproducibility is not established.

## Contributors

This research was conducted collaboratively by HiMCM Team #17032.

The original competition paper includes the team's report
on the use of AI-assisted tools.


## Robustness Analysis Code

`src/analysis/weight_perturbation.py` contains the core
Kendall's Tau and Monte Carlo weight perturbation functions
recovered from Appendix A of the original competition paper.

The functions require a normalized indicator matrix and
its corresponding weight vector.

The original experiment's input matrix and exact weight
configuration still require verification.

## Supplementary Research Materials

- [Official 2025 HiMCM Problem B](docs/2025_HiMCM_Problem_B.pdf)
- [Research Poster](docs/Research_Poster.pdf)

The supplementary research poster extends the original
HiMCM study through statistical hypothesis testing,
indicator weight analysis, and visual comparisons
of sustainability performance across candidate cities.
