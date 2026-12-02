"""Headword-sequence extraction and multi-scan merging for the D2 (second Wilkinson dictionary) test.

extract_caps(scan_id)   -> [(key, raw_headword, is_to, nchars)]   for dictionaries with ALL-CAPS headwords
extract_first(scan_id)  -> same, for dictionaries whose entries are one paragraph each with a Capitalised headword
merge(lists)            -> consensus sequence with per-source support

key = lower-case letters only, j->i, v->u (18th-century alphabetical order merges I/J and U/V).
"""
import sys, os, re, gzip, bisect, collections, unicodedata, pickle
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')


def paragraphs(scan_id):
    d = f'{ROOT}/scans/{scan_id}'
    p = d + '/searchtext.txt.gz'
    if os.path.exists(p):
        return gzip.open(p, 'rt', encoding='utf8', errors='replace').read().split('\n')
    import djvu_pages
    out = []
    for leaf in djvu_pages.load(d + '/djvu.xml'):
        for l in leaf['lines']:
            out.append(l[4])
    return out


def fold(t):
    t = t.replace('ſ', 's').replace('ﬅ', 'st').replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('æ', 'ae').replace('Æ', 'AE').replace('œ', 'oe')
    t = unicodedata.normalize('NFKD', t)
    return re.sub(r'[^a-z]', '', t.lower())


def key(t):
    return fold(t).replace('j', 'i').replace('v', 'u')


# ALL-CAPS headword: optional "To", caps word (internal apostrophes/hyphens/accent slashes/one stray space or dot),
# then comma or period, then a space and something containing a lower-case letter within the next 25 chars.
CAPS = re.compile(
    r"(?:^|(?<=[\s.;:,|!?)\]—-]))"
    r"(?P<to>T[o0O]\s{0,3})?"
    r"(?P<hw>[A-Z][A-Za-z'’‘`´^/\\\-]*(?:[ .]{1,2}[A-Z'’`´/\\\-]*[A-Z][A-Za-z'’`´/\\\-]*){0,3})"
    r"(?P<end>\s?[,.])(?=[^\n]{0,40}[a-zſ])", re.M)
ROMAN = re.compile(r'^[IVXLCDM]+$')
PARA = re.compile(r"^[^A-Za-z\n]{0,3}(?P<to>T[o0O]\s{0,3})?(?P<hw>[A-Z][A-Za-z'’‘`´^/\\\-]{3,})(?=[^\n]{15,})", re.M)


def extract_caps(scan_id, minlen=2):
    text = '\n'.join(re.sub(r'[ \t]+', ' ', p) for p in paragraphs(scan_id))
    out = []
    prev_end = 0
    for m in CAPS.finditer(text):
        hw = m.group('hw')
        k = key(hw)
        if len(k) < minlen:
            continue
        nup = sum(1 for c in hw if c.isupper()); nlo = sum(1 for c in hw if c.islower())
        if nup < 2 or nup < 0.7 * (nup + nlo):
            continue
        # cross references and citations in running text
        pre = text[max(0, m.start() - 6):m.start()]
        if re.search(r'(See|see|Vid\.|or)\s*$', pre):
            continue
        if not m.group('to') and ROMAN.match(hw.replace(' ', '')) and len(k) <= 4 and k not in ('mid', 'dim', 'lid', 'mix', 'vim', 'ill', 'civil', 'livid', 'vivid', 'mild', 'did', 'di', 'mi'):
            continue
        out.append([k, hw, bool(m.group('to')), m.start()])
    # second chance: paragraph-initial CAPS token not followed by , or . (OCR lost the punctuation)
    have = {e[3] for e in out}
    for m in PARA.finditer(text):
        if m.start('hw') in have or (m.group('to') and m.start('to') in have) or m.start() in have:
            continue
        hw = m.group('hw')
        k = key(hw)
        nup = sum(1 for c in hw if c.isupper()); nlo = sum(1 for c in hw if c.islower())
        if len(k) < 4 or nup < 3 or nup < 0.8 * (nup + nlo):
            continue
        if any(abs(m.start() - h) < 6 for h in ()):
            continue
        out.append([k, hw, bool(m.group('to')), m.start()])
    out.sort(key=lambda e: e[3])
    # remove near-coincident matches (same headword caught by both rules)
    ded = []
    for e in out:
        if ded and e[3] - ded[-1][3] < 5:
            continue
        ded.append(e)
    out = ded
    res = []
    for i, (k, hw, to, pos) in enumerate(out):
        nxt = out[i + 1][3] if i + 1 < len(out) else pos + 80
        res.append((k, hw, to, min(nxt - pos, 3000)))
    return res


