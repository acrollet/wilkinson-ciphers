"""Reconstructed D2 key and decoding worksheets from the best Sheridan model.

  python3 -I tools/d2_decode.py key         -> work/d2/reconstructed_key.tsv
  python3 -I tools/d2_decode.py sheets      -> work/d2/worksheet_<loc>.txt (token-by-token candidates for every letter)
  python3 -I tools/d2_decode.py evaltest    -> eval-excerpt accuracy with each token's own pair withheld
"""
import sys, os, re, bisect, collections, statistics
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
import d2_model as m
import d2_anchors
V = ROOT + '/vendor/wilkinson/'
OUT = ROOT + '/work/d2'
SEQ = 'sheridan_e1780_m3'
KAPPA = 1.5
WINDOW = {'same col': 2, 'adjacent col': 4, '2-5 cols': 6, '>5 cols': 10}
CONF = {'same col': 'B: same column as an anchor (LOO: 55% exact, 90% within 2)',
        'adjacent col': 'C: column adjacent to an anchored column (LOO: 17% exact, 56% within 2, 78% within 5)',
        '2-5 cols': 'D: 2-5 columns from an anchor (LOO: 18% exact, 50% within 2, 65% within 5)',
        '>5 cols': 'E: more than 5 columns from an anchor (LOO: 2% exact, 11% within 2, 35% within 5)'}
W_LOCS = ('1599', '1600', '1576')


def model(extra=True):
    S = m.Seq(SEQ)
    A = m.read_anchors()
    if extra:
        A += m.read_anchors(OUT + '/anchors_extra.tsv', use=('extra',))
    F = m.Fit(S, A, kappa=KAPPA)
    return S, F


def lookup(args):
    """python3 -I tools/d2_decode.py lookup G 468.22= W 526.18= ...   (numbering then code)"""
    S, F = model()
    it = iter(args)
    for numbering, code in zip(it, it):
        md = TOK_D.match(code)
        page, n, colm = int(md.group(1)), int(md.group(2)), md.group(3)
        for col in ([1] if colm == '-' else [2] if colm == '=' else [1, 2]):
            g = gloss_code(S, F, {}, page, col, n, numbering)
            lo = g['pred'] - 12; hi = g['pred'] + 12
            print(f"{numbering} {code} c{col} [{g['cls']}]: " + ' | '.join(('*' if i == g['pred'] else '') + S.label(i) for i in range(lo, hi + 1)))


# ------------------------------------------------------------------ table ([N]^) wordbank
def table():
    T = collections.defaultdict(list)      # code -> [(word, source)]
    for line, k, t, w in d2_anchors.eval_pairs():
        mm = re.match(r'^\[(\d+)\]\^(.*)$', t)
        if mm and '?' not in w:
            T[(int(mm.group(1)), mm.group(2))].append((w.lower(), 'eval'))
        mm = re.match(r'^\[170\]\^\[1167\]\^\+s$', t)
        if mm:
            T[(170, '[1167]^+s')].append(('always', 'eval'))
    for fn, src in (('wordbanks/wordbank.clean2', 'clean2'), ('wordbanks/wordbank', 'bank'), ('wordbanks/wordbank.miro', 'miro'),
                    ('wordbanks/literals', 'literals'), ('wordbanks/wordbank.guess', 'guess')):
        for line in open(V + fn, encoding='utf8'):
            if line.lstrip().startswith('#'):
                continue
            p = line.rstrip('\n').split('\t')
            if len(p) < 3:
                continue
            mm = re.match(r'^\[(\d+)\??\]?\^\]?(?:\s+(\+\w+))?$', p[0].strip())
            if not mm:
                continue
            w = p[2].strip()
            if not w or w.startswith('???'):
                continue
            T[(int(mm.group(1)), mm.group(2) or '')].append((w.lower(), src + (':' + p[1].strip() if src == 'bank' else '')))
    return T


