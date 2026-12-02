"""Entry model from linemodel TSV: (page, col, entry) -> text."""
import sys, re, json, collections
PITCH = 52.0
POS = r"(?:[flJIsSTt1!/(|%]|a|e|o|u|v|w|ad|adv|part|parr|pars|pare|pron|prox|prep|conj|cory|interj|inter|pret|pl|pr)"
ENTRY_RE = re.compile(r"^[\W_]*[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'\"´`’:-]*(?:\s+or\s+[A-Za-zÀ-ÿ'\"-]+|,\s*[A-ZÀ-Ý][A-Za-zÀ-ÿ'\"-]+)?\s*[,;.]\s*" + POS + r"\b")
def idx2page(i, spec):
    for a, b, off in spec:
        if a <= i <= b: return i - off
    return None
def headlike(t):
    s = re.sub(r'[^A-Za-z0-9]', '', t)
    if not s: return False
    up = sum(ch.isupper() or ch.isdigit() for ch in s)
    return len(s) <= 10 and up / len(s) >= 0.7
def bodylike(t):
    letters = [ch for ch in t if ch.isalpha()]
    if len(t) < 10 or len(letters) < 7: return False
    return sum(ch.islower() for ch in letters) / len(letters) >= 0.55
def entrylike(t):
    return bool(ENTRY_RE.match(t))
def build(tsv, spec):
    raw = collections.defaultdict(list)
    for line in open(tsv, encoding='utf8'):
        f = line.rstrip('\n').split('\t')
        if len(f) < 10: continue
        idx, col, row, entry, flag, y0, y1, x, indent = map(int, f[:9])
        raw[(idx, col)].append(dict(row=row, flag=flag, y0=y0, y1=y1, indent=indent, text=f[9]))
    model = collections.defaultdict(lambda: {1: {}, 2: {}})
    for (idx, col), lines in raw.items():
        p = idx2page(idx, spec)
        if p is None: continue
        lines.sort(key=lambda l: l['y0'])
        # drop running head / junk above the body
        start = 0
        for k in range(min(5, len(lines) - 1)):
            l, nx = lines[k], lines[k + 1]
            gap = nx['y0'] - l['y0']
            if headlike(l['text']) or (gap > 1.33 * PITCH and not bodylike(l['text']) and start == k) or (not l['text'].strip() and (l['y1'] - l['y0']) < 18):
                start = k + 1
        lines = lines[start:]
        d = model[p][col]; n = 0; prev = None
        for l in lines:
            if l['flag'] == 2: continue
            t = l['text']
            first = t.lstrip(" '\"([.,-|¡I:;•")[:1]
            cont = n > 0 and l['indent'] >= 22 and l['indent'] < 200 and not entrylike(t) and (first.islower() or not first.isalpha() or l['indent'] >= 30)
            if prev is not None and (l['y0'] - prev['y0']) < 0.55 * PITCH and n > 0:
                d[n] += ' // ' + t; continue      # same physical line split in two bands
            prev = l
            if cont:
                d[n] += ' ¶ ' + t
            else:
                n += 1; d[n] = t
    return model
SPEC_1784 = [(45, 279, 44), (281, 320, 46), (321, 476, 44)]
if __name__ == '__main__':
    m = build(sys.argv[1], SPEC_1784)
    json.dump({str(p): {str(c): {str(e): t for e, t in m[p][c].items()} for c in (1, 2)} for p in m}, open(sys.argv[2], 'w'), ensure_ascii=False)
    cnt = collections.Counter(max(m[p][c]) for p in m for c in (1, 2) if m[p][c])
    print(len(m), 'pages; entries/col', sorted(cnt.items())[-8:])
