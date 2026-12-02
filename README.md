# Wilkinson dictionary codes: evidence and tools

This repository records an attempt to identify the printed dictionaries behind the number codes in James
Wilkinson's correspondence with the Spanish governors of Louisiana (Archivo General de Indias, Papeles de Cuba,
legajos 2373–2375), prompted by <https://historyproblems.com/p/wilkinson-ciphers>.

**Read this first.** The repository owner, Adrian Rollett, is not an academic. The analysis, code and report were produced by an AI
system (Anthropic's Claude) at the owner's direction and have not been reviewed by a historian or cryptologist.
The aim is to add checkable evidence to the record, not to interpret it. In the report, observations and
interpretation are kept in separate sections, and anything involving judgement is confined to section 8.

## What is here

- [`report/REPORT.md`](report/REPORT.md): the full report (materials, methods, results, limitations, sources;
  interpretation in its own section).
- [`report/REPRODUCE.md`](report/REPRODUCE.md): how to check a result by eye, re-run the tables, or rebuild
  everything from the scans.
- [`report/requests_for_images.md`](report/requests_for_images.md): unsent draft requests for the images that would
  settle the open points.
- `data/`: the machine-readable key to the 1784 dictionary, verification tables and their manual evidence.
- `tools/`: scripts (Python standard library; two Swift programs for line segmentation and OCR on macOS).
- `work/d2/`: tests and working drafts for a second, unidentified dictionary.
- `scans/`: small derived files only. Downloaded scans are not included.

## The main observation

The dictionary coordinates in one set of letters match John Entick's *New Spelling Dictionary* as revised by
William Crakelt, London 1784 (Google Books id `1V1iAAAAcAAJ`): 70 of 80 known codes agree on page, column and
entry, counting headword entries rather than printed lines. Two other dictionaries used in the correspondence
remain unidentified. No cipher manuscript was examined; all cipher text comes from published transcriptions.

## Third-party material

Cipher transcriptions and wordbanks are from Chu, Valenti and Knight (<https://github.com/c2huc2hu/wilkinson>) and
are fetched separately; twelve lines of their transcription of one letter are quoted in `data/`. Dictionary scans
are from Google Books, HathiTrust and the Internet Archive and are not redistributed here.

## Licence

- Code in `tools/`: MIT (`LICENSE-MIT.txt`).
- The report and the original data in `report/`, `data/` and `work/`: Creative Commons Attribution 4.0
  International (`LICENSE-CC-BY-4.0.txt`). Suggested attribution: "Adrian Rollett, *Wilkinson dictionary codes:
  evidence and tools* (2026), prepared with Anthropic's Claude".

These licences cover only what originated here. They do not cover the transcription lines quoted from Chu, Valenti
and Knight, the OCR text of the scanned dictionaries, or any other third-party material.
