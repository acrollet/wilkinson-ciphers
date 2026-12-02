"""Dump column lines of given leaves with running line index: show_lines.py <djvu.xml> leaf [leaf...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edmodel import Edition
ed = Edition(sys.argv[1])
for a in sys.argv[2:]:
    i = int(a)
    print('== leaf', i, 'page', ed.page_of.get(i), 'raw', ed.rawpage[i][:6])
    for c in (1, 2):
        print(' -- col', c, 'lines', len(ed.model[i][c]))
        for r, t in ed.model[i][c]:
            print(f'   {r:3d} {t[:60]}')
