# The dictionary codes of James Wilkinson's Spanish correspondence: an identified codebook, its verification, and one mechanical decode

Adrian Rollett, with Anthropic's Claude (AI system). Working report, 2 December 2026. Not peer reviewed.

## 0. What this document is, and is not

**Purpose.** This report records evidence about the dictionary code used in letters between James Wilkinson and
the Spanish governors of Louisiana. It is offered as an addition to the available evidence, so that people qualified
to interpret that evidence can check it and use it. It is not a historical interpretation.

**Who made it.** The repository owner, Adrian Rollett, is not an academic and claims no expertise in the period, in palaeography or
in cryptology. The analysis, the software, the page counts described as "visual" and the text of this report were
produced by an AI system (Anthropic's Claude) working at the owner's direction over one working session. No
historian, cryptologist or bibliographer has reviewed any of it.

**How the report is organised.**

- Sections 1–7 state what was done and what was observed. They are meant to contain no interpretation: each
  statement is either a lookup in a scanned book, a count, or the output of a script in this repository.
- **Section 8 contains everything that involves judgement**: readings chosen by sense, emendations, attributions,
  hypotheses about editions, and remarks on historical context. Nothing in section 8 should be cited as a finding.
- Section 9 lists sources. `REPRODUCE.md` in this directory explains how to re-run or spot-check each result.

**What has not been done.** No image of any cipher manuscript was seen. All cipher text comes from the 2020
transcriptions by Chu, Valenti and Knight. The second and third dictionaries discussed below were not identified.

## 1. Summary of observations

Each item is graded by the kind of evidence behind it.

| # | Observation | Evidence |
|---|---|---|
| O1 | The dictionary coordinates in the wordbank of LOC photostat pp. 2880–2882 match John Entick, *The New Spelling Dictionary*, revised by William Crakelt, London 1784 (British Library copy as scanned by Google, id `1V1iAAAAcAAJ`). | 70 of 80 distinct codes match on page, column and entry; 6 more match on page and entry with the other column (§4.1). Three codes were used to find the edition; the rest were not consulted until afterwards. |
| O2 | The number after the page counts headword entries from the top of the column. Indented continuation lines are not counted. | Follows from O1; e.g. p. 154 col. 2, "Friend" is the 34th entry and the 36th printed line, code `154.[34]=`. |
| O3 | None of 18 other scanned editions of the same dictionary (1766–1800) matches. | Screening scores at chance level (§4.2); page checks for 1783, 1785, 1786, 1787. |
| O4 | LOC p. 1598 is listed as unsolved in the 2020 dataset. Looked up in the same book exactly as transcribed, 46 of its 47 dictionary codes land on a headword (one has an unread digit); the headwords are listed in §4.3. | §4.3 and `data/loc1598_tokens.tsv`. |
| O5 | The dictionary codes of LOC pp. 1614–1618 do not give coherent words in that book. They share codes with a cipher of 20 April 1797 transcribed by Wheeler (2009), whose aligned plaintext gives different page numbers for the same words. | §4.4. |
| O6 | For the letters using the other large dictionary (LOC 1652, 1633, 2916, 2877, 3044–3047, 1599–1600): no dictionary among 363 archive.org scans fits by page position. | §4.5; `scans/quicktest_table.tsv`. |
| O7 | For that same dictionary, a headword list from Thomas Sheridan's dictionary predicts withheld code–word pairs better than Johnson's octavo abridgement and Entick, and about as well as Walker (1791) on the strictest tests. | §4.5; `work/d2/controls_summary.md`. |
| O8 | Those letters use two page numberings that differ by exactly one page with identical column and entry. | 15 codes agree at page + 1, none disagrees (§4.5). |

Not established: the identity of the second and third dictionaries; the content of the numbered word table beyond
the pairs listed in `data/table1096.tsv`; any reading of a cipher manuscript against its image.

## 2. Materials

### 2.1 Cipher transcriptions and known pairs

- C. Chu, R. Valenti and K. Knight, repository `c2huc2hu/wilkinson`, commit
  `5ecdb089cc60fefee2c4557f9fa6a66b5d9ac959` (5 October 2020). Used here:
  - `wordbanks/wordbank`: code–word pairs extracted by that team from contemporary interlinear decipherments on
    LOC photostats (source letters 2880, 1652, 2916, 2877, 1633). Uncertain readings carry a question mark.
  - `data/unsolved/unsolved.ciphers.1096` and `.1078`: transcriptions of letters without a surviving solution.
  - `data/eval/`: an aligned cipher/plaintext excerpt of LOC 3044–3045.
  - Their page numbers ("LOC 1598" etc.) refer to Library of Congress photostats of Archivo General de Indias,
    Papeles de Cuba, legajos 2373–2375. Their scans are not public; the Drive links in their README no longer open.
- A. T. Wheeler, MA thesis (Texas Tech, 2009), Appendix A (cipher) and B (decryption): a letter dated 20 April 1797,
  AGI Papeles de Cuba leg. 2375. His transcription does not record column marks.

### 2.2 The dictionary matched in O1

*The New Spelling Dictionary … Revised, Corrected, and Enlarged Throughout. To which is now added, a Catalogue of
Words of Similar Sounds … By the Rev. W. Crakelt.* By John Entick. 1784.
Google Books id `1V1iAAAAcAAJ`; "Original from: The British Library"; digitized 22 May 2015.

- PDF as downloaded from Google Books on 2 December 2026: 543 pages, 35,845,537 bytes, SHA-256
  `2764ed70f30a4fbc04e849c12fec1c89c74b120009493ab4c6aaf2870c96446d`.
- This copy has no title page in the scan. The date rests on the Advertisement ("June 22, 1784") and on the
  Google/British Library record. The publisher is not visible in the scan.
- The dictionary proper occupies printed pp. 1–432. PDF page index (0-based) = printed page + 44 for pp. 1–235,
  + 46 for pp. 236–274, + 44 for pp. 277–432. Index 279 is a spoiled image of p. 235, index 280 is blank.
  **Printed pp. 275–276 are absent from the scan.**

### 2.3 Other scans consulted

- Entick, *New Spelling Dictionary*, other editions: archive.org items for 1766, 1772, 1773, 1776, 1781, 1782,
  1787, 1788, 1790 (two), 1791 (two), 1793, 1795 (two), 1796, 1798, 1800 (identifiers in
  `data/entick_editions_screening.txt`); HathiTrust `nyp.33433070243443` (1783); Google Books `CMoNHJCKCKYC`
  (1785), `RoJgAAAAcAAJ` (1786), `lBjHUGsrYK0C` (1773), `tVAdj9lOYfoC` (1776), `xZUPAAAAQAAJ` (1780).
- 363 archive.org dictionary scans tested for the second dictionary and 379 for the third; identifiers, years and
  titles are in `scans/quicktest_table.tsv` and `scans/quicktest_d3.tsv`.
- Sheridan, *A Complete Dictionary of the English Language*, 6th ed., Philadelphia: W. Young, Mills & Son, 1796,
  Google Books `5KJkAAAAcAAJ` (looked at, not tested).

## 3. Methods

### 3.1 Notation

A dictionary code is written `page.[n]-` or `page.[n]=`, following Chu et al.: `-` and `=` transcribe a small mark
that distinguishes the two columns. `[N]^` is a number from a separate table of common words and names.
"Column 1" is the left column. "Entry n" is the n-th headword from the top of a column, not counting the running
head, indented continuation lines, turned-over line ends, or the catchword.

### 3.2 Finding the edition

1. From the 2880 wordbank the shape of the book was estimated: about 430–440 pages A–Z, two columns, up to about
   39–40 positions per column.
2. Scanned editions of Entick's dictionary on archive.org were compared by the page on which known words fall. The
   1787 edition tracked the wordbank with a drift of 0 to +8 pages; the 1772 and 1781 editions drifted the other
   way. None matched on column and position (§4.2).
3. Editions between those were then looked at page by page for the word "letter", coded `216.[3]-`:
   1783 has it on p. 210; 1785, 1786 and 1787 have "Lam–Lan" on p. 216 and "Letter" on p. 221; 1784 has "Letter"
   as the third entry of column 1 of p. 216.
4. Two further codes were checked on the 1784 scan before anything else: `430.[8]-` "world" and `430.[8]=` "would".
   Both hold.

### 3.3 Building a machine-readable key

`data/entick1784_key.tsv` lists, for each printed page and column, the entries in order with the OCR text of each.
It was built in two independent ways, and the two are kept so that disagreements can be seen:

- **Model B** (`tools/linemodel.swift`, `tools/entries.py`): each PDF page is rendered at 2,400 px height; the
  gutter and text lines are found from ink-projection profiles; each line is OCR'd separately (macOS Vision); a
  line is treated as a continuation if it is indented and does not look like the start of an entry; running heads
  are removed using the OCR text. This is the published key.
- **Model A** (`tools/pdfocr.swift`, `tools/build_model.py`): whole-page OCR text boxes are grouped into columns and
  a line grid.

Known weaknesses: the OCR text is uncorrected (long s appears as f or l; initial letters are sometimes lost); on
some columns one model or both are off by one entry. Of 29 positions counted by eye (`tools/truth.tsv`),
`tools/evaltruth.py` finds 23 by string match in model B; at the other six the key text at the position is the
right entry with a garbled headword. Model B is nevertheless wrong on at least p. 69 col. 1, p. 145 col. 1, p. 171 col. 1 and p. 188 col. 2,
all found by later visual checks. **The key is an index to the scan, not a substitute for it.**

### 3.4 Verifying O1

`tools/d1_verification.py` writes `data/d1_verification.tsv`. For each distinct code in the 2880 wordbank that has
at least one word without a question mark:

- if both models give, at the coded page, column and entry, a headword that matches the wordbank word, the code is
  marked exact on that evidence (`ocr-both-models`);
- otherwise the code was resolved by looking at the page image, and the result is recorded in
  `data/d1_manual_checks.tsv` with the kind of check:
  `visual-audit` (an AI subagent listed every headword of the column from the page image and the list was kept),
  `visual-check` (the AI assistant counted the column from the page image), or
  `ocr-definition` (both models place the same entry at the code, the headword is garbled in OCR and the entry is
  identified from its definition).

All "visual" counts were made by an AI model reading page images, not by a person. They are the first thing a
reviewer should re-check; `REPRODUCE.md` gives the page links.

### 3.5 Looking up LOC p. 1598

`tools/loc1598_table.py` writes `data/loc1598_tokens.tsv`: every token of the transcription in order, and for each
dictionary code the headword at exactly the transcribed page, column and entry, with the kind of evidence
(`data/loc1598_manual.tsv`). This step involves no choice.

Where the transcribed code gives a word that cannot belong to a letter (for instance "Yeomanry" between "Sir, I"
and "had the honor"), the codes obtained by exchanging 5, 6 and 8, or 7 and 9, in the page or entry number were
enumerated and their headwords listed (§4.3). Choosing among them is a judgement and is reported in section 8.

### 3.6 Table words

`data/table1096.tsv` lists the table numbers used on LOC 1598 with a source flag: `W` = the number is aligned with
that word in Wheeler's 1797 cipher/plaintext pair; `C` = the word has that number plus 10 in the Chu et al.
wordbank for the other table (their observation that the two tables differ by 10); `G` = a guess from alphabetical
position and context. `G` entries are judgements and belong to section 8.

### 3.7 The second dictionary

Two things were done; details and code are in `tools/ia_quicktest.py`, `tools/d2_*.py` and `work/d2/`.

1. **Screening by page position.** For 363 archive.org dictionaries the leaf on which each of about 70 anchor words
   falls was compared with the coded page. A matching edition would show a constant difference.
2. **Reconstruction test.** A candidate dictionary's headwords are taken in order. Each known code–word pair fixes
   where its column begins in that list; other columns are placed by interpolation. Each known pair is then hidden
   in turn and predicted from the rest. The same code was run on headword lists from other dictionaries as
   controls. One layout parameter was tuned on the same anchors for every list. Two tests need no fitting at all:
   pairs of known words in the same column (the difference of their entry numbers must equal the number of
   headwords between them), and predictions within a column that contains another anchor.

Headword lists were derived from OCR and differ in completeness (about 90% of entries for Walker, 80% for
Johnson's abridgement, 60% or less for Jones, Perry and Kenrick). That limits what the controls can show.

## 4. Results

### 4.1 The 2880 wordbank against the 1784 dictionary

83 wordbank lines without a question mark reduce to 80 distinct codes (three codes carry two words each:
my/mine, tell/told, being/very).

| Finding | Codes | Evidence |
|---|---|---|
| Headword at the coded page, column and entry matches | 70 | 45 by both automatic models; 9 visual-audit; 8 visual-check; 8 ocr-definition |
| Word is at the coded page and entry number, but in the other column | 6 | visual-audit |
| Adjacent entry: `256.[11]-` is "Orderer"; "Order" is entries 9 and 10 (wordbank: "orders") | 1 | visual-check |
| A different headword stands at the code: `265.[32]-` "Particularly" (wordbank "participants"); `432.[17]-` "Yielder" (wordbank "weak") | 2 | visual-audit |
| Untestable: `276.[7]-` falls on a page missing from the scan | 1 | – |

The six other-column cases: `5.[24]-` (col. 2: Active; wordbank "acting"), `31.[23]-` (Because), `84.[37]=`
(Country, col. 1), `135.[15]-` (Expect), `234.[28]-` (Minister), `291.[5]-` (Promote; wordbank "promoted").

For the code with two glosses `394.[34]=`, the headword is "Very".

Wordbank lines with a question mark or no word were not used above. The key gives: `46.[35]=` Business (wordbank
"business?"), `184.[39]-` Jealousy ("jealousy?"), `132.[32]-` Ever ("forever? ever?"), `72.[31]=` Condescension
("corridencion?"), `142.[10]=` Felicitate ("facilitate?"), `76.[11]=` Consonant ("convenient?"), `12.[36]=` Alms,
`114.[4]-` Doctor, `330.[23]=` See (the last three have no word in the wordbank). These are model-B lookups and
were not visually checked.

### 4.2 Other editions

`data/entick_editions_screening.txt`: for each of 18 archive.org scans, the number of wordbank pairs whose word is
found by OCR at the coded column and line (±1), ignoring page numbers. The scores run from 4% to 17%. This screen
counts printed lines, not entries, and relies on poor microfilm OCR; it shows only that none of these scans is
set like the 1784 edition. The page checks in §3.2 are the direct evidence for 1783 and 1785–1787.

### 4.3 LOC p. 1598

The transcription (Chu et al., `unsolved.ciphers.1096`) is reproduced in `data/loc1598_transcription.txt`. It has
124 tokens: 47 dictionary codes, 62 table codes and 15 pieces of clear text.

**Dictionary codes exactly as transcribed** (47 tokens; headword at that page, column and entry):

| Code | Headword | Code | Headword | Code | Headword |
|---|---|---|---|---|---|
| `298.[7]-` | Quarter | `20.[29]=` | Aromatics | `432.[5]-` | Yeomanry |
| `178.[38]=` (×2) | Honor | `303.[19]=` (×2) | Receive | `216.[3]-` | Letter |
| `142.[17]-` | February | `204.[22]=` | Involve | `188.[11]=` | Important |
| `76.[25]-` | Consideration | `286.[4]=` | Present | `355.[3]=` | Station |
| `127.[35]-` | Enjoin | `420.[19]-` | Utmost | `79.[23]=` | Conventual (s.) |
| `54.[10]-` | Caution | `61.[4]-` | Circumspection | `73.[15]-` | Conduct |
| `376.[3]-` | Therefore | `155.[25]=` | Frown (s.) | `16.[6]=` | Answer (v.) |
| `376.[29]=` | This | `50.[5]-` | Canonicals | `16.[9]=` | Answerably |
| `324.[2]=` | Satisfactory | `391.[36]=` | Value (v.) | `178.[36]=` | Honeymoon |
| `2.[22]=` | Above | `217.[8]-` | Life | `3?9.[35]-` | (page digit not read by the transcribers) |
| `23.[36]-` | Assure | `144.[26]-` | Fidelity | `294.[11]-` | Prudence |
| `107.[30]=` | Discretion | `317.[37]=` | Rock (v.) | `85.[37]-` | Cradle (s.) |
| `250.[15]=` | Nurture (v.) | `190.[37]-` | Incapable | `49.[1]=` | Can |
| `364.[15]-` | Sully | `255.[22]=` | Or | `139.[26]=` | Fame |
| `33.[15]-` | Believe | `333.[2]=` | Servant | `139.[28]` | col. 1 Faithed, Faithful; col. 2 Fameless (no column mark transcribed) |

`142.[17]-` is written in the transcription as `142` at the end of one line and `[17]--` at the start of the next.
The kind of evidence for each position (both models agreeing, visual-audit, visual-check, or the line listing) is
in `data/loc1598_tokens.tsv`.

**Digit variants.** For eight of these codes the headwords at every code obtained by exchanging 5, 6 and 8, or 7
and 9, in the page or entry number were listed with `tools/variants.py`; the full output is
`data/loc1598_variants.txt`. Which eight codes to examine was a judgement (see §8.1); the listing itself is
mechanical. A selection:

| As transcribed | Headword there | Some of the variants (code: headword) |
|---|---|---|
| `432.[5]-` | Yeomanry | `432.[6]-` Yerk; `432.[8]-` Yesterday |
| `178.[36]=` | Honeymoon | `178.[38]=` Honor |
| `16.[9]=` | Answerably | `16.[7]=` Answer (s.) |
| `20.[29]=` | Aromatics | `20.[27]=` Army |
| `3?9.[35]-` | – | `379.[35]-` Time |
| `155.[25]=` | Frown (s.) | 26 variants, among them `185.[28]=` Illustrious, `186.[26]=` Imminent, `188.[28]=` Impossible (by visual count; the automatic key is one entry off on that column) |
| `50.[5]-` | Canonicals | `50.[6]-` Canonist; `50.[8]-` Canonize; `60.[5]-` Chylopoetic; `60.[6]-` Chymical; `60.[8]-` Chymist; `80.[5]-` Convexedly; `80.[6]-` Convexity; `80.[8]-` Conveyance |
| `79.[23]=` | Conventual (s.) | `77.[23]=` Contemplative; `97.[23]=` Delicacy; `99.[23]=` Deponent |

**Table codes.** 47 of the 62 table tokens have a word attested by Wheeler's 1797 pair, 7 by the Chu et al. wordbank
shifted by 10, 5 are guesses, and 3 are unattested (`[88]`, `[53]` and one the transcribers could not read). Six
table tokens are not attested as transcribed but are one digit from an attested number (`[1065]` three times,
`[1205]`, `[757]`, `[74?]`); see `data/loc1598_table_emendations.tsv`.

**Clear text in the transcription:** "19.17.92", "Had", "1", "y" (twice, after the code for "me"), "for", "skale",
"m" (three times), "4", "am", "my", "the Gods keep you / in their protection".

### 4.4 Letters and codebooks

| Letters (LOC photostat pp.) | System label in Chu et al. (`data.txt`) | Dictionary |
|---|---|---|
| 2880–2882 | "1078?" | Entick 1784 (O1) |
| 1598 | "1096" | Entick 1784 (O4) |
| 1614–1618; Wheeler's letter of 20 April 1797 | "1096" (Wheeler's letter is not in their data; its table numbers agree with that system) | another book: codes run to about p. 396 and entry 35; e.g. `288.4` "same", `132.10` "friend", `345.15` "till" in Wheeler's pair |
| 1652, 1633, 2916, 2877, 3044–3047, 1599–1600 | "1078" (1633: "1096?") | another book: codes run to p. 764 and entry 29 |

Applied to LOC 1614–1618, the 1784 key yields unrelated nouns (`work/` worksheets can be regenerated with
`tools/worksheet.py`). LOC 1614 contains `288.[4]=` after the code for "the", as in Wheeler's "the same".

### 4.5 The 766-page dictionary

- **Screening:** none of 363 archive.org items shows a constant leaf-to-page difference
  (`scans/quicktest_table.tsv`).
- **Anchors:** 169 code–word pairs were retained (100 from aligning `data/eval`, 69 from the wordbank); 55 others
  were set aside by rules that do not depend on any dictionary (`work/d2/anchors.tsv`, `anchors_raw.tsv`).
- **Leave-one-out prediction, exact hits** (`work/d2/controls_summary.md`):

| Headword list | Same column | Adjacent column | All anchors, exact | All anchors, within 2 |
|---|---|---|---|---|
| Sheridan, 1780 list | 17/31 | 3/18 | 34/169 | 80/169 |
| Sheridan, 1789 list | 15/31 | 2/18 | 24/169 | 75/169 |
| Sheridan, 1797 list | 12/30 | 2/18 | 23/165 | 62/165 |
| Walker 1791 | 15/29 | 0/18 | 21/162 | 47/162 |
| Johnson, octavo abridgement (merged scans) | 8/24 | 1/16 | 12/144 | 43/144 |
| Johnson, octavo abridgement (one scan) | 9/19 | 2/17 | 20/137 | 39/137 |
| Entick 1784 | 0/10 | 0/6 | 1/107 | 16/107 |

- **Same-column pairs, no fitting:** Sheridan 1780 list 13/17; Walker 11/16; Johnson 7/11 (one scan), 4/12
  (merged); Entick 0/5 (`work/d2/same_column_pairs.tsv`).
- **Paired comparison over anchors found in both lists** (sign test on absolute error): Sheridan smaller than
  Johnson on 82 anchors, larger on 40 (p = 0.0002); smaller than Walker on 93, larger on 48 (p = 0.0002).
- **Not distinguishable on the strict tests:** same-column exact hits, Sheridan against Walker, Fisher p = 1.0.
- **Withheld test on the LOC 3044–45 excerpt:** of 124 scorable dictionary tokens, the reconstructed key names the
  exact entry for 26, is within two entries for 61 and within five for 85.
- **Two numberings:** codes in LOC 1652, 1633, 2877, 1599 and 1600 equal the codes for the same words in
  LOC 3044–47 and 2916 with the page lowered by one and the same column and entry (e.g. friend `293.[20]=` and
  `294.[20]=`; this `677.[6]=` and `678.[6]=`). Fifteen attested codes in 1599–1600 agree in this way and none
  disagrees.
- **Density:** about 38,000 Sheridan entries over 1,532 columns is 25 per column; the anchors imply uneven density
  (A–K about 5% more columns than proportional, M–N up to 33–37 entries per column).

### 4.6 The 390-page dictionary

Wheeler's aligned pair gives about 90 page-and-entry positions without column marks (list in
`tools/ia_quicktest_d3.py`). Against 379 archive.org scans, the best constant leaf-to-page difference is for the
London Entick editions of 1773 (51 of 87 anchors at one offset) and 1776 (49 of 87). In those editions the
dictionary is paged continuously with the front matter, so the printed page is the code page plus about 38, and the
entry numbers do not match: "Friend" is p. 170, col. 2, 15th entry (code `132.10`). The 1780 edition (Google Books)
is paged like 1773. The 1766 edition is unpaginated and has "Friend" as the 33rd entry of a column. A 1741
*New English Dictionary* and a 1753 *Pocket Dictionary* that scored next were looked at and do not match.

