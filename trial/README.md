# Trial records

| Round | Script | Sample | Files |
| :--- | :--- | :--- | :--- |
| 1, first trial | v0.1 | 30 projects | [protocol](PROTOCOL.md), [results](RESULTS.md) |
| 2, validation | v0.2 | 45 new projects | [protocol](validation/PROTOCOL.md), [results](validation/RESULTS.md) |
| Second review of round 2 | - | 15 locations | [prompt](second-review/PROMPT.md), [results](second-review/RESULTS.md) |
| 3, replicate counts | v0.3 | 80 new projects | [protocol](round3/PROTOCOL.md), [results](round3/RESULTS.md), [per-hit judgments](round3/judgments.csv) |

Each protocol was written before that round's sample was downloaded. None was registered publicly. The original records were written in Chinese and are kept as `*.zh.md`; the English files are translations.

The frozen scripts (`check-v0.*.py`), frozen entries (`entries-v0.*`), raw hits (`*hits.json`) and sampling logs (`sample-*.json`) are kept exactly as used, so their text is partly in Chinese. The `fetch*.py` scripts document how samples were drawn. Before publication, their local folder paths were replaced with relative ones and nothing else in them was changed. They are not meant to be run as they are. The second-review records had the cost and the name of the calling tool removed.

Project records are listed only so that others can check the judgments. A hit does not mean that a project or paper is wrong.
