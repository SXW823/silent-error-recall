> English translation of the original record, `PROTOCOL.zh.md`, which was written in Chinese.


# Round 3 protocol (written before any new sample was downloaded, 2026-12-22)

**Aim:** test whether v0.3 can separate DESeq2 hits where the code matches but the problem cannot trigger, and whether the remaining hits are worth reading.

**Frozen:** check.py v0.3 (sha256 `db8eb33dc8ea08eda05a94aa444022bad553682ae00043231c4f9b57714c094d`) and the current 5 rules. Nothing is changed or recomputed after seeing results.

**Sample:** same queries and eligibility as before, most recent first. All records and authors in the logs of the first two rounds are skipped; at most 1 project per author. Target DESeq2 40, PyTorch 20, ERA5 20, with no further batch. CSV, TSV, TXT and XLSX tables of at most 1 MB each are kept this time.

**The script reports two tiers:** "review", and "code matches, but data condition not met" (called downgraded below).

**Judging each hit**
1. Code condition: clear, conditional or false, defined as in the validation round.
2. Data condition (only for DESeq2 hits whose code condition is clear): from the project's own materials, "met" (some design cell has at least 7 replicates), "not met" or "unknown". Whether outliers were actually replaced is not judged.

**Criteria**
- **Main measure:** within the "review" tier, hits not worth following up = conditional + false + data condition not met. If more than 50% are not worth following up, the script is not released as a result and only the list is released. "Unknown" is reported separately and not counted among them, but the worst case that counts all of them is also given.
- **Is downgrading safe?** If even 1 downgraded hit actually has 7 replicates, the feature is judged unsafe and must not be on by default.
- With fewer than 10 "review" hits, the conclusion is "insufficient sample" and no pass is claimed.

**Misses:** a loose text search over all samples, checked by hand; only clear code conditions count.

**Judge:** Claude alone. This round has no second reviewer, and the results must say so.
