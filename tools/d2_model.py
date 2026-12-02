"""Layout model for the second Wilkinson dictionary (D2).

A candidate dictionary is an ordered headword sequence S (work/d2/seq/<name>.tsv) with a relative text mass per
entry.  A D2 code (page, col, n) is the n-th headword entry of column c = 2*(page-1)+col, so each anchor
(page, col, n, word) fixes start(c) = idx(word) - n + 1.  Columns between anchored columns are filled by
interpolation, either linearly in entry count ('count') or linearly in cumulative text mass ('mass': each
entry occupies max(1, ceil(kappa*size)) lines).

Library + CLI:
  python3 -I tools/d2_model.py loo <seqname> [...]      leave-one-out validation table
"""
import sys, os, re, csv, bisect, collections, statistics, math
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
from d2_seq import key, fold, sim

SEQDIR = ROOT + '/work/d2/seq'


class Seq:
    def __init__(self, name):
        self.name = name
        self.keys, self.hws, self.tos, self.sizes, self.sup = [], [], [], [], []
        for line in open(f'{SEQDIR}/{name}.tsv', encoding='utf8'):
            p = line.rstrip('\n').split('\t')
            self.keys.append(p[1]); self.hws.append(p[2]); self.tos.append(p[3] == '1')
            self.sizes.append(float(p[4])); self.sup.append(p[5] if len(p) > 5 else '')
        self.index = collections.defaultdict(list)
        for i, k in enumerate(self.keys):
            self.index[k].append(i)
        self.n = len(self.keys)
        self._sorted = None
        self._mass = {}

    def mass(self, kappa):
        """cumulative column mass before entry i (len n+1).
        kappa=None -> entry count; kappa=float -> lines, each entry max(1, ceil(kappa*size));
        kappa=('lin', phi) -> phi + size (continuous)."""
        if kappa not in self._mass:
            M = [0.0]
            for s in self.sizes:
                if kappa is None:
                    w = 1.0
                elif isinstance(kappa, tuple):
                    w = kappa[1] + min(s, 12.0)
                else:
                    w = max(1.0, math.ceil(kappa * min(s, 12.0) - 0.15))
                M.append(M[-1] + w)
            self._mass[kappa] = M
        return self._mass[kappa]

    def fuzzy(self, k, minsim=0.84):
        """indexes of entries whose key is within a small edit distance of k (same first letter)."""
        if self._sorted is None:
            self._sorted = sorted((kk, i) for i, kk in enumerate(self.keys))
        lo = bisect.bisect_left(self._sorted, (k[:2], -1))
        hi = bisect.bisect_right(self._sorted, (k[:2] + '￿', 0))
        out = []
        for kk, i in self._sorted[lo:hi]:
            if abs(len(kk) - len(k)) <= 2 and sim(k, kk) >= minsim:
                out.append(i)
        return out

    def label(self, i):
        if i < 0 or i >= self.n:
            return '-'
        return ('To ' if self.tos[i] else '') + self.hws[i]


IRREG = {'gave': ['give'], 'had': ['had', 'have'], 'wrote': ['write'], 'written': ['written', 'write'], 'countries': ['country'],
         'carried': ['carry'], 'done': ['done', 'do'], 'men': ['man'], 'showed': ['show', 'shew'], 'shown': ['show', 'shew'],
         'sent': ['sent', 'send'], 'made': ['made', 'make'], 'said': ['said', 'say'], 'found': ['found', 'find'],
         'missing': ['miss'], 'becoming': ['becoming', 'become'], 'beginning': ['beginning', 'begin'], 'understood': ['understand'],
         'undertaking': ['undertaking', 'undertake'], 'taken': ['taken', 'take'], 'gone': ['gone', 'go'], 'given': ['given', 'give'],
         'known': ['known', 'know'], 'began': ['begin'], 'left': ['left', 'leave'], 'held': ['held', 'hold'], 'kept': ['keep'],
         'thought': ['thought', 'think'], 'brought': ['bring'], 'lost': ['lost', 'lose'], 'met': ['meet'], 'paid': ['pay']}
