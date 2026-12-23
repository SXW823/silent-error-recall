# Silent-error recall list

Known problems in research software and data that **raise no error but quietly change results**, with short self-checks so that researchers can see whether they need to look again.

Status: v0.5.0, proof of concept. The 5 entries have not been reviewed by domain experts, and nobody outside the project has tried the self-checks yet.

Preprint: [10.5281/zenodo.25576474](https://doi.org/10.5281/zenodo.25576474) (not peer reviewed). It describes the list, the self-checks and the trials.

## The first 5 entries

| Problem | Field | Evidence type |
| :--- | :--- | :--- |
| [gsynth understates standard errors](entries/gsynth-ifeem-parametric-se.yaml) | social science | `rerun`: 3 papers |
| [DESeq2 lfcShrink and p-values use different counts](entries/deseq2-lfcshrink-replaced-counts.yaml) | genomics | `rerun`: 190 cohorts, not peer reviewed |
| [NMR script depends on file order](entries/willoughby-hoye-nmr-file-order.yaml) | chemistry | `example`: a single case |
| [Repeated NumPy random numbers in PyTorch](entries/pytorch-numpy-worker-seed.yaml) | machine learning | `prevalence`: survey only |
| [ERA5 too cold in the lower stratosphere](entries/era5-stratosphere-2000-2006.yaml) | climate science | `official`: correction only |

## Start here: check your own analysis

Each entry has a very short self-check in `checks/` that you run inside your own analysis environment.

| Problem | Self-check | How to read it |
| :--- | :--- | :--- |
| DESeq2 | [deseq2.R](checks/deseq2.R) | 0, on the object exactly as returned by `DESeq()`, means you are not affected; above 0, review if you used `apeglm` or `normal` without `useReplaced = TRUE` |
| gsynth | [gsynth.R](checks/gsynth.R) | compare the version and arguments with the entry |
| PyTorch | [pytorch.py](checks/pytorch.py) | review if either line is True and your Dataset uses `np.random` |
| ERA5 | [era5.py](checks/era5.py) | if "Review needed" is True, check whether you already use ERA5.1 |
| NMR | [nmr.py](checks/nmr.py) | if "Review needed" is True, re-run as the entry describes |

All except NMR have been run on real public data. In one patient RNA-seq dataset the DESeq2 problem did occur: 10 significant genes changed direction. See the [test runs](tests/checks/README.md).

"Review needed" does not mean that your conclusion is wrong.

## Experimental: the code scanner

The scanner needs Python 3.9 or later and PyYAML. It only reads files. It does not run your code or use the network.

```
pip install pyyaml
python check.py your_project_folder
python tests/run_tests.py
```

**A hit means the code pattern matches, not that a result is wrong. No hit does not mean the code is safe.** Many problems also depend on data, and the scanner lists what you need to confirm.

What our tests showed:

- All 29 test cases written for the scanner pass.
- **Round 3, 80 new projects, v0.3:** of 30 hits, 18 were worth following up, 10 were not and 2 could not be determined. This formally passes the limit set in advance, but 17 of the 18 come from one project, and 6 of the 9 projects with hits had none worth following up or undetermined. The feature that reads replicate counts never worked on these projects. [Results](trial/round3/RESULTS.md)
- **Validation, 45 new projects, v0.2:** of 12 hits, 11 clearly met the code condition and 1 was conditional; 1 project was missed. All 10 DESeq2 hits had fewer than 7 replicates, so the problem could not occur there. [Results](trial/validation/RESULTS.md), [second review](trial/second-review/RESULTS.md)
- **First trial, 30 projects, v0.1:** poor enough to need fixing. [Results](trial/RESULTS.md)
- On the [gsynth reanalysis repository](https://github.com/beniaminogreen/green_aronow_2026_replication), v0.1 found all 18 matching calls and did not flag the 39 calls that do not match. That repository studies this very problem and does not represent ordinary projects.

So treat the scanner as a hint, not a detector. It does the same matching as v0.3; only its messages were translated.

Known limits:

- It can barely follow variables across files.
- It cannot tell whether code is ever executed.
- It reads exact versions only from `renv.lock`, `requirements*.txt` and `environment*.yml`.
- It does not scan Jupyter notebooks.
- The gsynth and NMR rules have not been tested on ordinary projects.

## What belongs on the list

An entry must meet all four conditions:

1. Silent: the program finishes normally with no clear warning, at least in the affected versions.
2. A defined range of affected versions or data periods.
3. A trigger that can be written down, both in code and in data.
4. An original source that anyone can open.

Not included: bugs that raise errors, ordinary interface changes, methodological debates and guesses without a source. Penn World Table is left out for now: there is re-run evidence of its effect, but it concerns continuing revisions across versions and is hard to write as a clear trigger.

## Evidence types

These say where the evidence comes from. They are not a ranking.

| Type | Meaning |
| :--- | :--- |
| `rerun` | published studies or public cohorts were re-run |
| `example` | shown in a single case |
| `prevalence` | how common it is, but not its effect on conclusions |
| `official` | an official correction only |

## Use of AI

Claude Opus 5.6 helped with the literature search, entries, scripts, data analysis and judgments of sampled projects. Gemini 4 Neon blind-reviewed 15 judgments from the validation round. The AI judgments have not been checked by a person or by domain experts. Please verify anything you rely on before using it.

## Contributing

Corrections and new entries are welcome as issues. Please include the affected versions, the trigger, a source and, if possible, a short self-check. Do not post unpublished data.

## Licence and citation

Code (`check.py`, `checks/`, `tests/`, and the scripts in `trial/`) is under the [MIT License](LICENSE). Entries, documentation and trial records are under [CC BY 4.0](LICENSE-CC-BY-4.0.md).

To cite this work, please cite the preprint:

> Wang, S. (2026). *A Recall List for Silent Errors in Research Software and Data: Five Structured Entries and a Proof-of-Concept Audit*. Zenodo. https://doi.org/10.5281/zenodo.25576474

This DOI is for version 1 of the preprint. [10.5281/zenodo.25576473](https://doi.org/10.5281/zenodo.25576473) always points to the latest version. Machine-readable details are in [CITATION.cff](CITATION.cff).
