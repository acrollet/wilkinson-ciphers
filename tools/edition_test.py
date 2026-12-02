import sys, re, os, glob, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import djvu_pages
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))

def norm(t):
    t = t.replace('ſ', 's').replace('ﬅ', 'st').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    t = unicodedata.normalize('NFKD', t)
    return re.sub(r'[^a-z]', '', t.lower())

def read_bank():
    d1, d2 = [], []
    for line in open(ROOT + '/vendor/wilkinson/wordbanks/wordbank', encoding='utf8'):
        m = re.match(r'(\d+)\.?\[?(\d+)\]?([-=])\t(\d+)\t(.*)', line.strip())
        if not m:
            continue
        page, row, col, src, word = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4), m.group(5).strip()
        if '?' in word or not word:
            continue
        (d1 if src == '2880' else d2).append((page, row, col, norm(word)))
    return d1, d2

def lemmas(w):
    out = [w]
    for suf in ('s', 'es', 'ed', 'd', 'ing', 'ly', 'ment'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            out.append(w[:-len(suf)])
    if w.endswith('ing') or w.endswith('ed'):
        out.append(re.sub(r'(ing|ed)$', 'e', w))
    return out

def headword_index(leaves):
    idx = collections.defaultdict(list)
    for i, leaf in enumerate(leaves):
        for x0, y0, x1, y1, t in leaf['lines']:
            toks = re.split(r'[ ,]+', t.strip())
            for tok in toks[:2]:
                n = norm(tok)
                if len(n) >= 2:
                    idx[n].append(i)
    return idx

if __name__ == '__main__':
    d1, d2 = read_bank()
    which = sys.argv[1]
    bank = d1 if which == 'd1' else d2
    for path in sorted(glob.glob(ROOT + '/scans/*/djvu.xml')):
        if len(sys.argv) > 2 and sys.argv[2] not in path:
            continue
        leaves = djvu_pages.load(path)
        idx = headword_index(leaves)
        offs = []
        for page, row, col, w in sorted(bank):
            cands = set()
            for l in lemmas(w):
                cands.update(idx.get(l, []))
            if not cands:
                continue
            offs.append((page, w, sorted(cands)))
        # choose a consistent chain: for each word pick the candidate closest to running median offset
        # first estimate: histogram of all offsets
        hist = collections.Counter(c - p for p, w, cs in offs for c in cs)
        print('==', os.path.basename(os.path.dirname(path))[-28:], 'leaves', len(leaves), 'top offsets', hist.most_common(8))
        if len(sys.argv) > 3:
            base = hist.most_common(1)[0][0]
            for p, w, cs in offs:
                best = min(cs, key=lambda c: abs(c - p - base))
                print(f'   {p:4d} {w:16s} off {best - p}')