SPELL = [(r'or$', 'our'), (r'or(?=(able|ably|ite|ed|ing|er|s)$)', 'our'), (r'ic$', 'ick'), (r'ics$', 'icks'), (r'ction$', 'xion'),
         (r'^complete', 'compleat'), (r'^enclos', 'inclos'), (r'^inclos', 'enclos'), (r'^show', 'shew'), (r'ise$', 'ize'),
         (r'^entire', 'intire'), (r'ence$', 'ance'), (r'ense$', 'ence'), (r'^control', 'controul'), (r'^risk', 'risque'),
         (r'^enquir', 'inquir'), (r'^inquir', 'enquir'), (r'^endeavor', 'endeavour'), (r'^despatch', 'dispatch'),
         (r'^dispatch', 'despatch'), (r'^intrust', 'entrust'), (r'^entrust', 'intrust'), (r'^insur', 'ensur'), (r'^ensur', 'insur'),
         (r'^cipher', 'cypher'), (r'^cypher', 'cipher'), (r'^sovereign', 'soveraign'), (r'^chuse', 'choose'), (r'^choose', 'chuse'),
         (r'^surpris', 'surpriz'), (r'^negotiat', 'negociat'), (r'^expens', 'expenc'), (r'^defens', 'defenc'), (r'^pretens', 'pretenc'),
         (r'^steady', 'steddy'), (r'^gaol', 'jail'), (r'^jail', 'gaol'), (r'^authoris', 'authoriz'), (r'^apologis', 'apologiz')]


def variants(w):
    out = [w]
    for pat, rep in SPELL:
        v = re.sub(pat, rep, w)
        if v != w and v not in out:
            out.append(v)
    return out


def strip_suffix(w, suf):
    out = []
    if suf in ('d', 'ed'):
        if w.endswith('ied'): out.append(w[:-3] + 'y')
        if w.endswith('ed'): out += [w[:-2], w[:-1]]
        if w.endswith('ed') and len(w) > 5 and w[-3] == w[-4]: out.append(w[:-3])
        if w.endswith('d') and not w.endswith('ed'): out.append(w[:-1])
    elif suf == 'ing':
        if w.endswith('ing'):
            out += [w[:-3], w[:-3] + 'e']
            if len(w) > 6 and w[-4] == w[-5]: out.append(w[:-4])
    elif suf in ('s', 'es'):
        if w.endswith('ies'): out.append(w[:-3] + 'y')
        if w.endswith('es'): out.append(w[:-2])
        if w.endswith('s'): out.append(w[:-1])
    elif suf == 'ly':
        if w.endswith('ily'): out.append(w[:-3] + 'y')
        if w.endswith('ly'): out.append(w[:-2])
        if w.endswith('ly'): out.append(w[:-2] + 'le')
    elif suf in ('r', 'er'):
        if w.endswith('er'): out += [w[:-2], w[:-1]]
    elif suf == 'est':
        if w.endswith('est'): out += [w[:-3], w[:-2]]
    elif suf == 'n':
        if w.endswith('n'): out.append(w[:-1])
        if w.endswith('en'): out.append(w[:-2])
    elif suf in ('ful', 'ment', 'ance', 'out', 'y', 'o', 'm', 'e'):
        if w.endswith(suf): out.append(w[:-len(suf)])
    return [o for o in out if len(o) >= 2]


def lemma_levels(word, suffix=''):
    """Priority levels of candidate headword keys for a plaintext word (suffix = cipher suffix mark, e.g. '+ing')."""
    w = fold(word)
    suf = suffix.replace('+', '').strip().lower()
    L1 = []
    if suf:
        L1 += strip_suffix(w, suf)
        if not L1:
            L1.append(w)
    else:
        L1.append(w)
    L1 = [v for b in L1 for v in variants(b)]
    L2 = []
    L2 += IRREG.get(w, [])
    for s in ('s', 'd', 'ing', 'ly'):
        L2 += strip_suffix(w, s)
    if suf:
        L2.append(w)
    L2 = [v for b in L2 for v in variants(b)]
    seen = set(); out = []
    for L in (L1, L2):
        LL = []
        for k in L:
            k = key(k)
            if k not in seen:
                seen.add(k); LL.append(k)
        out.append(LL)
    return out


def candidates(S, word, suffix=''):
    """-> (list of sequence indexes, level) ; level 1 = form as written, 2 = stemmed, 3 = fuzzy spelling."""
    L1, L2 = lemma_levels(word, suffix)
    for lev, L in ((1, L1), (2, L2)):
        idx = sorted({i for k in L for i in S.index.get(k, [])})
        if idx:
            return idx, lev
    idx = sorted({i for k in L1 for i in S.fuzzy(k)})
    if idx:
        return idx, 3
    return [], 0


def read_anchors(path=ROOT + '/work/d2/anchors.tsv', use=('clean',)):
    A = []
    for r in csv.DictReader(open(path, encoding='utf8'), delimiter='\t'):
        if r['class'] not in use:
            continue
        r['page'] = int(r['page']); r['col'] = int(r['col']); r['entry'] = int(r['entry'])
        r['c'] = 2 * (r['page'] - 1) + r['col']
        A.append(r)
    return A