## 5. Limitations

1. **No manuscript was seen.** Every cipher digit comes from a modern transcription that its authors describe as
   imperfect.
2. **AI-made visual counts.** Entry positions marked visual-audit or visual-check were counted by an AI model from
   page images. They have not been re-counted by a person.
3. **One copy of the dictionary.** The British Library copy lacks its title page and pp. 275–276. Whether other
   1784 copies, or an unrecorded reissue, share the setting was not examined.
4. **Column marks.** Six of 80 wordbank codes match only in the other column. Whether that reflects the
   manuscript, the contemporary decipherer or the 2020 transcription cannot be told from here.
5. **The key is machine-built** and has known off-by-one errors on some columns (§3.3).
6. **Second-dictionary test.** The layout parameter was tuned on the test anchors; the headline Sheridan word list
   (1780) was chosen after seeing scores; controls differ in OCR completeness; most added anchors come from one
   letter and cluster alphabetically.
7. **Coverage.** Only letters transcribed by Chu et al. or Wheeler were available. Most of the cipher material in
   legajos 2373–2375 has never been transcribed.

## 6. What would confirm or refute these observations

- **O1, O2:** open the 1784 scan at any page in `data/d1_verification.tsv` and count entries. A second copy of the
  1784 edition would also supply pp. 275–276 (`276.[7]-`, wordbank "place").