def table_word(T, code, suf):
    """-> (text, certain?)"""
    obs = T.get((code, suf))
    if obs:
        c = collections.Counter(w for w, _ in obs)
        w, n = c.most_common(1)[0]
        srcs = {s.split(':')[0] for ww, s in obs if ww == w}
        sure = ('eval' in srcs or 'clean2' in srcs or 'literals' in srcs) and '?' not in w
        return w, sure
    base = T.get((code, ''))
    if base and suf:
        c = collections.Counter(w for w, _ in base)
        w = c.most_common(1)[0][0]
        return w + suf, False
    if suf:
        # any other suffixed observation gives the stem
        for (cc, ss), obs in T.items():
            if cc == code:
                return f'<{obs[0][0]} w/ {ss}>{suf}', False
    return None, False


def table_bracket(T, code):
    known = sorted({(c, collections.Counter(w for w, _ in obs).most_common(1)[0][0]) for (c, s), obs in T.items() if s == '' and c >= 150})
    lo = [w for c, w in known if c < code][-1:] or ['']
    hi = [w for c, w in known if c > code][:1] or ['']
    return f'{lo[0]}..{hi[0]}'


# ------------------------------------------------------------------ dictionary codes
def gloss_code(S, F, anchors_by_pos, page, col, n, numbering):
    gp = page + 1 if numbering == 'W' else page
    c = 2 * (gp - 1) + col
    known = anchors_by_pos.get((gp, col, n))
    pred, d = F.predict(c, n)
    cls = m.dist_class(d)
    k = WINDOW[cls]
    cands = [S.label(i) for i in range(pred - k, pred + k + 1)]
    return dict(gpage=gp, known=known, pred=pred, cls=cls, cands=cands, k=k)


def letters():
    """-> {loc: [line tokens]} from the unsolved transcript (first block only; the file repeats part of 3045)."""
    out = collections.OrderedDict()
    cur = None
    for line in open(V + 'data/unsolved/unsolved.ciphers.1078', encoding='utf8'):
        mm = re.search(r'LIBRARY OF CONGRESS (\d+)', line)
        if mm:
            cur = mm.group(1); out[cur] = []; continue
        if cur is None or not line.strip() or 'SKIPPED' in line or 'LEGAJO' in line:
            if cur == '1600' and not line.strip() and out[cur]:
                cur = 'tail'          # the block after 1600 repeats LOC 3045 (cleaned)
                out[cur] = []
            continue
        out[cur].append(line.split())
    out.pop('tail', None)
    return out


TOK_D = re.compile(r'^\[?(\d+)\]?\.\[?(\d+)\]?([-=]?)$')
TOK_T = re.compile(r'^\[([\d?.]+)\]?\^?$|^\[?([\d?.]+)\]\^$')


