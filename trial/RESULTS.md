> English translation of the original record, `RESULTS.zh.md`, which was written in Chinese.


# Trial results (2026-12-22)

The rules are in [PROTOCOL.md](PROTOCOL.md), written before samples were downloaded. Everything is static reading. No sample code was run and no result was recomputed.

## Conclusion

The problems do occur in real projects, but script v0.1 had too many false hits and misses to be released. Whether the stop rule was triggered depends on how "conditional hits" are counted, which was not defined in advance.

## First scan (v0.1, frozen rules)

30 projects, 11 hits, in 6 projects.

| Judgment | Hits | Location (record:line) |
| :--- | ---: | :--- |
| Clear: triggers with the project's own settings | 5 | 24213668:289, 24463189:79, 24665611:248 and 389, 5534091:489 |
| Conditional: triggers only if a user picks an option | 3 | 24213668:371, 24381828:303 and 307 |
| False: the variable cannot take a triggering value, or nothing in the project reaches the code | 3 | 24213668:437, 24381828:476, 25278575:1141 |

- "Conditional" was added after seeing the results.
- Counted as true hits, 3/11 (27%) are false and the stop rule is not triggered.
- Counted as false hits, 6/11 (55%) are false, **more than half, and the stop rule is triggered**.

**Misses:** the separate loose search found 3 clearly missed projects (PyTorch 5701405 and 5557245, ERA5 25395434) and 1 conditional miss (5803576, augmentation off by default). By project, the first scan found 4 of 7 clear projects.

| Stratum | Projects | Clear projects | Found in first scan |
| :--- | ---: | ---: | ---: |
| DESeq2 | 12 | 3 | 3 |
| PyTorch | 10 | 3 | 1 |
| ERA5 | 8 | 1 | 0 |

## Rescan after fixes (v0.2, reported separately)

Fixes: arguments passed as variables are noted, and variables that can only take safe values are excluded; the PyTorch rule follows helper functions, loader aliases and transform classes; the ERA5 rule flags requests passed in as variables.

The same samples gave 16 hits in 10 projects: 9 clear, 5 conditional, 2 false (24381828:476 and 25278575:1141). All 4 missed projects above were found. By the strictest count, 7/16 (44%) are false.

**This is not an accuracy figure.** The rules were changed while looking at these samples, so a new sample is needed to validate them.

## Deviations from the protocol

- The target was 32 and 30 were obtained. PyTorch reached only 10 because the download script hit its time limit, which is unrelated to the hits.
- gsynth returned 1 record whose code does not use the package, so the stratum has 0 projects. The NMR rule was not sampled. Neither rule was tested in this trial.
- The PyTorch date filter uses the Zenodo record date. At least one project is clearly more recent in content, so the date does not show which version was used.

## Limitations

- A true hit only means the code condition holds, **not that a paper's result is wrong**. DESeq2, for example, also needs at least 7 replicates in a group and outliers that were actually replaced; this was not checked here.
- Most projects do not pin versions. 5534091 gives no torch version; 5701405 and 5557245 only require 1.7.0 or later, so 1.9.0 or newer would be unaffected.
- 25395434 requests levels up to 200 hPa over a tropical region, where 200 hPa is usually still in the troposphere, so the real effect may be small.
- 25503576 uses the ERA5 daily-statistics dataset with years and levels passed in by the user, which the rules do not cover.
- Claude was the only judge. Samples are small Zenodo archives, so prevalence in research cannot be inferred.