- **O4:** an image of the cipher sheet (AGI, Papeles de Cuba, leg. 2374; LOC photostat p. 1598) would show whether
  the eight codes in the second table of §4.3 were misread by the transcribers.
- **Second dictionary:** one page image of any candidate edition showing INSURRECTION, INTEGRITY and INTELLIGENCE
  as the 6th, 14th and 21st entries of a second column; or LETTER, LETTER, To LETTER as entries 7–9; or EVEN,
  EVENTFUL, EVER as entries 3, 11, 15 of a first column.
- **Third dictionary:** an edition with the dictionary paged from 1 in which p. 132 has "Friend" as the 10th entry
  of a column, p. 288 "Same" as the 4th and p. 345 "Till" as the 15th.

Draft requests for such images are in `requests_for_images.md`. None has been sent.

## 7. Reproduction

See `REPRODUCE.md`. In brief: every table in section 4 is produced by a script in `tools/` from files in `data/`,
`scans/gb_1784/` and the pinned Chu et al. repository; every dictionary position can be checked by eye at
`https://books.google.com/books?id=1V1iAAAAcAAJ&pg=PA<page>`.

---

## 8. Interpretation (everything in this section involves judgement)

Nothing below is an observation in the sense of sections 1–7. It is included because a reader will want to know
what the mechanical output appears to say, and because the choices made should be open to challenge.