class Fit:
    """Anchors located in S, with candidate resolution and interpolation."""

    def __init__(self, S, anchors, kappa=None, gross=0.6):
        self.S = S; self.kappa = kappa; self.M = S.mass(kappa); self.gross = gross
        self.A = []
        for a in anchors:
            idx, lev = candidates(S, a['word'], a.get('suffix', ''))
            b = dict(a); b['cand'] = idx; b['lev'] = lev
            self.A.append(b)
        self.located = [a for a in self.A if a['cand']]
        self._resolve()

    # ---- candidate resolution against a robust trend in cumulative-mass space ----
    def _mcol(self, i, n):
        return self.M[min(max(i - n + 1, 0), self.S.n)]

    def _resolve(self):
        L = self.located
        M = self.M
        tot = M[-1]
        for a in L:
            exp = (a['c'] - 1) / 1532.0 * tot
            a['idx'] = min(a['cand'], key=lambda i: abs(self._mcol(i, a['entry']) - exp))
        if len(L) < 8:
            for a in L:
                a['E'] = a['idx'] - a['entry'] + 1; a['inlier'] = True; a['res'] = 0.0
            self.lam = tot / 1532.0; self.alpha = 0.0; self.rho = self.S.n / 1532.0
            return
        pts = sorted((a['c'], self._mcol(a['idx'], a['entry'])) for a in L)
        slopes = [(y2 - y1) / (x2 - x1) for i, (x1, y1) in enumerate(pts) for x2, y2 in pts[i + 1::5] if x2 - x1 > 40]
        lam = statistics.median(slopes) if slopes else tot / 1532.0
        alpha = statistics.median([y - lam * x for x, y in pts])
        Ls = sorted(L, key=lambda a: (a['c'], a['entry']))
        for a in Ls:
            a['bad'] = False
        g = lambda a, i: (self._mcol(i, a['entry']) - alpha - lam * a['c']) / lam        # global residual, columns
        for it in range(3):
            for n, a in enumerate(Ls):
                left = [b for b in Ls[max(0, n - 12):n] if b['c'] < a['c'] and not b['bad']][-4:]
                right = [b for b in Ls[n + 1:n + 13] if b['c'] > a['c'] and not b['bad']][:4]
                nb = left + right
                if len(nb) < 3:
                    nb = [b for b in Ls if b is not a and b['c'] != a['c'] and not b['bad']]
                    nb = sorted(nb, key=lambda b: abs(b['c'] - a['c']))[:6]
                P = [(b['c'], g(b, b['idx'])) for b in nb]
                sl = [(y2 - y1) / (x2 - x1) for i, (x1, y1) in enumerate(P) for x2, y2 in P[i + 1:] if x2 != x1]
                sl = statistics.median(sl) if sl else 0.0
                ic = statistics.median([y - sl * x for x, y in P]) if P else 0.0
                loc = ic + sl * a['c']
                best = min(a['cand'], key=lambda i: abs(g(a, i) - loc))
                a['idx'] = best
                a['res'] = g(a, best) - loc
                a['gres'] = g(a, best)
            for a in Ls:
                a['bad'] = abs(a['res']) > self.gross
        for a in L:
            a['E'] = a['idx'] - a['entry'] + 1
            a['inlier'] = abs(a['res']) <= self.gross
        self.lam, self.alpha = lam, alpha
        self.rho = self.S.n / 1532.0

    def refs_for(self, target=None):
        """Inlier anchors other than the target code, with homograph candidates re-chosen so that anchors sharing a
        column agree on the column start where possible (the target takes no part in that choice)."""
        R = [dict(b) for b in self.located if not (target is not None and b['c'] == target['c'] and b['entry'] == target['entry'])]
        bycol = collections.defaultdict(list)
        for b in R:
            bycol[b['c']].append(b)
        for c, bs in bycol.items():
            if len(bs) < 2:
                continue
            votes = collections.Counter(i - b['entry'] + 1 for b in bs for i in b['cand'])
            # prefer the start supported by most anchors, ties broken by closeness to the trend choice
            cur = statistics.median([b['E'] for b in bs])
            E = max(votes, key=lambda e: (votes[e], -abs(e - cur)))
            if votes[E] >= 2:
                for b in bs:
                    i = min(b['cand'], key=lambda i: abs(i - b['entry'] + 1 - E))
                    if abs(i - b['entry'] + 1 - E) <= abs(b['E'] - E):
                        b['idx'] = i; b['E'] = i - b['entry'] + 1
        return R

    # ---- column start from a set of reference anchors ----
    def _interp(self, c, cL, EL, cR, ER):
        M = self.M
        EL = min(max(EL, 0), self.S.n); ER = min(max(ER, 0), self.S.n)
        if ER <= EL:
            return None
        mu = M[EL] + (c - cL) / (cR - cL) * (M[ER] - M[EL])
        i = bisect.bisect_left(M, mu, EL, ER + 1)
        if i > EL and abs(M[i - 1] - mu) <= abs(M[min(i, self.S.n)] - mu):
            i -= 1
        return i

    def start(self, c, refs, nside=3):
        """refs: anchors with resolved 'E'.  Returns (start index, distance in columns to nearest ref column).
        Same column: the start those anchors give (mode, then median).  Otherwise: weighted median of the mass
        interpolations between each of the nside nearest anchored columns below and above (weight 1/span), which
        tolerates one wrong anchor on either side."""
        same = [a['E'] for a in refs if a['c'] == c]
        if same:
            cnt = collections.Counter(same)
            top = max(cnt.values())
            return int(statistics.median_low(sorted(e for e, k in cnt.items() if k == top))), 0
        bycol = collections.defaultdict(list)
        for a in refs:
            bycol[a['c']].append(a['E'])
        cols = sorted(bycol)
        colE = {k: int(statistics.median_low(v)) for k, v in bycol.items()}
        i = bisect.bisect_left(cols, c)
        below = cols[max(0, i - nside):i][::-1]
        above = cols[i:i + nside]
        if below and above:
            preds = []
            for cL in below:
                for cR in above:
                    p = self._interp(c, cL, colE[cL], cR, colE[cR])
                    if p is not None:
                        preds.append((p, 1.0 / (cR - cL)))
            if preds:
                preds.sort()
                tot = sum(w for _, w in preds); acc = 0.0
                for p, w in preds:
                    acc += w
                    if acc >= tot / 2:
                        return p, min(c - below[0], above[0] - c)
        # extrapolate from the nearest anchored column with the global mass per column
        near = below[0] if below else above[0]
        E0 = min(max(colE[near], 0), self.S.n)
        mu = self.M[E0] + (c - near) * self.lam
        return min(max(bisect.bisect_left(self.M, mu), 0), self.S.n - 1), abs(c - near)

    def predict(self, c, n, refs=None):
        refs = self.refs_for() if refs is None else refs
        s, d = self.start(c, refs)
        return s + n - 1, d

    def loo(self):
        rows = []
        for a in self.A:
            if not a['cand']:
                rows.append(dict(a, pred=None, err=None, dist=None)); continue
            refs = self.refs_for(a)
            pred, d = self.predict(a['c'], a['entry'], refs)
            best = min(a['cand'], key=lambda i: abs(i - pred))
            rows.append(dict(a, pred=pred, err=best - pred, dist=d, best=best))
        return rows


