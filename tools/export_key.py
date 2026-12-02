"""Export scans/gb_1784/modelB.json as data/entick1784_key.tsv (page, column, entry, raw OCR)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(ROOT + '/scans/gb_1784/modelB.json'))
n = 0
with open(ROOT + '/data/entick1784_key.tsv', 'w', encoding='utf8') as f:
    f.write('# Entick, New Spelling Dictionary, 1784 (Google Books id 1V1iAAAAcAAJ). page<TAB>column<TAB>entry<TAB>raw OCR of the entry line(s)\n')
    f.write('# Entry = headword ordinal from the top of the column; continuation lines (after a pilcrow) are not counted. OCR is uncorrected; long s appears as f or l.\n')
    f.write('# Pages 275-276 are missing from the scan. Entry numbering is automatic and is off by one on some columns: check the page image before relying on any line.\n')
    for p in sorted(B, key=int):
        for c in ('1', '2'):
            for e in sorted(B[p][c], key=int):
                f.write(f'{p}\t{c}\t{e}\t{B[p][c][e]}\n'); n += 1
print(n, 'entries')