### 8.1 A reading of LOC p. 1598

Choices made: the eight emendations marked †; the table words flagged as guesses ‡; the expansion of clear-text
"m" as "in", "skale" as "shall", and "me" + "y" as "my"; the choice of column 1 for the unmarked `139.[28]`;
inflections (the cipher gives base forms); punctuation and capitalisation.

> **[table 88, unattested] Head‡ Quarters o[f] the Army†. May† 19, 1792.**
> Sir‡, I yesterday† had the honor to receive your letter of the 1[st] of February. It involves an important
> consideration, and my present station enjoins the utmost delicacy† [as transcribed: conventual], caution and
> circumspection of conduct. It is therefore impossible† for me to answer it by this conveyance†; but you shall
> receive an answer†, a satisfactory one‡, such as a man who values his honor† above his life should give. In the
> mean† time† be assured of my [clear-text "4", not understood] fidelity, prudence and discretion. Rocked in the
> cradle [one table code unread] and nurtured in the school‡ of honor, I am incapable of an act that can sully my
> name‡ or my fame. The Gods keep you in their protection. Believe me your faithful servant
> **[table 53, unattested]**.

The selection of which codes to emend was itself a judgement: a code was examined when its headword as transcribed
did not fit the sentence.

Remarks on the weaker choices:

