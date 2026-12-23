> English translation of the original record, `RESULTS.zh.md`, which was written in Chinese.


# Round 3 results (v0.3, 2026-12-22)

The criteria are in [PROTOCOL.md](PROTOCOL.md), written before the download. The script and rules were not changed in this round. Everything is static reading, with no second reviewer.

## Conclusion

**The round formally passes, but this is not enough to release the script as a reliable tool.** Of 30 "review" hits, 10 (33%) are not worth following up, below the 50% limit. But 17 of the 18 hits worth following up come from one script in one project. By project, 6 of the 9 projects with hits received only hits not worth following up.

**The new feature that reads replicate counts did not work.** It read no count for any of the 28 DESeq2 hits, so nothing was downgraded and the safety of downgrading was not tested.

## Sample

80 new projects: DESeq2 40, PyTorch 20, ERA5 20, as planned. Records and authors from the first two rounds were skipped.

## Judgments

| Judgment | Hits | Location |
| :--- | ---: | :--- |
| Code clear, replicates met | 18 | 24909360: 17; 24245151: 1 |
| Code clear, replicates not met | 6 | 23927597 (3 per condition); 24545249, 2 hits, and 25125155 (paired designs, 1 per cell); 24909360 lines 324 and 325 (at most 5) |
| Code clear, replicates unknown | 2 | 25156084 lines 139 and 239 (a package; depends on user data) |
| Conditional | 1 | 25156084 line 149 |
| False | 3 | 24561223 (the object passed to shrinkage was not fitted with `DESeq()`; the 12 samples in 6 groups are also too few); PyTorch 3838620 (the training dataset is never used in the project); ERA5 24862886 (highest level is 550 hPa) |

Every hit is listed in [judgments.csv](judgments.csv). Replicate evidence: for 24909360, `config/samples.tsv`, where group A has 7 samples after reperfusion; for 24245151, a code comment states about 497 tumour samples and the design has only 2 sites by 2 stage groups. Exact cell counts are not in that repository.

| Count | Hits not worth following up |
| :--- | :--- |
| Main measure, by hit | 10/30, 33% (95% interval 17%-53%, assuming independent hits) |
| Worst case, "unknown" also counted | 12/30, 40% |
| By project: only such hits | 6/9, 67% (30%-93%) |
| Without 24909360, by hit (post hoc) | 8/11, 73% |

By the validation round's count, which looks at code conditions only (conditional + false), the share is 4/30 (13%).

"Replicates met" only means the problem **can** occur. Whether outliers were replaced, or conclusions affected, was not judged. The script in 24909360 is in a folder named legacy and may not have been used for the final paper.

## Why replicate counts were not read

- Sample information is downloaded at run time or stored in R data objects.
- The design formula is in another file or passed as a function argument.
- Grouping variables are created in code and do not exist as columns in the sample sheet.

This information exists only when the analysis runs, so better static reading would bring limited gains.

## Misses

The loose search found no clear miss. The PyTorch example in 3880848 meets the condition only if a user sets `num_workers` above 0, so by the protocol it does not count. It does show that the rule cannot recognise loaders written as DataLoader subclasses.

After this round, a self-check that can be run directly was added to the DESeq2 entry. The entry used in this round is kept in `entries-v0.3/`.
