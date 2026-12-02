import sys, json, re, os, difflib
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
A = json.load(open(ROOT + '/scans/gb_1784/modelA.json'))
B = json.load(open(ROOT + '/scans/gb_1784/modelB.json'))
def head(t):
    if not t: return ''
    t = t.split(' ¶ ')[0].split(' // ')[0].strip(" |¡I(['\"")
    m = re.match(r"[^\s,;.]+", t)
    return (m.group(0) if m else '').strip("'")
def get(M, p, c, r):
    return M.get(str(p), {}).get(str(c), {}).get(str(r), '')
def norm(h): return re.sub(r'[^a-z]', '', h.lower()).replace('f', 's')
def lookup(p, c, r):
    a, b = get(A, p, c, r), get(B, p, c, r)
    ha, hb = head(a), head(b)
    agree = ha and hb and difflib.SequenceMatcher(None, norm(ha), norm(hb)).ratio() > 0.7
    return bool(agree), a, b
if __name__ == '__main__':
    text = open(sys.argv[1], encoding='utf8').read()
    seen = set(); nag = 0; n = 0
    for m in re.finditer(r'(\d+)\.\[(\d+)\]\s?([-=])', text):
        key = m.groups()
        if key in seen: continue
        seen.add(key); n += 1
        p, r, c = int(key[0]), int(key[1]), 1 if key[2] == '-' else 2
        agree, a, b = lookup(p, c, r)
        nag += agree
        o_agree, oa, ob = lookup(p, 3 - c, r)
        print(f"{'=' if agree else '?'} {p}.[{r}]{key[2]}  A:{a[:38]!r}  B:{b[:38]!r}" + ('' if agree else f"   othercol A:{oa[:22]!r} B:{ob[:22]!r}"))
    print('agree', nag, 'of', n)