def extract_first(scan_id, minlen=2):
    """One entry per paragraph; headword = text before the first comma (spelling dictionaries: Entick, Perry)."""
    res = []
    for para in paragraphs(scan_id):
        para = re.sub(r'[ \t]+', ' ', para)
        m = re.match(r"\s*[^A-Za-zÀ-ÿ]{0,3}([A-Za-zÀ-ÿſ][^,;.]{0,30}?)[,;.]\s*(\S.*)", para)
        if not m:
            continue
        hw = m.group(1)
        if len(hw.split()) > 3:
            continue
        to = bool(re.match(r'To\s', hw))
        k = key(re.sub(r'^To\s', '', hw))
        if len(k) < minlen or len(k) > 22:
            continue
        res.append((k, hw, to, len(para)))
    return res


def alpha_filter(seq, win=40):
    """Drop entries grossly out of alphabetical order.  Keeps the longest non-decreasing subsequence of keys
    plus any entry sharing a >=3-letter prefix (or 2 for short keys) with a kept neighbour."""
    keys = [e[0] for e in seq]
    # longest non-decreasing subsequence, O(n log n)
    tails, tails_idx, prev = [], [], [-1] * len(keys)
    for i, k in enumerate(keys):
        j = bisect.bisect_right(tails, k)
        if j == len(tails):
            tails.append(k); tails_idx.append(i)
        else:
            tails[j] = k; tails_idx[j] = i
        prev[i] = tails_idx[j - 1] if j > 0 else -1
    keep = set()
    i = tails_idx[-1] if tails_idx else -1
    while i >= 0:
        keep.add(i); i = prev[i]
    kept_sorted = sorted(keep)
    out = []
    for i, e in enumerate(seq):
        if i in keep:
            out.append(e); continue
        j = bisect.bisect_left(kept_sorted, i)
        nb = []
        if j > 0: nb.append(keys[kept_sorted[j - 1]])
        if j < len(kept_sorted): nb.append(keys[kept_sorted[j]])
        k = e[0]
        n = 3 if len(k) >= 4 else 2
        if any(k[:n] == x[:n] for x in nb):
            out.append(e)
    return out


def sim(a, b):
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if abs(la - lb) > max(2, 0.35 * max(la, lb)):
        return 0.0
    # edit distance
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        ca = a[i - 1]
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != b[j - 1]))
        prev = cur
    return 1.0 - prev[lb] / max(la, lb)


def _dp(A, B, ka, kb):
    """Global alignment of two short key lists. Returns list of (i or None, j or None)."""
    n, m = len(A), len(B)
    if n == 0:
        return [(None, j) for j in B]
    if m == 0:
        return [(i, None) for i in A]
    GAP = -0.15
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * GAP; T[i][0] = 1
    for j in range(1, m + 1):
        S[0][j] = j * GAP; T[0][j] = 2
    for i in range(1, n + 1):
        a = ka[A[i - 1]]
        for j in range(1, m + 1):
            s = sim(a, kb[B[j - 1]])
            sc = (2 * s - 1.2) if s < 1 else 1.0     # pair only if sim > 0.6
            best, t = S[i - 1][j - 1] + sc, 0
            if S[i - 1][j] + GAP > best:
                best, t = S[i - 1][j] + GAP, 1
            if S[i][j - 1] + GAP > best:
                best, t = S[i][j - 1] + GAP, 2
            S[i][j] = best; T[i][j] = t
    out = []
    i, j = n, m
    while i > 0 or j > 0:
        t = T[i][j]
        if i > 0 and j > 0 and t == 0:
            out.append((A[i - 1], B[j - 1])); i -= 1; j -= 1
        elif i > 0 and (t == 1 or j == 0):
            out.append((A[i - 1], None)); i -= 1
        else:
            out.append((None, B[j - 1])); j -= 1
    out.reverse()
    return out


