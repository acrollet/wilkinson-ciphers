import sys, re, json, difflib, os
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
from decode import A, B, get, head, norm
words = set(w.strip().lower() for w in open('/usr/share/dict/words') if w.strip().isalpha())
byprefix = {}
for w in words: byprefix.setdefault(w[:2], []).append(w)
table = {}
for l in open(ROOT + '/data/table1096.tsv'):
    if l.startswith('#') or not l.strip(): continue
    n, w, src = l.rstrip('\n').split('\t')
    table[int(n)] = (w, src)
def colprefix(M, p, c, r):
    d = M.get(str(p), {}).get(str(c), {})
    cnt = {}
    for k in range(r - 4, r + 5):
        h = re.sub(r'[^a-z]', '', head(d.get(str(k), '')).lower())
        if len(h) >= 3: cnt[h[:2]] = cnt.get(h[:2], 0) + 1
    return max(cnt, key=cnt.get) if cnt else ''
def clean(M, p, c, r):
    t = get(M, p, c, r)
    h = re.sub(r"[^a-zA-Z]", '', head(t)).lower()
    if not h: return ''
    pre = colprefix(M, p, c, r)
    cands = byprefix.get(pre, []) + (byprefix.get(h[:2], []) if h[:2] != pre else [])
    best = (0, h)
    variants = {h, pre + h[2:], pre[:1] + h[1:], pre + h[1:], pre[:1] + h}
    for v in list(variants):
        variants.add(v.replace('f', 's')); variants.add(v.replace('l', 's')); variants.add(v.replace('fs', 'ss'))
    for w in cands:
        if abs(len(w) - len(h)) > 2: continue
        for v in variants:
            s = difflib.SequenceMatcher(None, v, w).ratio()
            if s > best[0]: best = (s, w)
    return best[1] if best[0] >= 0.8 else h + '~'
def dictword(p, c, r):
    b = clean(B, p, c, r); a = clean(A, p, c, r)
    if b and a and b == a: return b
    if b and not a: return b + '?'
    return f'{b}|{a}?' if b else (a + '?' if a else '<?>')
def decode_line(line):
    out = []
    pos = 0
    tok = re.compile(r'(\d+)\.\s?\[(\d+)\]\s?([-=]?)|\[(\d+)\]\^')
    for m in tok.finditer(line):
        if m.start() > pos:
            lit = line[pos:m.start()].strip()
            if lit: out.append('«' + lit + '»')
        pos = m.end()
        if m.group(1):
            p, r = int(m.group(1)), int(m.group(2))
            if m.group(3):
                out.append(dictword(p, 1 if m.group(3) == '-' else 2, r))
            else:
                out.append('(' + dictword(p, 1, r) + ' / ' + dictword(p, 2, r) + ')')
        else:
            n = int(m.group(4))
            out.append(table[n][0] + ('' if table[n][1] == 'W' else '°') if n in table else f'[{n}]')
    rest = line[pos:].strip()
    if rest: out.append('«' + rest + '»')
    return ' '.join(out)
if __name__ == '__main__':
    lines = open(sys.argv[1], encoding='utf8').read().split('\n')
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(lines))
    for i, l in enumerate(lines[lo:hi], lo):
        if not l.strip(): continue
        if 'LIBRARY' in l: print('\n##', l.strip()); continue
        print(f'{i:3d} ' + decode_line(l))
