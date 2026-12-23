# Test runs of the self-checks (2026-12-22, Linux)

## Simulated and made-up data

| Self-check | Environment | Should flag | Should not flag |
| :--- | :--- | :--- | :--- |
| DESeq2 | DESeq2 1.50.2, simulated data | 10 per group with an outlier: 1 | 3 per group, 6 per group, paired design, replacement off, outlier in a small group: all 0 |
| gsynth | gsynth 1.2.1, `simdata` from the package | `EM = TRUE` with `"parametric"`: shown correctly | `EM = FALSE`, or `"nonparametric"`: shown correctly |
| PyTorch | 1.8.0 | both lines True | 1.10.2: both lines False |
| ERA5 | xarray 2026.12.0, made-up files | upper levels in 2000, 2003, 2006: True | 1999, 2010, or lower levels only: False |
| NMR | Python 3.13, empty made-up files | shuffled order: mismatched files listed | matching order: False |

The gsynth self-check only shows the version and arguments, so users must compare them with the entry. Version 1.3.0 was not run.

## Real public data

Scripts are in `real/`.

| Self-check | Data | Result |
| :--- | :--- | :--- |
| DESeq2 | [Raw RNA-seq counts from patients with ataxia-telangiectasia](https://doi.org/10.5281/zenodo.20662079), CC BY 4.0 | 10 patients vs 10 controls: 142. Reduced to 3 vs 3: 0. Paired design: 0 |
| gsynth 1.2.1 | US state tax data in the [Green and Aronow repository](https://github.com/beniaminogreen/green_aronow_2026_replication) | `"parametric"` shown correctly; when `EM` is passed as a variable, only the variable name is shown |
| PyTorch | 1,797 real images of handwritten digits (scikit-learn digits), our own loader; Ubuntu 24.04, fork, 2 workers | We counted distinct 64-value noise vectors, one per image and epoch. 1.8.0: only 901 over two epochs instead of 3,594. 1.10.2, or reseeded: 3,594. This agrees with the self-check |
| ERA5 | Low-resolution ERA5 from [WeatherBench 2](https://github.com/google-research/weatherbench2) | Upper levels in 2003 and across 1999/2000: True. 2010, or 2003 with pressure levels of 500 hPa or greater only: False |
| NMR | not tested on real data | |

Follow-up on the DESeq2 example: of 6,228 significant genes, 10 change direction after apeglm shrinkage, and all 10 have replaced counts. With `minReplicatesForReplace = Inf` no significant gene changes direction, but those 10 genes are then flagged as outliers and get no adjusted p-value (NA), so they can no longer be called significant. Details are in `real/deseq2_flips.csv` and the environment in `real/deseq2_sessionInfo.txt`.

As a direct control, `real/deseq2_count_source.R` keeps the same fit and tests and changes only the counts used for shrinkage. With the original counts, 10 significant genes change direction under both `apeglm` and `normal`; with the replaced counts, 0 do. DESeq2 1.50.2 has no `useReplaced` argument, so the replaced counts were put into the object after fitting; the option itself was not run.

These are our own simple comparisons. They do not adjust for sex or age, are not the original authors' analysis, and do not show that their conclusions are wrong.
