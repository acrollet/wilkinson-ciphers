import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edmodel import Edition
from edition_test import read_bank, lemmas
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
d1, d2 = read_bank()
bank = d1 if sys.argv[1] == 'd1' else d2
for path in sorted(glob.glob(ROOT + '/scans/*/djvu.xml')):
    if len(sys.argv) > 2 and sys.argv[2] not in path and sys.argv[2] != 'all':
        continue
    ed = Edition(path)
    name = os.path.basename(os.path.dirname(path))[-30:]
    hit = found = 0
    rows = []
    for page, row, col, w in sorted(bank):
        c = 1 if col == '-' else 2
        occ = ed.find(set(lemmas(w)))
        if not occ: continue
        found += 1
        ok = any(o[2] == c and abs(o[3] - row) <= 1 for o in occ)
        hit += ok
        rows.append(max(len(ed.model[o[1]][o[2]]) for o in occ))
    import statistics
    print(f'{name:32s} found {found:3d} col+row±1 hits {hit:3d}  ({hit/max(1,found):.0%})')
