# Second dictionary: working files

Status: exploratory. See `report/REPORT.md` §3.7, §4.5 and §8.4.

- `controls_summary.md`, `loo_results.tsv`, `same_column_pairs.tsv`, `eval_withheld.tsv`: the reconstruction test
  and its controls. These are the files to evaluate.
- `anchors_raw.tsv`, `anchors.tsv`: the code-word pairs used, with provenance and the reasons for setting pairs
  aside. `anchors_extra.tsv`: 15 pairs taken from context while drafting; used only for the key, never in the test.
- `seq/`: headword sequences derived from OCR of the candidate and control dictionaries.
- `reconstructed_key.tsv`: predicted headword for each page, column and entry, with a confidence class. It is a
  model of a book that has not been seen.
- `decode_*.md`, `worksheet_*.txt`: draft readings of letters made with that key. **These are interpretation**: the
  words are predictions, chosen among candidates by sense, and the remarks on who wrote the letters and about whom
  are unverified suggestions by the AI subagent that produced the drafts. They should not be quoted as readings.
