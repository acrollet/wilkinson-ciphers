"""Build (page, col, row) -> text model from Vision OCR TSV of a two-column dictionary PDF.
usage: build_model.py <ocr.tsv> <idx_offset> <out.json>   (page = idx - idx_offset)"""
import sys, re, json, collections, statistics

def load(tsv):
    pages = collections.defaultdict(list)
    dims = {}
    for line in open(tsv, encoding='utf8'):
        f = line.rstrip('\n').split('\t')
        if len(f) < 8: continue
        i, W, H, x0, y0, x1, y1 = map(int, f[:7])
        pages[i].append((x0, y0, x1, y1, f[7]))
        dims[i] = (W, H)
    return pages, dims

def is_head(t):
    s = re.sub(r'[^A-Za-z0-9]', '', t)
    return (len(s) <= 4 and (s.isupper() or s.isdigit())) or (s.isupper() and len(s) <= 6)

def model_page(lines, W, H):
    # 1. running head: short upper-case / numeric lines in the top 15% of the page
    heads = [l for l in lines if l[1] < 0.15 * H and is_head(l[4]) and (l[3] - l[1]) > 0.012 * H]
    if heads:
        head_y = max((l[1] + l[3]) / 2.0 for l in heads)
        lines = [l for l in lines if (l[1] + l[3]) / 2.0 > head_y + 0.008 * H]
    wide = [l for l in lines if (l[2] - l[0]) > 0.2 * W]
    if len(wide) < 20:
        return None
    x0s = sorted(l[0] for l in wide)
    gaps = [(x0s[k + 1] - x0s[k], k) for k in range(len(x0s) - 1)]
    g, k = max(gaps)
    if g < 0.2 * W:
        return None
    split = (x0s[k] + x0s[k + 1]) / 2.0
    c1left = statistics.median(x0s[:k + 1]); c2left = statistics.median(x0s[k + 1:])
    cols = {1: [], 2: []}
    for l in lines:
        cols[1 if l[0] < split - 0.03 * W else 2].append(l)
    fit = {}
    for c in (1, 2):
        left = c1left if c == 1 else c2left
        ls = sorted(cols[c], key=lambda l: (l[1] + l[3]) / 2.0)
        merged = []
        for l in ls:
            yc = (l[1] + l[3]) / 2.0
            if merged and abs(yc - merged[-1]['yc']) < 0.4 * (merged[-1]['h']):
                m = merged[-1]
                m['parts'] = sorted(m['parts'] + [l], key=lambda q: q[0])
                m['x0'] = min(m['x0'], l[0])
                continue
            merged.append(dict(yc=yc, h=l[3] - l[1], x0=l[0], parts=[l]))
        rows = []
        for m in merged:
            text = ' '.join(q[4] for q in m['parts'])
            width = max(q[2] for q in m['parts']) - m['x0']
            rows.append((m['yc'], m['x0'], width, text))
        # drop catchword / signature / watermark at the bottom, and stray short fragments
        rows = [r for r in rows if not ((r[1] - left) > 0.12 * W and r[2] < 0.25 * W)]
        rows = [r for r in rows if 'Google' not in r[3] and 'Digitized' not in r[3] and 'Digilized' not in r[3]]
        if len(rows) < 5:
            continue
        ys = [r[0] for r in rows]
        gaps = [b2 - a2 for a2, b2 in zip(ys, ys[1:])]
        pitch = statistics.median(gaps)
        y0 = ys[0]
        for _ in range(4):
            ks = [round((y - y0) / pitch) for y in ys]
            n_ = len(ys); mk = sum(ks) / n_; my = sum(ys) / n_
            den = sum((kk - mk) ** 2 for kk in ks)
            if den == 0: break
            bb = sum((kk - mk) * (y - my) for kk, y in zip(ks, ys)) / den
            pitch, y0 = bb, my - bb * mk
        fit[c] = (y0, pitch, rows)
    out = {1: {}, 2: {}}
    if not fit:
        return out
    pitch = statistics.median([fit[c][1] for c in fit])
    tops = {c: min(r[0] for r in fit[c][2]) for c in fit}
    ytop = min(tops.values())
    for c in fit:
        y0, pc, rows = fit[c]
        shift = round((tops[c] - ytop) / pitch)
        if shift > 2: shift = 0   # implausible: columns of different length (e.g. letter heading)
        kmin = min(round((r[0] - y0) / pc) for r in rows)
        # physical line grid
        phys = {}
        for r in rows:
            kk = round((r[0] - y0) / pc) - kmin + 1 + shift
            if kk in phys:
                phys[kk] = (min(phys[kk][0], r[1]), phys[kk][1], phys[kk][2] + ' // ' + r[3])
            else:
                phys[kk] = (r[1], r[0], r[3])
        # left edge as a linear function of y (robust: median of residuals after a first fit on all lines)
        pts = [(v[1], v[0]) for v in phys.values()]
        n_ = len(pts); my = sum(y for y, x in pts) / n_; mx = sum(x for y, x in pts) / n_
        den = sum((y - my) ** 2 for y, x in pts) or 1.0
        slope = sum((y - my) * (x - mx) for y, x in pts) / den
        res = sorted(x - (mx + slope * (y - my)) for y, x in pts)
        base = res[len(res) // 4]   # lower quartile = true left margin
        entries = {}; n = 0; last = None
        for kk in range(1, max(phys) + 1):
            if kk not in phys:
                n += 1; continue          # OCR missed this line: assume it is an entry
            x, y, text = phys[kk]
            indent = x - (mx + slope * (y - my) + base)
            first = text.lstrip(" '\"([.,-")[:1]
            cont = indent > 0.016 * W and (first.islower() or not first.isalpha()) and n > 0
            if cont:
                entries[n] = entries.get(n, '') + ' ¶ ' + text
            else:
                n += 1
                entries[n] = text
        out[c] = entries
    return out

if __name__ == '__main__':
    pages, dims = load(sys.argv[1])
    # idx->page map spec: "a-b:off,c-d:off2" (page = idx - off for idx in [a,b])
    spec = []
    for part in sys.argv[2].split(','):
        rng, off = part.split(':'); a, b = rng.split('-')
        spec.append((int(a), int(b), int(off)))
    model = {}
    for i in sorted(pages):
        p = None
        for a, b, off in spec:
            if a <= i <= b: p = i - off
        if p is None or p < 1: continue
        W, H = dims[i]
        m = model_page(pages[i], W, H)
        if m:
            model[p] = m
    json.dump(model, open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
    import collections as C
    cnt = C.Counter(max(m[c]) for m in model.values() for c in (1, 2) if m[c])
    print('pages', len(model), 'rows/col distribution', sorted(cnt.items()))
