# Reproducing and checking the results

There are three levels of checking. The first needs only a web browser.

## 1. Check by eye (no software)

Every dictionary position in the report can be looked at directly:

    https://books.google.com/books?id=1V1iAAAAcAAJ&pg=PA<printed page>

Count headwords from the top of the left (`-`) or right (`=`) column. Do not count the running head, indented
continuation lines, turned-over line ends in brackets, or the catchword at the foot.

Ten positions to start with (code, expected headword):

| Code | Headword | Code | Headword |
|---|---|---|---|
| `216.[3]-` | Letter | `430.[8]-` | World |
| `430.[8]=` | Would | `154.[34]=` | Friend (36th printed line) |
| `373.[9]-` | Tell | `142.[17]-` | February |
| `85.[37]-` | Cradle | `317.[37]=` | Rock (v.) |
| `250.[15]=` | Nurture (v.) | `190.[37]-` | Incapable |

Then: `data/d1_verification.tsv` lists all 80 wordbank codes with the finding and the evidence type;
`data/loc1598_tokens.tsv` lists every token of LOC p. 1598. Positions marked `visual-audit` or `visual-check` were
counted by an AI model and most need a human recount.

Pages 275–276 are missing from this scan.

## 2. Re-run the tables from the files in this repository

Requirements: Python 3.9 or later (standard library only), `git`.

    git clone https://github.com/c2huc2hu/wilkinson vendor/wilkinson
    git -C vendor/wilkinson checkout 5ecdb089cc60fefee2c4557f9fa6a66b5d9ac959

    python3 -I tools/d1_verification.py      # -> data/d1_verification.tsv   (report 4.1)
    python3 -I tools/loc1598_table.py        # -> data/loc1598_tokens.tsv    (report 4.3)
    python3 -I tools/variants.py 155.25= 50.5- 79.23=     # digit variants   (report 4.3)
    python3 -I tools/evaltruth.py scans/gb_1784/modelB.json scans/gb_1784/modelA.json
    python3 -I tools/lookup.py "216.[3]- 430.[8]="        # any code, with neighbours
    python3 -I tools/worksheet.py vendor/wilkinson/data/unsolved/unsolved.ciphers.1096 14 50   # LOC 1614: no sense

These use the two row models in `scans/gb_1784/` (`modelA.json`, `modelB.json`) and the manual-evidence files in
`data/`. The Chu et al. repository carries no licence statement, so it is not copied here.

Second dictionary (report 4.5), from the headword sequences in `work/d2/seq/`:

    python3 -I tools/d2_anchors.py           # -> work/d2/anchors_raw.tsv, anchors.tsv
    python3 -I tools/d2_eval.py              # -> loo_results.tsv, same_column_pairs.tsv, controls_summary.md
    python3 -I tools/d2_decode.py key        # -> reconstructed_key.tsv
    python3 -I tools/d2_decode.py evaltest   # withheld test on the LOC 3044-45 excerpt
    python3 -I tools/d2_decode.py lookup G 469.22= W 535.10=

## 3. Rebuild everything from the scans

Requirements in addition: macOS with the Swift toolchain (the line segmentation and OCR use Apple's Vision
framework; the published files were made on macOS 26.6), `curl`.

### 3.1 The 1784 dictionary

Download the PDF from Google Books (id `1V1iAAAAcAAJ`, "Download PDF") and save it as
`scans/gb_1784/entick_1784.pdf`. The file used here has 543 pages and SHA-256

    2764ed70f30a4fbc04e849c12fec1c89c74b120009493ab4c6aaf2870c96446d

