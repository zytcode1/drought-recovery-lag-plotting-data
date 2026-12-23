# Plotting data & reproduction code — Recovery lag of respiration and photosynthesis shapes post-drought net carbon exchange

This repository accompanies the manuscript

> **Recovery lag of respiration and photosynthesis shapes post-drought net
> carbon exchange**

It provides the direct plotting data behind the four main-text figures as
Excel workbooks, plus self-contained scripts that read **only** these
workbooks and regenerate the figures exactly, so that editors and
reviewers can inspect every value and reproduce every panel.

## Repository layout

```
├── Fig1_plotting_data.xlsx     direct plotting data behind Figs. 1–4
├── Fig2_plotting_data.xlsx     (one workbook per figure; each starts
├── Fig3_plotting_data.xlsx      with a README sheet, then one sheet
├── Fig4_plotting_data.xlsx      per figure panel)
├── code/                       figure scripts reading ONLY the workbooks
├── figures/main/               reference outputs (fig1–4 png/tiff/svg)
└── requirements.txt
```

## Reproducing the figures

```bash
pip install -r requirements.txt
cd code
python fig1_study_sites.py    # writes ../figures/main/fig1.png/.tiff/.svg
python fig2_carbon_budgets.py # fig2
python fig3_gradients.py      # fig3
python fig4_controls.py       # fig4
```

Each script reads its figure's workbook (`../Fig<N>_plotting_data.xlsx`)
and regenerates the corresponding figure into `figures/main/`. On the
authors' machine (Python 3.11, numpy 2.0, pandas 2.3, matplotlib 3.10)
the regenerated PNGs are byte-identical to the figures in the
manuscript; with other library versions the numeric content is identical
and only pixel-level rendering may differ.

Fig. 1's map panel additionally needs `cartopy` and `geopandas`
(Natural Earth 110 m land data are downloaded automatically on first
use). The remaining panels and figures need only numpy / pandas /
matplotlib / scipy / openpyxl.

## Scripts

| Script | Output | Reads (sheets of Fig<N>_plotting_data.xlsx) |
|---|---|---|
| `code/fig1_study_sites.py` | Fig. 1 | a_site_map, bcd_example_trajectories, bcd_recovery_days, efg_lag_values |
| `code/fig2_carbon_budgets.py` | Fig. 2 | a_scatter_points, a_binned_medians, a_spearman, b_mirror_means, c_sink_source_transitions, d_budget_anatomy |
| `code/fig3_gradients.py` | Fig. 3 | a_pathway_shares, b_median_lag, c_mirror_means, d_sink_to_source |
| `code/fig4_controls.py` | Fig. 4 | a_grid, b_confusion_*, c_oof_predictions_*, (c_binned_curve is recomputed inline) |

`code/plot_common.py` is the shared module (plotting style, colour
scheme, site-cluster bootstrap helpers) imported by the scripts.

## Excel workbooks

Each workbook starts with a `README` sheet describing its sheets,
followed by one sheet per figure panel. Uncertainty intervals are
site-cluster bootstrap 95% confidence intervals unless noted otherwise.

| Workbook | Sheets | Content |
|---|---|---|
| `Fig1_plotting_data.xlsx` | a_site_map | Coordinates of the 359 FLUXNET study sites and their climate class (humid / drylands); example events of panels b–d are flagged |
| | bcd_example_trajectories | Drift-corrected z trajectories of GPP and Reco for the three example events (days relative to event end) |
| | bcd_recovery_days | Recovery day of each flux and the resulting lag for the three example events |
| | efg_lag_values | Event-level recovery lag underlying the histograms (panels e–g) |
| | efg_histogram_stats | Median lag with 95% CI and the pathway shares shown in the pies |
| `Fig2_plotting_data.xlsx` | a_scatter_points | Event-level lag versus cumulative drift-corrected NEE anomaly |
| | a_binned_medians | Binned median anomalies with 95% CI (error-bar series of panel a) |
| | a_spearman | Cluster-bootstrapped Spearman correlations annotated in panel a |
| | b_mirror_means | Mean cumulative anomaly by lag sign (bars of panel b) |
| | c_sink_source_transitions | Share of events switching sign of the window-integrated NEE between control and event year |
| | d_budget_anatomy | Mean cumulative anomaly of the three event windows and the lag-window share annotation |
| `Fig3_plotting_data.xlsx` | a_pathway_shares | Share of events ending in each recovery pathway, by climate class and vegetation type (`label_*` columns are the in-figure integer labels) |
| | b_median_lag | Median recovery lag with 95% CI |
| | c_mirror_means | Mean cumulative drift-corrected NEE anomaly by lag sign |
| | d_sink_to_source | Share of Reco-first events switching from sink to source |
| `Fig4_plotting_data.xlsx` | a_grid | Reco-first share of events stratified by suppression-asymmetry tercile and soil-rewetting-rate tercile, per drought type |
| | b_confusion_AD / _SD / _AD+SD | Row-normalised confusion matrices of the nine-factor pathway model (diagonal = recall) |
| | c_oof_predictions_AD / _SD / _AD+SD | Out-of-fold observed versus predicted recovery lag of the exact-lag regression |
| | c_binned_curve | 15-day binned curve drawn on top of the scatter of panel c |

## Citation

If you use these data, please cite the manuscript (under review).

## Contact

Please contact the corresponding author via the manuscript submission
system for any questions about these data.