def align(ka, kb, maxgap=400):
    """Align two key lists.  Returns list of (i or None, j or None) covering every element once, in order."""
    ca, cb = collections.Counter(ka), collections.Counter(kb)
    posb = {k: j for j, k in enumerate(kb) if cb[k] == 1}
    cand = [(i, posb[k]) for i, k in enumerate(ka) if ca[k] == 1 and k in posb and len(k) >= 4]
    # LIS on j
    tails, tidx, prev = [], [], [-1] * len(cand)
    for n, (i, j) in enumerate(cand):
        p = bisect.bisect_left(tails, j)
        if p == len(tails):
            tails.append(j); tidx.append(n)
        else:
            tails[p] = j; tidx[p] = n
        prev[n] = tidx[p - 1] if p > 0 else -1
    chain = []
    n = tidx[-1] if tidx else -1
    while n >= 0:
        chain.append(cand[n]); n = prev[n]
    chain.reverse()
    out = []
    pi, pj = 0, 0
    for (i, j) in chain + [(len(ka), len(kb))]:
        A = list(range(pi, i)); B = list(range(pj, j))
        if len(A) * len(B) > maxgap * maxgap:
            # too big for DP: emit as unaligned runs
            out += [(a, None) for a in A] + [(None, b) for b in B]
        else:
            out += _dp(A, B, ka, kb)
        if i < len(ka):
            out.append((i, j))
        pi, pj = i + 1, j + 1
    return out


def merge(named, order_ref=None):
    """named: list of (name, seq) with seq = [(key, raw, to, nchars)].
    Progressive union.  Returns list of dict(key, raws={name: raw}, to, sizes={name: nchars})."""
    name0, seq0 = named[0]
    M = [dict(keys={name0: e[0]}, raws={name0: e[1]}, to=e[2], sizes={name0: e[3]}) for e in seq0]
    for name, seq in named[1:]:
        km = [rep_key(e) for e in M]
        ks = [e[0] for e in seq]
        al = align(km, ks)
        N = []
        for i, j in al:
            if i is not None and j is not None:
                e = M[i]; s = seq[j]
                e['keys'][name] = s[0]; e['raws'][name] = s[1]; e['sizes'][name] = s[3]; e['to'] = e['to'] or s[2]
                N.append(e)
            elif i is not None:
                N.append(M[i])
            else:
                s = seq[j]
                N.append(dict(keys={name: s[0]}, raws={name: s[1]}, to=s[2], sizes={name: s[3]}))
        M = N
    return M


def rep_key(e):
    c = collections.Counter(e['keys'].values())
    top = c.most_common()
    best = max(top, key=lambda kv: (kv[1], len(kv[0])))
    return best[0]


if __name__ == '__main__':
    sid = sys.argv[1]
    seq = extract_caps(sid) if (len(sys.argv) < 3 or sys.argv[2] == 'caps') else extract_first(sid)
    f = alpha_filter(seq)
    print(sid, 'raw', len(seq), 'after alpha filter', len(f), file=sys.stderr)
    for e in f:
        print(e[0], e[1], int(e[2]), e[3], sep='\t')


def caps_tokens(scan_id):
    """Set of keys of every upper-case token in the raw text (used to decide whether a headword that the extractor
    did not find in a scan is nevertheless printed there)."""
    text = '\n'.join(paragraphs(scan_id))
    out = set()
    for m in re.finditer(r"[A-Z][A-Z'’\-]{2,}", text):
        out.add(key(m.group(0)))
    return out


def rank_filter(seq, win=30, tol=400):
    """Outlier filter that tolerates interleaved columns: drop entries whose alphabetical rank is far from the
    median rank of their neighbours in the text stream."""
    order = sorted(range(len(seq)), key=lambda i: seq[i][0])
    rank = [0] * len(seq)
    for r, i in enumerate(order):
        rank[i] = r
    import statistics
    out = []
    for i, e in enumerate(seq):
        nb = rank[max(0, i - win):i] + rank[i + 1:i + 1 + win]
        if not nb or abs(rank[i] - statistics.median(nb)) <= tol:
            out.append(e)
    return out


SPELLHW = re.compile(r"(?:^|(?<=[\s»*|]))(?P<hw>[A-Z][A-Za-z'’‘`´\\/<\-\u00c0-\u017f]{1,24}),\s?(?P<pos>[/f{JIl1!7]|[savpV]|ad|pr|part|pret|conj|int|pron|v\. ?[an])[.,:;]?\s", re.M)


def extract_spell(scan_id, minlen=2):
    """Spelling dictionaries (Perry): 'Head-word, s. short gloss' entries, several per OCR paragraph."""
    text = '\n'.join(re.sub(r'[ \t]+', ' ', p) for p in paragraphs(scan_id))
    out = []
    for m in SPELLHW.finditer(text):
        k = key(m.group('hw'))
        if len(k) < minlen or len(k) > 22:
            continue
        out.append((k, m.group('hw'), False, m.start()))
    res = []
    for i, (k, hw, to, pos) in enumerate(out):
        nxt = out[i + 1][3] if i + 1 < len(out) else pos + 40
        res.append((k, hw, to, min(nxt - pos, 600)))
    return res
