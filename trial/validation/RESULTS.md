> English translation of the original record, `RESULTS.zh.md`, which was written in Chinese.


# Validation results on new samples (2026-12-22)

> **Later correction (same day):** after the second review the data tables were checked. All 10 DESeq2 hits below have fewer than 7 replicates, so **none of them can trigger the problem**, not just 2. The code judgments are unchanged. See the [second review](../second-review/RESULTS.md).

The criteria are in [PROTOCOL.md](PROTOCOL.md), written before the download. The script and rules were not changed during validation. Everything is static reading.

## Conclusion

**By the rule set in advance, the script is kept.** 45 new projects gave 12 hits. By the stricter count 1/12 (8%) are false, below the 50% limit. The hits come from only 4 projects, so the evidence is still limited.

## Judgments

| Judgment | Hits | Location |
| :--- | ---: | :--- |
| Clear | 11 | DESeq2 21885656: 5; DESeq2 24082100: 5; PyTorch 4895203: 1 |
| Conditional (counted as false) | 1 | ERA5 25329770: downloads only 2024 by default; holds only if a user asks for 2000-2006 |
| False | 0 | |

| Count | False share | 95% interval |
| :--- | :--- | :--- |
| Stricter, by hit (decides) | 1/12, 8% | 0.2%-38% |
| Stricter, by project | 1/4, 25% | 0.6%-81% |
| Looser, by hit | 0/12 | 0%-26% |

Intervals are exact (Clopper-Pearson). The per-hit intervals assume independent hits, but 10 hits come from 2 projects, so the real uncertainty is larger and the per-project interval should be read alongside.

## Misses

1 project was clearly missed: PyTorch 4486327. It pins torch 1.4.0 and passes a transform that uses `np.random` to a dataset built into torchvision. The project has no custom Dataset, so the rule cannot see it. By project, 3 of 4 clear projects were found. The rule was not changed; this was left for the next version.

## A hit is not an effect

- For 2 hits in 24082100 the code states only 6 samples per group. By default DESeq2 needs at least 7 replicates to replace outliers, so the problem **cannot occur** there.
- The replicate counts of the other 8 DESeq2 hits are not visible in the code and were not checked at this point.
- The 11 clear hits therefore refer to code conditions only and are not 11 errors.

## Limitations

- ERA5 has only 1 hit, and a conditional one, so that rule is unproven. PyTorch also has only 1. The conclusion mainly concerns the DESeq2 rule.
- The gsynth and NMR rules are still untested on ordinary projects.
- Claude was the only judge at this point; the second review came later.
- Samples are small Zenodo archives, so prevalence cannot be inferred.

## Sample

DESeq2 18, PyTorch 18, ERA5 9, as planned. Records and authors seen in round 1 were skipped. With at least 10 hits, no further batch was drawn.
