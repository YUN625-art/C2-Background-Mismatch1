# Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity

This repository contains the manuscript, figures, experiment code and derived
results for:

> **Reliable Evaluation of Sequential C2 Detection under Background
> Heterogeneity: Effects of Count Cues, Temporal Structure, and Null-Model
> Estimation**
>
> Xi Yao, Yan Feng, Fuxing Wang

The paper studies how background construction, temporal structure and
null-rate estimation affect the evaluation of sequential command-and-control
(C2) detectors. It combines an information-theoretic analysis, controlled
semi-synthetic experiments and cross-background/external checks.

## Repository layout

```text
paper/
  paper.pdf             two-column manuscript (submission version)
  paper.tex             LaTeX source
  references.bib        43-entry BibTeX database
  elsarticle.cls        Elsevier class file
  figs/                 fig1-fig10 (PDF and PNG), fig2_source.pptx

supplementary/
  Supplementary_material.pdf
  Supplementary_material.tex

code/                   experiment and figure scripts
results/                derived JSON results and gap pools
data/                   data availability notes; raw data are not redistributed
```

## Data

The raw datasets are public and are **not** included in this repository.

| Dataset | Source |
|---|---|
| TQH-C2 | Zenodo, DOI [10.5281/zenodo.23902887](https://doi.org/10.5281/zenodo.23902887) |
| CTU-13 | Stratosphere IPS, <https://stratosphereips.org/category/dataset.html> |
| CTU-SME-11 | Zenodo, DOI [10.5281/zenodo.7958258](https://doi.org/10.5281/zenodo.7958258) |
| CIC-IDS2017 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/ids-2017.html> |
| IoT-23 | Zenodo, DOI [10.5281/zenodo.4743746](https://doi.org/10.5281/zenodo.4743746) |

`results/gap_pool.npy`, `gap_pool_ctusme.npy` and `gap_pool_cicids.npy` are
derived benign gap pools. They are included so that the figures and tables can
be regenerated without rebuilding the pools.

## Environment

Python 3.11+ with:

```bash
pip install -r requirements.txt
```

The neural baselines use PyTorch; a CPU build is sufficient.

## Reproduction

The scripts were developed on Windows and contain absolute paths such as
`F:\dataset\...` and `F:\JNCA\work\...`. Before running, replace those paths
with the corresponding locations on your machine. The scripts do not download
data automatically.

Suggested order (all experiments use a fixed random seed unless noted):

```text
# background pools (requires CTU-SME-11 and CIC-IDS2017)
code/build_background_pools.py          -> gap_pool_ctusme.npy, gap_pool_cicids.npy

# core cross-fitted experiments
code/unified.py                         -> unified_results.json
code/bootstrap_unified.py               -> bootstrap_unified_results.json
code/crossfit_detection.py              -> crossfit_detection_ctu.json (CTU-13)
code/crossfit_detection.py              -> crossfit_detection_ctusme.json (TRACE_POOL=ctusme)
code/crossfit_detection.py              -> crossfit_detection_cicids.json (TRACE_POOL=cicids)

# protocol and null-estimation variants
code/protocol_factorial.py              -> protocol_factorial_results.json
code/null_construction_sensitivity.py   -> null_construction_results.json
code/benign_history_reference.py        -> benign_history_results.json
code/count_only_baseline.py             -> count_only_results.json
code/background_block_resampling.py     -> background_block_results.json
code/neural_baselines.py                -> neural_baseline_results.json

# later additions
code/p0_experiments.py                  -> s2_cross_background.json, block_b0b1.json, fixed_far.json
code/s2_warm_sensitivity.py             -> s2_warm_sensitivity.json
code/timing_control.py                  -> timing_control_results.json
code/overdispersion_sensitivity.py      -> overdispersion_sensitivity.json
code/iot23_external.py                  -> iot23_external_results.json
code/iot23_split.py                     -> iot23_split_results.json

# CTU-13 checks
code/ctu13_end_to_end.py                -> ctu13_end_to_end_results.json
code/ctu13_rho_sensitivity.py           -> ctu13_rho_sensitivity_results.json
code/exact_power.py                     -> Table 2 reference values
```

Figure scripts:

```text
code/make_auc_heatmap.py            -> fig1
code/make_information_rates.py      -> fig3
code/make_detection_curves.py       -> fig4 and fig5
code/make_cross_background.py       -> fig6
code/make_new_figs.py               -> fig7, fig8, fig9
code/make_overdispersion_fig.py     -> fig10
```

`fig2` is a hand-drawn protocol schematic; its PowerPoint source is
`paper/figs/fig2_source.pptx`.

## Compiling the paper

From `paper/`:

```bash
xelatex paper
bibtex paper
xelatex paper
xelatex paper
```

`paper.tex` uses `elsarticle.cls` and `references.bib`, both included.

## Results

The main numerical results are in `results/`:

| File | Used for |
|---|---|
| `unified_results.json` | Table 8, Figure 7, Figure 8 |
| `bootstrap_unified_results.json` | Figure 8 confidence intervals |
| `crossfit_detection_ctu.json` | Table 4, Figure 4, Figure 5 |
| `crossfit_detection_ctusme.json` | Table 8 (CTU-SME-11) |
| `crossfit_detection_cicids.json` | Table 8 (CIC-IDS2017) |
| `protocol_factorial_results.json` | Table 3, Table S2 |
| `null_construction_results.json` | Table 5 (S0-S2), Table S6 |
| `benign_history_results.json` | Table 5 (S3), Table S6 |
| `count_only_results.json` | Table 7 |
| `background_block_results.json` | Table 6 |
| `neural_baseline_results.json` | Table 7, Table S4 |
| `s2_cross_background.json` | Table 9 |
| `block_b0b1.json` | Table S8 |
| `fixed_far.json` | Table 10 |
| `s2_warm_sensitivity.json` | Table S12 |
| `timing_control_results.json` | Figure 9 |
| `overdispersion_sensitivity.json` | Figure 10, Table S11 |
| `iot23_external_results.json` | Table S9 |
| `iot23_split_results.json` | Table S10 |
| `multiseed_results.json` | Table S14 |
| `seq_stats.json` | Table S15, Figure S1 |
| `s4_historical_baseline.json` | Table S16 |
| `profileC_detectonly.json` | Table S17 |
| `hostday_far.json` | Table S18 |
| `ctu13_end_to_end_results.json` | CTU-13 stress test |
| `ctu13_rho_sensitivity_results.json` | CTU-13 rho distribution |

## Citation

If you use this repository, please cite the manuscript. A `CITATION.cff` file is
provided for GitHub's citation support.

## License

Code is released under the MIT License (see `LICENSE`). The manuscript,
figures and derived data remain subject to the journal's policies and to the
licenses of the original datasets; see the data section above.
