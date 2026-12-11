# Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity

This repository contains the manuscript, figures, experiment code and derived results for:

> **Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity: An Information-Theoretic and Empirical Study**
>
> Xi Yao, Yan Feng, Fuxing Wang

The paper studies how background construction and null-rate estimation affect the evaluation of sequential command-and-control (C2) detectors. It combines an information-theoretic analysis with controlled experiments on TQH-C2 and CTU-13 traffic.

## Repository layout

```text
paper/
  paper.pdf          two-column manuscript (submission version)
  paper.tex          LaTeX source
  references.bib        41-entry BibTeX database
  elsarticle.cls        Elsevier class file
  figs/                 fig1-fig5 (PDF and PNG), fig2_source.pptx

supplementary/
  Supplementary_material.pdf
  Supplementary_material.tex

code/                   experiment and figure scripts
results/                derived JSON results and the CTU-13 gap pool

data/                   data availability notes; raw data are not redistributed
```

## Data

The raw datasets are public and are **not** included in this repository.

| Dataset | Source |
|---|---|
| TQH-C2 | Zenodo, DOI [10.5281/zenodo.23902887](https://doi.org/10.5281/zenodo.23902887) |
| CTU-13 | Stratosphere IPS, <https://stratosphereips.org/category/dataset.html> |
| CIC-IoT2023 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/iotdataset-2023.html> |
| CTU-SME-11 | Zenodo, DOI [10.5281/zenodo.7958258](https://doi.org/10.5281/zenodo.7958258) |
| CIC-IDS2017 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/ids-2017.html> |

`results/gap_pool.npy` is a derived CTU-13 gap pool used to inject empirical background traffic. It is included so that the figure and table results can be regenerated without rebuilding the pool.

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

Suggested order:

```text
code/crossfit_detection.py             -> results/crossfit_detection_ctu.json
code/protocol_factorial.py             -> results/protocol_factorial_results.json
code/null_construction_sensitivity.py  -> results/null_construction_results.json
code/benign_history_reference.py       -> results/benign_history_results.json
code/count_only_baseline.py            -> results/count_only_results.json
code/background_block_resampling.py    -> results/background_block_results.json
code/neural_baselines.py               -> results/neural_baseline_results.json
code/ctu13_end_to_end.py               -> results/ctu13_end_to_end_results.json
code/ctu13_rho_sensitivity.py          -> results/ctu13_rho_sensitivity_results.json
code/exact_power.py                    -> Table 2 reference values
```

Figure scripts:

```text
code/make_auc_heatmap.py          -> fig1
code/make_information_rates.py    -> fig3
code/make_detection_curves.py     -> fig4 and fig5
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
| `crossfit_detection_ctu.json` | Table 4, Figure 4, Figure 5 |
| `protocol_factorial_results.json` | Table 3, Table S2 |
| `null_construction_results.json` | Table 5 (S0-S2), Table S6 |
| `benign_history_results.json` | Table 5 (S3), Table S6 |
| `count_only_results.json` | Table 7 |
| `background_block_results.json` | Table 6 |
| `neural_baseline_results.json` | Table 7, Table S4 |
| `ctu13_end_to_end_results.json` | CTU-13 stress test |
| `ctu13_rho_sensitivity_results.json` | CTU-13 $\rho$ distribution |

## Citation

If you use this repository, please cite the manuscript. A `CITATION.cff` file is
provided for GitHub's citation support.

## License

No license has been selected yet. Add a license before public release if you
intend the code to be reused; the manuscript and figures remain subject to the
journal's policies.
