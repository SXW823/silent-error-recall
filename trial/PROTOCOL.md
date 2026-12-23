> English translation of the original record, `PROTOCOL.zh.md`, which was written in Chinese.


# Trial protocol (written before any sample was downloaded or scanned, 2026-12-22)

**Source:** public software records on Zenodo with a single zip file of at most 15 MB. Static reading only; no sample code is run.

**Strata and sizes (target 32)**

| Stratum | Query | Dates | Number |
| :--- | :--- | :--- | :--- |
| DESeq2 | `DESeq2` | any, most recent first | 12 |
| PyTorch | `pytorch` | 2019-01-01 to 2021-12-31, most recent first | 12 |
| ERA5 | `ERA5` | any, most recent first | 8 |
| gsynth | `gsynth` | any | as many as exist |

**Eligibility:** the code really uses the target software or data. Records are checked in order and the first eligible ones are taken, at most 1 per author or GitHub account. Records that specifically study these errors are excluded.
- DESeq2: `DESeq(` appears in R code.
- PyTorch: `DataLoader(` appears in Python code.
- ERA5: `era5` appears in R or Python code (case-insensitive).

**Judgments**
- True hit: after reading the code, the code trigger really holds. Unknown versions are marked separately.
- False hit: the code trigger does not hold.
- Miss: for every eligible sample, relevant calls are found with a separate loose text search, and those the script did not report are checked by hand.
- A true hit does not mean a paper's result is wrong. That needs data and a re-run, and is not judged here.

**Stop rule:** more than half of the hits are false, or there is no true hit.

**Frozen rules:** the first scan uses check.py v0.1 and its results are kept as they are. Later rule fixes are reported separately and do not overwrite them.

**Privacy and courtesy:** summaries do not name or criticise individual projects; details list record numbers only, for checking.