- "of the Army" assumes table `[794]` where the transcription has `[797]` ("on").
- "impossible" (`188.[28]=`) and "conveyance" (`80.[8]-`) change three and two digits. They were chosen because
  they are the only variants in the enumeration of §4.3 that fit the sentence.
- "delicacy" (`97.[23]=`) transposes the digits of the page; the unemended "conventual" is a possible reading.
- The premise that 5/6/8 and 7/9 are confused in this transcription is itself an inference, drawn from the table
  codes `[1065]` and `[1205]` standing where "the" (`[1068]`) and "your" (`[1208]`) are expected.

### 8.2 Who wrote it, to whom, and about what

- The transcription's "19.17.92" with the table word "may" is read here as the date 19 May 1792.
- J. R. Jacobs (1938) states that "On February 1, 1792, Carondelet wrote that the Court had granted him an annual
  pension of $2,000", citing Carondelet to Wilkinson, 1 Feb. 1792, AGI Papeles de Cuba; A. P. Whitaker (1927)
  cites the same item as a draft in leg. 2374. On that basis the sheet is taken here to be Wilkinson's
  acknowledgement of that letter, addressed to Carondelet. The sheet itself, as decoded, names neither man.
- Jacobs says of Wilkinson's return to the army that "His first station was Fort Washington" (Cincinnati); `[88]`
  may be that place. This is a guess.