def dist_class(d):
    if d is None: return 'n/a'
    if d == 0: return 'same col'
    if d == 1: return 'adjacent col'
    if d <= 5: return '2-5 cols'
    return '>5 cols'


def summarize(rows):
    out = {}
    for cls in ('same col', 'adjacent col', '2-5 cols', '>5 cols', 'all'):
        R = [r for r in rows if r['err'] is not None and (cls == 'all' or dist_class(r['dist']) == cls)]
        n = len(R)
        out[cls] = dict(n=n, exact=sum(1 for r in R if r['err'] == 0), w1=sum(1 for r in R if abs(r['err']) <= 1),
                        w2=sum(1 for r in R if abs(r['err']) <= 2), w5=sum(1 for r in R if abs(r['err']) <= 5),
                        med=statistics.median([abs(r['err']) for r in R]) if R else None)
    return out


def best_kappa(S, anchors, grid=(None, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, ('lin', 0.0), ('lin', 0.15), ('lin', 0.3), ('lin', 0.6), ('lin', 1.2))):
    res = []
    for k in grid:
        F = Fit(S, anchors, kappa=k)
        rows = [r for r in F.loo() if r['err'] is not None and r['dist'] and 0 < r['dist'] <= 8]
        if not rows:
            continue
        mae = sum(min(abs(r['err']), 30) for r in rows) / len(rows)
        res.append((mae, -sum(1 for r in rows if r['err'] == 0), str(k), k))
    res.sort()
    return res


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'loo':
        anchors = read_anchors()
        for name in sys.argv[2:]:
            S = Seq(name)
            bk = best_kappa(S, anchors)
            k = bk[0][3]
            F = Fit(S, anchors, kappa=k)
            rows = F.loo()
            sm = summarize(rows)
            nloc = len(F.located)
            print(f'== {name}: {S.n} entries; anchors located {nloc}/{len(anchors)}; inliers {sum(a["inlier"] for a in F.located)}; '
                  f'lines/col={F.lam:.1f}; kappa={k}  (grid: {[(round(m,2), -e, kk) for m, e, kk, _ in bk]})')
            for cls, v in sm.items():
                if v['n']:
                    print(f'   {cls:13s} n={v["n"]:3d} exact={v["exact"]:3d} ({100*v["exact"]/v["n"]:.0f}%)  ±1={v["w1"]:3d}  ±2={v["w2"]:3d}  ±5={v["w5"]:3d}  median|err|={v["med"]}')