def sheets():
    S, F = model()
    T = table()
    anch = collections.defaultdict(list)
    for a in m.read_anchors(use=('clean',)) + m.read_anchors(OUT + '/anchors_extra.tsv', use=('extra',)):
        anch[(a['page'], a['col'], a['entry'])].append((a['word'] + a['suffix'], a['class']))
    L = letters()
    SUF = re.compile(r'^\+?(ing|s|d|ed|ly|y|n|est|r|er|ful|out|o|m|e|en|ern|st|full)$')
    for loc, lines in L.items():
        numbering = 'W' if loc in W_LOCS else 'G'
        with open(f'{OUT}/worksheet_{loc}.txt', 'w') as f:
            f.write(f'# LOC {loc}: worksheet. Page numbering {numbering}' + (' (code page + 1 = key page)' if numbering == 'W' else '') + '\n')
            f.write(f'# model {SEQ}; dictionary candidates run from pred-k to pred+k, * marks the predicted entry; class S=same column, A=adjacent, N=2-5 cols, F=far\n')
            for ln, toks in enumerate(lines, 1):
                gl = []; notes = []
                i = 0; nd = 0
                while i < len(toks):
                    t = toks[i]
                    md = TOK_D.match(t)
                    mt = re.match(r'^\[(\d+)\]\^$', t)
                    suf = ''
                    if (md or mt) and i + 1 < len(toks) and SUF.match(toks[i + 1]):
                        suf = '+' + toks[i + 1].lstrip('+'); i += 1
                    if md:
                        nd += 1
                        page, n, colm = int(md.group(1)), int(md.group(2)), md.group(3)
                        cols = [1] if colm == '-' else [2] if colm == '=' else [1, 2]
                        first = None
                        for col in cols:
                            g = gloss_code(S, F, anch, page, col, n, numbering)
                            mid = g['k']
                            if g['known']:
                                kn = '/'.join(sorted({w for w, c in g['known']}))
                                notes.append(f"   {{{nd}}} {t}{suf}  = {kn.upper()} (anchor)   [model: {g['cands'][mid]}]")
                                first = first or kn.upper()
                            else:
                                cs = ' | '.join(('*' + x if j == mid else x) for j, x in enumerate(g['cands']))
                                notes.append(f"   {{{nd}}} {t}{suf} c{col} [{ {'same col':'S','adjacent col':'A','2-5 cols':'N','>5 cols':'F'}[g['cls']] }]: {cs}")
                                first = first or g['cands'][mid] + '?'
                        gl.append(f'{{{nd}:{first}{suf}}}')
                    elif mt:
                        code = int(mt.group(1))
                        w, sure = table_word(T, code, suf if (code, suf) in T else '')
                        if w is None:
                            gl.append(f'[{code}:{table_bracket(T, code)}]{suf}')
                        else:
                            gl.append(w + ('' if (code, suf) in T or not suf else suf) + ('' if sure else '?'))
                    else:
                        gl.append('«' + t + '»')
                    i += 1
                f.write(f'\nL{ln}: ' + ' '.join(toks) + '\n  => ' + ' '.join(gl) + '\n' + '\n'.join(notes) + ('\n' if notes else ''))
    print('worksheets written for', list(L))


def key():
    """Column starts: anchored columns (median start of their anchors), pruned until every interval between consecutive
    anchored columns holds 14-42 entries per column, then mass interpolation between consecutive anchored columns."""
    S, F = model()
    refs = F.refs_for()
    M = F.M
    bycol = collections.defaultdict(list)
    for a in refs:
        bycol[a['c']].append(a)
    colE = {}
    for c, L in bycol.items():
        cnt = collections.Counter(a['E'] for a in L)
        top = max(cnt.values())
        colE[c] = int(statistics.median_low(sorted(e for e, k in cnt.items() if k == top)))
    cols = sorted(colE)
    dropped = []
    while True:
        bad = collections.Counter()
        for x, y in zip(cols, cols[1:]):
            r = (colE[y] - colE[x]) / (y - x)
            if not (14 <= r <= 42):
                bad[x] += 1; bad[y] += 1
        if not bad:
            break
        worst = max(bad, key=lambda c: (bad[c], -len(bycol[c])))
        cols.remove(worst); dropped.append(worst)
    starts = {}
    for c in range(1, 1533):
        i = bisect.bisect_left(cols, c)
        if i < len(cols) and cols[i] == c:
            starts[c] = colE[c]
        elif 0 < i < len(cols):
            cL, cR = cols[i - 1], cols[i]
            starts[c] = F._interp(c, cL, colE[cL], cR, colE[cR])
        else:
            near = cols[0] if i == 0 else cols[-1]
            mu = M[colE[near]] + (c - near) * F.lam
            starts[c] = min(max(bisect.bisect_left(M, mu), 0), S.n - 1)
    anch = collections.defaultdict(list)
    for a in F.located:
        anch[(a['page'], a['col'], a['entry'])].append(a)
    n_rows = 0
    per = []
    with open(OUT + '/reconstructed_key.tsv', 'w') as f:
        f.write('page\tcol\tentry\tpredicted_headword\tconfidence_class\tnote\n')
        for c in range(1, 1533):
            s = starts[c]
            e = starts[c + 1] if c < 1532 else min(S.n, s + 30)
            page, col = (c - 1) // 2 + 1, (c - 1) % 2 + 1
            i0 = bisect.bisect_left(cols, c)
            d = min([abs(c - cols[j]) for j in (i0 - 1, i0) if 0 <= j < len(cols)])
            cls = m.dist_class(d)
            per.append(e - s)
            for n in range(1, max(e - s, 0) + 1):
                i = s + n - 1
                if i >= S.n:
                    break
                note = ''
                conf = CONF[cls]
                for a in anch.get((page, col, n), []):
                    kind = 'extra' if a['class'] == 'extra' else 'clean'
                    note = f"anchor ({'this decode' if kind == 'extra' else a['provenance'][:40]}): {a['word']}{a['suffix']}"
                    if i in a['cand']:
                        conf = ('A2: anchor read from context in this decode (not independent evidence)' if kind == 'extra'
                                else 'A: anchor (word attested for this code in the 3044-45 plaintext or the 2020 wordbank)')
                    else:
                        note += ' -- the key gives a different headword here'
                f.write(f'{page}\t{col}\t{n}\t{S.label(i)}\t{conf}\t{note}\n')
                n_rows += 1
    print('key rows', n_rows, 'entries/column: median', statistics.median(per), 'min', min(per), 'max', max(per),
          '; anchored columns used', len(cols), 'dropped as inconsistent', sorted(dropped))