- The OCR full texts of Jacobs, Whitaker, Green, Gayarré, Clark, Cox and volume 2 of Wilkinson's *Memoirs* were
  searched for a date string of 19 May 1792 in five spellings; none occurs. This is a string search of imperfect
  OCR, not a reading of those books.

### 8.3 Why the transcribed columns sometimes differ

The six other-column cases in §4.1 are taken here to be slips in reading a very small mark. No evidence supports
this beyond their frequency.

### 8.4 The second dictionary

- **Candidate edition (unverified):** Thomas Sheridan, *A Complete Dictionary of the English Language*, fourth
  edition, Philadelphia: William Young, 1789, 12mo. Library catalogue records seen only as search-result snippets
  describe a copy with 766 unnumbered dictionary pages (ESTC W26801 was reported; the Evans number 22140 was
  reported for the fourth edition and needs confirming). The codes end at p. 764. No page of this edition was
  seen. The results of §4.5 support a Sheridan-type word list; they do not single out this or any edition, and
  they do not exclude Walker's list.
- **Hand-numbered copies:** the two numberings one page apart (O8) would be explained by two copies of an
  unpaginated book numbered by hand from different starting pages. Other explanations are possible.
- **Draft readings** of LOC 3044, 3046, 3047, 1599 and 1600 made with the reconstructed key are in
  `work/d2/decode_*.md`. Every word there is a prediction from a model of a book that has not been seen, with
  candidate words chosen by sense. They are working notes and should not be quoted as readings. The subagent
  that produced them also suggested historical identifications for the letters; those are unverified.

