"""Quick test of archive.org items against the D2 ("1078 system") anchors.

usage: python3 -I tools/ia_quicktest.py <identifier> [<identifier> ...]
       python3 -I tools/ia_quicktest.py -f listfile

For each item, downloads the small page-level OCR text (hocr_searchtext + pageindex;
falls back to _djvu.xml) into scans/<id>/, estimates each leaf's alphabetical position
(median of capitalised tokens, with j->i and v->u folded), locates each anchor word, and
reports how constant (leaf - D2page) is, plus leaf spans for acquisition->letter->yourself
(D2: 406 and 757 pages).  Appends one summary line per item to scans/quicktest_d3.tsv.
"""
import sys, os, re, gzip, json, subprocess, collections, unicodedata, bisect, statistics

ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
SCANS = ROOT + '/scans'

ANCHORS = """4 account;5 acknowledge;6 adhere;8 affection;12 already;15 another;15 annual;19 arrival;19 article;22 attachment;22 avail;33 bloodshed;48 character;52 circumscribe;57 command;58 commission;64 congratulate;66 construction;69 convenient;69 convince;84 deliver;87 destroy;92 disdain;93 dislike;95 dispute;98 dollar;102 eagerly;106 embrace;112 evacuation;112 escort;119 faithful;120 farther;132 friend;152 hoist;166 indicate;169 inhabitant;169 indecent;175 indian;188 limit;190 lodge;208 month;213 myself;220 obtain;221 officer;221 official;222 open;223 opportunity;223 order;223 opposite;237 permit;238 person;243 plausible;246 political;249 power;252 present;253 pretext;253 pretence;253 pressure;260 province;270 receipt;270 recommendation;274 remain;278 resolution;278 respective;283 river;286 rupture;287 safety;288 same;295 secretary;296 sense;297 september;301 shortness;303 sincere;326 sufficient;330 suspend;331 swear;336 tent;339 thousand;345 till;347 treaty;349 troop;350 true;374 until;377 upon;377 useful;386 wisdom;387 word"""
ANCH = [(int(a.split()[0]), a.split()[1]) for a in ANCHORS.replace('\n', '').split(';')]


def norm(t):
    t = t.replace('ſ', 's').replace('ﬅ', 'st').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    t = unicodedata.normalize('NFKD', t)
    return re.sub(r'[^a-z]', '', t.lower())


def key(w):
    return w.replace('j', 'i').replace('v', 'u')


def curl(url, dest):
    r = subprocess.run(['curl', '-sL', '--fail', '--max-time', '300', '-o', dest, url])
    if r.returncode != 0 or not os.path.exists(dest) or os.path.getsize(dest) < 200:
        if os.path.exists(dest):
            os.remove(dest)
        return False
    return True


def page_texts(ident):
    """return list of per-leaf text"""
    d = f'{SCANS}/{ident}'
    os.makedirs(d, exist_ok=True)
    st, pi, dx = d + '/searchtext.txt.gz', d + '/pageindex.json.gz', d + '/djvu.xml'
    if not os.path.exists(dx):
        if not (os.path.exists(st) and os.path.exists(pi)):
            base = f'https://archive.org/download/{ident}/{ident}'
            ok = curl(base + '_hocr_searchtext.txt.gz', st) and curl(base + '_hocr_pageindex.json.gz', pi)
            if not ok:
                if not curl(base + '_djvu.xml', dx):
                    return None
    if os.path.exists(st) and os.path.exists(pi):
        try:
            u = gzip.open(st).read().decode('utf8', 'replace')
            idx = json.load(gzip.open(pi))
            return [u[a[0]:a[1]] for a in idx]
        except Exception as e:
            print('  bad hocr files', e)
    if os.path.exists(dx):
        s = open(dx, encoding='utf8', errors='replace').read()
        out = []
        for pg in s.split('<OBJECT ')[1:]:
            lines = []
            for l in re.findall(r'<LINE>(.*?)</LINE>', pg, flags=re.S):
                ws = re.findall(r'<WORD[^>]*>(.*?)</WORD>', l)
                lines.append(' '.join(ws))
            out.append('\n'.join(lines))
        return out
    return None


