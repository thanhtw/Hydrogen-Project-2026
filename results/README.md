# Results: start here

Read the [illustrated research-results guide](../RESEARCH_RESULTS.md) first. It explains the two research questions, uses individual figures, reports current evidence, and identifies analyses still needed. The [technical README](../README.md) contains exact data mappings and research methods.

## Which folder should I use?

| Location | Purpose | Status |
|---|---|---|
| `images/` | Canonical figures from the revised workflow | Use for the current research-results guide |
| `.analysis/` at project root | Saved selected models, candidate profiles and evaluation JSON | Internal artifacts; not figure exports |
| `gra_shap_analysis/`, `individual_charts/`, `reference_style_images/` | Earlier visualization/explanation exports | Historical; may predate target-description corrections |
| Original dataset folders directly under `results/` | Initial CSVs, figures and saved models | Historical analysis snapshot; not the revised workflow output |
| `summary.csv`, `run_manifest.json` | Initial combined metrics/settings | Historical; use revised `.analysis/` metadata for current results |

Earlier files are preserved for traceability. Do not select a chart from an old folder solely because its appearance or score looks better. In particular, older pilot stage-1 figures may still say methane even though the owner clarified the target as HPR.

## Navigate the canonical figures

| Dataset | Same-day estimation and importance | Next-day own-stage forecast | Provisional same-day stage link |
|---|---|---|---|
| Lab HPR | [Figures](images/lab_scale_2l_1st_stage/current_observation/) | [Figures](images/lab_scale_2l_1st_stage/one_observation_ahead/) | Not applicable to stage 1 |
| Lab MPR | [Figures](images/lab_scale_2l_2nd_stage/current_observation/) | [Figures](images/lab_scale_2l_2nd_stage/one_observation_ahead/) | [Comparison](images/lab_scale_2l_2nd_stage/phase_link/phase_link_comparison.png) |
| Pilot HPR | [Figures](images/pilot_scale_1st_stage/current_observation/) | [Figures](images/pilot_scale_1st_stage/one_observation_ahead/) | Not applicable to stage 1 |
| Pilot MPR | [Figures](images/pilot_scale_2nd_stage/current_observation/) | [Figures](images/pilot_scale_2nd_stage/one_observation_ahead/) | [Comparison](images/pilot_scale_2nd_stage/phase_link/phase_link_comparison.png) |

## Read each analysis in this order

1. `model_and_feature_selection.png`: model, input count, validation MSE and held-out scores.
2. `mse_vs_feature_count.png` and `r2_vs_feature_count.png`: separate validation tradeoff charts.
3. `test_mse_by_model.png` and `test_r2_by_model.png`: independent evaluation of the tested candidates; model selection was by validation, not these test rankings.
4. `production_timeline_held_out.png`: behavior on unseen observations. Use `production_timeline_full.png` only with its fitted-development/test distinction.
5. `predicted_vs_experimental.png`: held-out scatter of the validation-selected predictor.
6. In `current_observation/`, `gra_ranking.png`, `gra_rank_stability.png`, `shap_all_feature_rf.png`, `shap_feature_importance.png`, and `shap_selected_model_test.png`: feature interpretation with distinct model/sample contexts.

Within each stage-2 `phase_link/`, `without_phase1/` and `with_phase1/` contain paired evaluation figures; `phase_link_comparison.png` compares their test MSE. This is same-day estimation. A combined upstream-history → next-day MPR experiment is still proposed work, as explained in the illustrated guide.

Each PNG contains one chart or one table. No ZIP file is needed. Reproduce canonical figures with `python -m hydrogen_gra` from the project root.