### 8.5 The third dictionary

Because its pages track the London Entick of 1773–1780 with a constant shift while its columns hold fewer entries,
it is supposed here to be another edition or reprint of Entick with the dictionary paged from 1, perhaps of
1767–1771 or a Dublin printing. No such edition was examined.

### 8.6 The table

That the two tables differ by a constant 10 is Chu et al.'s observation. The glosses marked `G` in
`data/table1096.tsv` (head, one, school, name, sir) are guesses.

---

## 9. Sources

**Cipher data**

- Chu, C., R. Valenti and K. Knight. "Solving Historical Dictionary Codes with a Neural Language Model." EMNLP 2020.
  arXiv:2010.04746. <https://arxiv.org/abs/2010.04746>
- Chu, C. `wilkinson` (data and code). <https://github.com/c2huc2hu/wilkinson>, commit `5ecdb08` (2020-10-05).
- Wheeler, A. T. "The Scandalous General James Wilkinson and His Connection with the Spanish, Aaron Burr, and
  Daniel Clark." MA thesis, Texas Tech University, August 2009.
  <https://ttu-ir.tdl.org/server/api/core/bitstreams/dddb0166-318f-423d-bec9-ba6b22e19683/content>
  (appendices A–C used).

**Dictionaries**

- Entick, J., rev. W. Crakelt. *The New Spelling Dictionary.* 1784. <https://books.google.com/books?id=1V1iAAAAcAAJ>
- Entick, other editions: archive.org identifiers in `data/entick_editions_screening.txt`;
  1783 <https://babel.hathitrust.org/cgi/pt?id=nyp.33433070243443>;
  1785 <https://books.google.com/books?id=CMoNHJCKCKYC>; 1786 <https://books.google.com/books?id=RoJgAAAAcAAJ>;
  1773 <https://books.google.com/books?id=lBjHUGsrYK0C>; 1776 <https://books.google.com/books?id=tVAdj9lOYfoC>;
  1780 <https://books.google.com/books?id=xZUPAAAAQAAJ>.
