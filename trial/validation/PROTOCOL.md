> English translation of the original record, `PROTOCOL.zh.md`, which was written in Chinese.


# Validation protocol (written before any new sample was downloaded, 2026-12-22)

**Aim:** test script v0.2 on unseen projects and decide whether to keep it.

**Frozen:** check.py v0.2 (sha256 `9b84337086b982495b265a8563aa42d5771b82de16f93527eea20a50696c2442`) and the current 5 rules. Nothing is changed or recomputed after seeing results.

**Sample:** same source, queries and eligibility as round 1, most recent first.
- Target 45: DESeq2 18, PyTorch (record dates 2019-2021) 18, ERA5 9. gsynth had no eligible project in round 1 and is not sampled again.
- Every record and author in the round 1 logs is skipped, whether or not it was selected. At most 1 project per author.
- With fewer than 10 hits, one further batch of the same size is drawn by the same rules, once only. If there are still fewer than 10, the sample is reported as insufficient and the conclusion is "reliability not shown".

**Judging each hit (three classes only)**
1. **Clear:** the trigger holds with the project's own defaults, configuration or written arguments, and the code is used in the project. Public libraries are judged by function defaults; example code is judged like other code.
2. **Conditional:** it holds only if a user picks another option or passes their own value.
3. **False:** the condition does not hold; or nothing in the project reaches the code and it is not a public interface; or the stated version range is entirely unaffected.

If the version is not stated, or the allowed range includes affected versions, only the code is judged and the version is marked unknown. Data conditions such as replicates and outliers are not judged but are described separately.

**Keep-or-drop rule**
- Main measure: false share = (conditional + false) / all hits. This is the stricter count.
- **Above 50%: drop the script and keep only the list.** Otherwise keep the script.
- The looser count (class 3 only), the per-project result and 95% intervals are also reported but do not change the decision.

**Misses:** a separate loose text search over all samples, then checking by hand. Only class 1 counts. Misses do not decide the outcome but must be reported.