If Google serves a different build, check that PDF page index 260 (0-based) is printed p. 216 before going on.

    swiftc -O -o tools/linemodel tools/linemodel.swift
    swiftc -O -o tools/pdfocr    tools/pdfocr.swift

    # model B: ink-projection line segmentation + per-line OCR, then entry numbering
    tools/run_linemodel.sh scans/gb_1784/entick_1784.pdf 45 476 scans/gb_1784/lines.tsv
    python3 -I tools/entries.py scans/gb_1784/lines.tsv scans/gb_1784/modelB.json
    python3 -I tools/export_key.py           # -> data/entick1784_key.tsv

    # model A: whole-page OCR boxes
    tools/pdfocr scans/gb_1784/entick_1784.pdf 0 542 > scans/gb_1784/ocr.tsv
    python3 -I tools/build_model.py scans/gb_1784/ocr.tsv "45-279:44,281-320:46,321-476:44" scans/gb_1784/modelA.json

`"45-279:44,..."` is the PDF-index-to-printed-page map (index minus offset). OCR output can differ slightly between
operating-system versions; entry numbers should not.

To render a page for inspection: `tools/pdfocr scans/gb_1784/entick_1784.pdf 260 260 <outdir>` writes
`idx0260.jpg` (printed p. 216).

### 3.2 Other editions and other dictionaries (archive.org)

OCR for an archive.org item:

    id=bim_eighteenth-century_enticks-new-spelling-di_entick-john_1787
    mkdir -p scans/$id && curl -sL -o scans/$id/djvu.xml https://archive.org/download/$id/${id}_djvu.xml
    python3 -I tools/score_colrow.py d1 $id          # report 4.2; identifiers in data/entick_editions_screening.txt

Screening for the second and third dictionaries (the tools download what they need into `scans/<id>/`):

    cut -f3 scans/quicktest_table.tsv | tail -n +2 > ids.txt
    python3 -I tools/ia_quicktest.py -f ids.txt       # second dictionary, about 70 anchors
    python3 -I tools/ia_quicktest_d3.py -f ids.txt    # third dictionary, anchors from Wheeler's 1797 pair

Headword sequences for the reconstruction test are rebuilt with `python3 -I tools/d2_build.py`.

Google Books and HathiTrust refuse scripted access. The pages cited from them were viewed in a browser.

## 4. Files

| Path | Content |
|---|---|
| `data/entick1784_key.tsv` | page, column, entry, raw OCR for the 430 scanned dictionary pages (32,215 entries) |
| `data/d1_verification.tsv`, `data/d1_manual_checks.tsv` | the 80 wordbank codes against the key; manual evidence |
| `data/loc1598_transcription.txt` | the Chu et al. transcription of LOC p. 1598 (12 lines) |
| `data/loc1598_tokens.tsv`, `data/loc1598_manual.tsv`, `data/loc1598_table_emendations.tsv` | token table and its evidence |
| `data/loc1598_variants.txt` | digit-variant listing for eight codes |
| `data/table1096.tsv` | table words with source flags |
| `data/entick_editions_screening.txt` | screening scores for 18 other Entick scans |
| `tools/truth.tsv` | 29 positions counted by eye from page images |
| `scans/gb_1784/lines.tsv`, `ocr.tsv`, `modelA.json`, `modelB.json` | intermediate products of the two row models |
| `scans/quicktest_table.tsv`, `scans/quicktest_d3.tsv` | every archive.org item tested, with scores |
| `work/d2/` | second-dictionary anchors, validation tables, reconstructed key, draft readings (see report §8.4) |

## 5. Known problems a reviewer should expect

- The automatic key is off by one entry on some columns (found so far: p. 69 col. 1, p. 145 col. 1, p. 171 col. 1,
  p. 188 col. 2). A disagreement between `modelA.json` and `modelB.json` at a position is a warning sign;
  `tools/decode.py <file>` lists them for any transcription.
- `tools/verify.py` and `tools/evaltruth.py` score by fuzzy string match against uncorrected OCR and under-count:
  they report 55 of 83 and 23 of 29 where the tables built with manual evidence give 70 of 80 and 29 of 29.
- `tools/score_colrow.py` and `tools/edmodel.py` count printed lines, not entries. They were used for screening
  before the entry rule was understood.