- Sheridan, T. *A Complete Dictionary of the English Language*, 6th ed., Philadelphia, 1796.
  <https://books.google.com/books?id=5KJkAAAAcAAJ>
- All other dictionary scans: `scans/quicktest_table.tsv` (archive.org identifier, year, title).

**Catalogue records for the Philadelphia 1789 Sheridan** (reported by a search agent; pages not opened directly)

- <https://libcat.library.tamu.edu/Record/in00002154185/Description>
- <https://grubstreetproject.net/publications/W26801>
- <https://catalogue.bnf.fr/ark:/12148/cb313623028>
- <https://find.library.upenn.edu/catalog/9979891763203681>

**Secondary literature cited in section 8**

- Jacobs, J. R. *Tarnished Warrior: Major-General James Wilkinson.* New York: Macmillan, 1938.
  <https://archive.org/details/tarnishedwarrior006587mbp>
- Whitaker, A. P. *The Spanish-American Frontier, 1783–1795.* Boston: Houghton Mifflin, 1927.
  <https://archive.org/details/spanishamericanf00whit_0>
- Hill, R. R. *Descriptive Catalogue of the Documents Relating to the History of the United States in the Papeles
  Procedentes de Cuba.* Washington, 1916. <https://archive.org/details/descriptivecatal00hill>
- Also string-searched (archive.org OCR texts; see §8.2): Green, *The Spanish Conspiracy* (1891),
  `spanishconspirac00gree`; Gayarré, *History of Louisiana* (Spanish domination), `historylouisian04gayagoog`;
  Clark, *Proofs of the Corruption of Gen. James Wilkinson* (1809), `proofsofcorrupti00clar`; Cox, "General
  Wilkinson and His Later Intrigues with the Spaniards" (1914), `generalwilkinson01coxi`; Wilkinson, *Memoirs of My
  Own Times*, vol. 2 (1816), `memoirsofmyown02wilk`.

**The problem statement that prompted this work**

- "What do James Wilkinson's unread coded dispatches to Spanish officials say?" Open Problems in History.
  <https://historyproblems.com/p/wilkinson-ciphers>

## 10. Division of labour

| Step | Done by |
|---|---|
| Choice of problem, direction, decisions on access and downloads | Adrian Rollett (repository owner) |
| Edition search, software, key construction, verification tables, this report | AI assistant (Claude) |
| Hand counts of dictionary columns from page images ("visual-audit") | AI subagents, from rendered PDF pages |
| Literature search; screening of archive.org dictionaries; second-dictionary reconstruction test and drafts | AI subagents; outputs spot-checked by the assistant, not independently re-run |
| Cipher transcriptions, wordbanks, aligned excerpt | Chu, Valenti and Knight (2020); Wheeler (2009) |
