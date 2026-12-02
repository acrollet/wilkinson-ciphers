"""Extract the headword (entry) sequence from Sheridan 1797 (IA completedictiona01sheriala/02sheriala)
and test D2 codes against it: for each D2 anchor, E = (index of headword in sequence) - row should equal the
number of entries preceding its column, so E must be equal for anchors in the same column and increase
smoothly with column number c = 2*(page-1)+col.
Writes scans/sheridan1797_entries.tsv (seq, vol, leaf, col, headword)."""
import sys, os, re, statistics, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import djvu_pages
from edition_test import read_bank, lemmas, norm
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))) + '/scans'

def entries(path, vol):
    out = []
    for i, leaf in enumerate(djvu_pages.load(path)):
        W = leaf['width']
        lines = [l for l in leaf['lines'] if l[4].strip()]
        if len(lines) < 30:
            continue
        mid = W * 0.47
        for c, sel in ((1, [l for l in lines if l[0] < mid * 0.75]), (2, [l for l in lines if mid * 0.95 < l[0] < W * 0.8])):
            if len(sel) < 15:
                continue
            xs = sorted(l[0] for l in sel)
            left = xs[len(xs) // 6]            # entry lines are the leftmost cluster
            sel.sort(key=lambda l: l[1])
            for x0, y0, x1, y1, t in sel:
                if x0 - left > 0.012 * W or left - x0 > 0.03 * W:
                    continue
                m = re.match(r"\s*(?:T[o0<?]+\s+)?([A-Z][A-Z' \-]{1,}[A-Z])\b", t.replace('ſ', 's'))
                if not m:
                    continue
                hw = re.sub(r'[^A-Z]', '', m.group(1))
                if len(hw) < 2:
                    continue
                out.append((vol, i, c, hw.lower(), t[:50]))
    return out

if __name__ == '__main__':
    seq = entries(ROOT + '/completedictiona01sheriala/djvu.xml', 1) + entries(ROOT + '/completedictiona02sheriala/djvu.xml', 2)
    with open(ROOT + '/sheridan1797_entries.tsv', 'w') as f:
        for n, e in enumerate(seq):
            f.write(f'{n}\t{e[0]}\t{e[1]}\t{e[2]}\t{e[3]}\t{e[4]}\n')
    print('entries', len(seq))
    percol = collections.Counter((e[0], e[1], e[2]) for e in seq)
    v = sorted(percol.values())
    print('entries/col median', statistics.median(v), 'p10', v[len(v)//10], 'p90', v[len(v)*9//10], 'cols', len(v))