def leaf_keys(texts):
    """(lo, median, hi) key of headword-like tokens per leaf (None if unusable).
    Uses ALL-CAPS tokens when a page has enough of them (Johnson-style headwords), else
    capitalised tokens; keeps only tokens sharing the page's dominant first letter."""
    meds = []
    for t in texts:
        caps, capd = [], []
        for m in re.finditer(r"(?<![A-Za-z\u017f'-])([A-Z][A-Za-z\u017f'\-]{2,})", t):
            tok = m.group(1)
            n = norm(tok)
            if len(n) < 3:
                continue
            capd.append(key(n))
            if sum(c.isupper() for c in tok) >= max(3, 0.8 * sum(c.isalpha() for c in tok)):
                caps.append(key(n))
        toks = caps if len(caps) >= 8 else capd
        if len(toks) < 8:
            meds.append(None)
            continue
        L, cnt = collections.Counter(x[0] for x in toks).most_common(1)[0]
        cl = sorted(x for x in toks if x[0] == L)
        if cnt < 6 or cnt < 0.3 * len(toks):
            meds.append(None)
            continue
        meds.append((cl[int(len(cl) * 0.15)], cl[len(cl) // 2], cl[min(len(cl) - 1, int(len(cl) * 0.85))]))
    return meds


def locate(meds, w):
    """leaves whose quartile range brackets w (allowing neighbours)"""
    k = key(w)
    out = []
    n = len(meds)
    for i, m in enumerate(meds):
        if not m:
            continue
        lo, md, hi = m
        # require tight page: lo and hi share first letter(ish) to avoid junk pages
        if lo[:1] != hi[:1]:
            continue
        if lo <= k <= hi:
            out.append(i)
    if out:
        return out
    # fall back: between medians of consecutive good pages
    good = [(i, m[1]) for i, m in enumerate(meds) if m and m[0][:1] == m[2][:1]]
    for (i, a), (j, b) in zip(good, good[1:]):
        if a <= k <= b and j - i <= 3:
            out.extend([i, j])
    return out


def test(ident, verbose=False):
    texts = page_texts(ident)
    if not texts:
        return f'{ident}\tNO_OCR'
    meds = leaf_keys(texts)
    cands = [(p, w, locate(meds, w)) for p, w in ANCH]
    found = [c for c in cands if c[2]]
    res = {}
    for mult in (1, 2):
        hist = collections.Counter()
        for p, w, ls in found:
            offs = set()
            for l in ls:
                for d in (-1, 0, 1):
                    offs.add(mult * l - p + d)
            for o in offs:
                hist[o] += 1
        res[mult] = hist.most_common(1)[0] if hist else (None, 0)

    # Theil-Sen slope of leaf vs D2 page using first candidate leaf of each anchor
    pts = [(p, statistics.median(ls)) for p, w, ls in found]
    slopes = [(y2 - y1) / (x2 - x1) for i, (x1, y1) in enumerate(pts) for (x2, y2) in pts[i + 1:] if x2 - x1 >= 60]
    slope = statistics.median(slopes) if slopes else float('nan')
    def first(w):
        for p, ww, ls in cands:
            if ww == w and ls:
                return int(statistics.median(ls))
        return None
    line = (f'{ident}\tleaves={len(texts)}\tfound={len(found)}/{len(ANCH)}\tslope={slope:.3f}\t'
            f'1up(off,n)={res[1]}\t2up(off,n)={res[2]}\tleaf: answer={first("answer")} letter={first("letter")} whose={first("whose")}')
    if verbose:
        for p, w, ls in cands:
            print(f'   {p:4d} {w:16s} {ls[:6]}  off {[x - p for x in ls[:6]]}')
    return line


if __name__ == '__main__':
    args = sys.argv[1:]
    verbose = False
    if args and args[0] == '-v':
        verbose = True
        args = args[1:]
    if args and args[0] == '-f':
        args = [l.split()[0] for l in open(args[1]) if l.strip() and not l.startswith('#')]
    done = set()
    log = SCANS + '/quicktest_d3.tsv'
    if os.path.exists(log):
        done = {l.split('\t')[0] for l in open(log)}
    for ident in args:
        if ident in done and not verbose:
            continue
        try:
            line = test(ident, verbose)
        except Exception as e:
            line = f'{ident}\tERROR {e!r}'
        print(line, flush=True)
        if not verbose:
            open(log, 'a').write(line + '\n')