def evaltest():
    S, F = model(extra=False)
    rows = F.loo()
    byk = collections.defaultdict(list)
    for r in rows:
        byk[(r['page'], r['col'], r['entry'])].append(r)
    flagged = {(a['page'], a['col'], a['entry']): a for a in m.read_anchors(use=('conflict', 'nonmono', 'doubtful'))}
    # every dictionary token of the eval excerpt (tokens, not types)
    tot = collections.Counter(); n = 0
    detail = []
    for line, k, t, w in d2_anchors.eval_pairs():
        md = d2_anchors.CODE.match(t)
        if not md:
            continue
        n += 1
        page, entry, col, suf = int(md.group(1)), int(md.group(2)), 1 if md.group(3) == '-' else 2, md.group(4)
        if '?' in w:
            tot['plaintext unreadable'] += 1; continue
        cands = [r for r in byk.get((page, col, entry), []) if r['word'][:3] == w.lower()[:3]]
        if not cands:
            tot['excluded beforehand: conflicting / out-of-order pair (see anchors.tsv)'] += 1; continue
        r = cands[0]
        if r['err'] is None:
            tot['word not in sequence'] += 1; continue
        e = abs(r['err'])
        tot['exact' if e == 0 else 'off by 1' if e == 1 else 'off by 2' if e == 2 else 'off by 3-5' if e <= 5 else 'off by more than 5'] += 1
        detail.append((line, k, t, w, S.label(r['pred']), S.label(r['best']), r['err'], m.dist_class(r['dist'])))
    print('eval excerpt dictionary tokens:', n)
    for k2, v in tot.most_common():
        print(f'   {k2}: {v}')
    with open(OUT + '/eval_withheld.tsv', 'w') as f:
        f.write('line\ttoken\tcode\tplaintext\tpredicted_headword(own pair withheld)\tnearest_true_headword\terror_entries\tdistance_class\n')
        for d in detail:
            f.write('\t'.join(str(x) for x in d) + '\n')


if __name__ == '__main__':
    if sys.argv[1] == 'lookup':
        lookup(sys.argv[2:])
    else:
        {'key': key, 'sheets': sheets, 'evaltest': evaltest}[sys.argv[1]]()
