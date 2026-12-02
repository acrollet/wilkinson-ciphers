import sys, os, glob, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edmodel import Edition, norm
from edition_test import read_bank, lemmas
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
d1, d2 = read_bank()
bank = d1 if sys.argv[1] == 'd1' else d2
verbose = len(sys.argv) > 3
for path in sorted(glob.glob(ROOT + '/scans/*/djvu.xml')):
    if len(sys.argv) > 2 and sys.argv[2] not in path and sys.argv[2] != 'all':
        continue
    ed = Edition(path)
    name = os.path.basename(os.path.dirname(path))[-30:]
    npage = ncol = nrow = nfound = 0
    deltas = []
    for page, row, col, w in sorted(bank):
        c = 1 if col == '-' else 2
        occ = [o for o in ed.find(set(lemmas(w))) if o[0] is not None]
        if not occ:
            if verbose: print(f'   {page:4d}.{c}.{row:2d} {w:15s} NOT FOUND')
            continue
        nfound += 1
        best = min(occ, key=lambda o: (abs(o[0] - page), o[2] != c, abs(o[3] - row)))
        deltas.append((page, best[0] - page))
        if best[0] == page:
            npage += 1
            if best[2] == c:
                ncol += 1
                if abs(best[3] - row) <= 1:
                    nrow += 1
        if verbose:
            print(f'   {page:4d}.{c}.{row:2d} {w:15s} -> {best[0]:4d}.{best[2]}.{best[3]:2d}  dpage {best[0]-page:+d}  {best[4][:40]}')
    pages = sorted(p for p in ed.page_of.values())
    print(f'{name:32s} found {nfound:3d}/{len(bank)} page= {npage:3d} +col {ncol:3d} +row±1 {nrow:3d}  maxpage {pages[-1] if pages else None}  dpage@quartiles', [d for p, d in deltas[::max(1, len(deltas)//8)]])
