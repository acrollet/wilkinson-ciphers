"""Shape comparison: for each cached item, fit leaf = a + b*D2page (robust), report residual profile.
A same-text different-format edition has small residual RMS (in D2 pages) even when b != 1."""
import sys, os, statistics, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ia_quicktest as q

def shape(ident):
    texts = q.page_texts(ident)
    if not texts:
        return None
    meds = q.leaf_keys(texts)
    pts = []
    for p, w in q.ANCH:
        if w in ('interesting',):
            continue
        ls = q.locate(meds, w)
        if ls:
            pts.append((p, ls))
    if len(pts) < 0.57 * len(q.ANCH):
        return None
    # initial Theil-Sen on medians
    med = [(p, statistics.median(ls)) for p, ls in pts]
    sl = statistics.median([(y2 - y1) / (x2 - x1) for i, (x1, y1) in enumerate(med) for x2, y2 in med[i + 1:] if x2 - x1 >= 60])
    ic = statistics.median([y - sl * x for x, y in med])
    # pick candidate nearest the line, refit twice
    for _ in range(3):
        sel = [(p, min(ls, key=lambda l: abs(l - (ic + sl * p)))) for p, ls in pts]
        sel = [(p, l) for p, l in sel if abs(l - (ic + sl * p)) < 0.08 * 770 * max(sl, 0.2)]
        if len(sel) < 0.43 * len(q.ANCH):
            return None
        n = len(sel); mx = sum(p for p, _ in sel) / n; my = sum(l for _, l in sel) / n
        sl = sum((p - mx) * (l - my) for p, l in sel) / sum((p - mx) ** 2 for p, _ in sel)
        ic = my - sl * mx
    res = [(l - ic) / sl - p for p, l in sel]   # residual in D2 pages
    rms = (sum(r * r for r in res) / len(res)) ** 0.5
    return sl, len(sel), rms, max(abs(r) for r in res)

if __name__ == '__main__':
    ids = sys.argv[1:] or [l.split('\t')[0] for l in open(q.SCANS + '/quicktest2.tsv')]
    out = []
    for i in ids:
        try:
            r = shape(i)
        except Exception as e:
            r = None
        if r:
            out.append((r[2], i, r))
    out.sort()
    for rms, i, r in out:
        print(f'rms={rms:5.1f} max={r[3]:5.1f} slope={r[0]:.3f} n={r[1]} {i}')
