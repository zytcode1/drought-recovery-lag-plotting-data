# Plotting data — Recovery lag of respiration and photosynthesis shapes post-drought net carbon exchange

This repository provides the direct plotting data behind the four main-text
figures of the manuscript

> **Recovery lag of respiration and photosynthesis shapes post-drought net
> carbon exchange**

so that editors and reviewers can inspect every value shown in the figures.

## Contents

One Excel workbook per main-text figure. Each workbook starts with a
`README` sheet explaining the sheets, followed by one sheet per figure
panel. Uncertainty intervals are site-cluster bootstrap 95% confidence
intervals unless noted otherwise.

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
