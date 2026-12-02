"""Leave-one-out validation of candidate headword sequences against the D2 anchors, with controls.
Writes work/d2/loo_results.tsv, work/d2/same_column_pairs.tsv, work/d2/controls_summary.md
"""
import sys, os, random, collections, statistics, math, itertools
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
import d2_model as m

OUT = ROOT + '/work/d2'
DICTS = [
    ('sheridan_e1780_m3', 'Sheridan, word list of the 1780 General Dictionary (2 scans; entries confirmed by >=3 of 8 Sheridan scans)', 'multi-scan'),
    ('sheridan_m3', 'Sheridan, union of 1780/1789/1790/1797 (>=3 of 8 scans)', 'multi-scan'),
    ('sheridan_e1789_m3', 'Sheridan, word list of the London 1789 2nd ed.', 'multi-scan'),
    ('sheridan_e1790_m3', 'Sheridan, word list of the London 1790 3rd ed.', 'multi-scan'),
    ('sheridan_e1797', 'Sheridan, word list of the London 1797 ed.', 'multi-scan'),
    ('sheridan_single1780', 'Sheridan 1780, ONE scan only (generaldictionar00sher), same pipeline as single-scan controls', 'single scan'),
    ('sheridan_single1789', 'Sheridan 1789, ONE scan only (11925164bsb)', 'single scan'),
    ('johnson8vo', 'Johnson, octavo abridgement (1756 + 1768 + two vol.-2 scans merged)', 'multi-scan (2 full + 2 half)'),
    ('johnson_single1756', 'Johnson, octavo abridgement 1756, ONE scan', 'single scan'),
    ('walker1791', 'Walker, Critical Pronouncing Dictionary 1791 (one Google scan)', 'single scan'),
    ('entick1784', "Entick/Crakelt 1784 (the verified D1 key: true page/column order, OCR headwords)", 'page-image key'),
    ('perry1788', "Perry, Royal Standard English Dictionary 1788 (BSB scan; OCR recovers ~40% of entries)", 'single scan, poor'),
    ('jones1798', "Jones, Sheridan Improved 1798 (ECCO microfilm OCR; ~60% of entries)", 'single scan, poor'),
    ('kenrick1773', "Kenrick 1773 (ECCO microfilm OCR; ~30% of entries)", 'single scan, very poor'),
]
CLASSES = ('same col', 'adjacent col', '2-5 cols', '>5 cols', 'all')


class Thinned(m.Seq):
    """Random deletion of entries from a base sequence (to calibrate what an incomplete OCR list does)."""
    def __init__(self, base, keep, seed):
        rnd = random.Random(seed)
        sel = [i for i in range(base.n) if rnd.random() < keep]
        self.name = f'{base.name}@{keep}'
        self.keys = [base.keys[i] for i in sel]; self.hws = [base.hws[i] for i in sel]
        self.tos = [base.tos[i] for i in sel]; self.sizes = [base.sizes[i] for i in sel]; self.sup = [base.sup[i] for i in sel]
        self.index = collections.defaultdict(list)
        for i, k in enumerate(self.keys):
            self.index[k].append(i)
        self.n = len(self.keys); self._sorted = None; self._mass = {}


def run(S, anchors, kappa=None):
    if kappa is None:
        kappa = m.best_kappa(S, anchors)[0][3]
    F = m.Fit(S, anchors, kappa=kappa)
    rows = F.loo()
    return F, rows, kappa


def fisher(a, b, c, d):
    """two-sided Fisher exact p for [[a,b],[c,d]]"""
    n = a + b + c + d
    def p(x):
        return math.comb(a + b, x) * math.comb(c + d, a + c - x) / math.comb(n, a + c)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, a + c - (c + d)), min(a + b, a + c) + 1) if p(x) <= p0 * (1 + 1e-9)))


def main():
    anchors = m.read_anchors()
    res = {}
    for name, desc, q in DICTS:
        S = m.Seq(name)
        F, rows, kappa = run(S, anchors)
        res[name] = (S, F, rows, kappa)
        print(name, 'done', file=sys.stderr)
    # ---------------- loo_results.tsv
    with open(OUT + '/loo_results.tsv', 'w') as f:
        f.write('dictionary\tpage\tcol\tentry\tword\tsuffix\tnumbering\tprovenance\tlocated\tmatch_level\tn_homographs\tnearest_anchor_cols\tdistance_class\t'
                'predicted_headword\ttrue_headword\terror_entries\n')
        for name, desc, q in DICTS:
            S, F, rows, kappa = res[name]
            for r in rows:
                if r['err'] is None:
                    f.write(f"{name}\t{r['page']}\t{r['col']}\t{r['entry']}\t{r['word']}\t{r['suffix']}\t{r['numbering']}\t{r['provenance']}\t0\t\t\t\t\t\t\t\n")
                else:
                    f.write(f"{name}\t{r['page']}\t{r['col']}\t{r['entry']}\t{r['word']}\t{r['suffix']}\t{r['numbering']}\t{r['provenance']}\t1\t{r['lev']}\t{len(r['cand'])}\t"
                            f"{r['dist']}\t{m.dist_class(r['dist'])}\t{S.label(r['pred'])}\t{S.label(r['best'])}\t{r['err']}\n")
    # ---------------- same-column pairs (clean + flagged anchors, flagged ones marked)
    allanch = m.read_anchors(use=('clean', 'conflict', 'nonmono'))
    bycol = collections.defaultdict(list)
    for a in allanch:
        bycol[a['c']].append(a)
    pairs = []
    for c, L in sorted(bycol.items()):
        L.sort(key=lambda a: a['entry'])
        for a, b in itertools.combinations(L, 2):
            if a['entry'] == b['entry']:
                continue
            pairs.append((a, b))
    with open(OUT + '/same_column_pairs.tsv', 'w') as f:
        f.write('page\tcol\tentry1\tword1\tentry2\tword2\tclasses\texpected_entries_between(entry2-entry1)\t' + '\t'.join(n for n, _, _ in DICTS) + '\n')
        tally = collections.Counter(); tot = collections.Counter()
        for a, b in pairs:
            exp = b['entry'] - a['entry']
            cells = []
            cleanpair = a['class'] == 'clean' and b['class'] == 'clean'
            for name, desc, q in DICTS:
                S = res[name][0]
                ca, _ = m.candidates(S, a['word'], a['suffix']); cb, _ = m.candidates(S, b['word'], b['suffix'])
                if not ca or not cb:
                    cells.append('n/a'); continue
                best = min((j - i for i in ca for j in cb), key=lambda d: abs(d - exp))
                cells.append(str(best) + ('' if best == exp else '*'))
                if cleanpair:
                    tot[name] += 1; tally[name] += (best == exp)
            f.write(f"{a['page']}\t{a['col']}\t{a['entry']}\t{a['word']}{a['suffix']}\t{b['entry']}\t{b['word']}{b['suffix']}\t{a['class']}/{b['class']}\t{exp}\t" + '\t'.join(cells) + '\n')
    # ---------------- thinning calibration
    base = res['sheridan_e1780_m3'][0]
    thin = {}
    for keep in (0.9, 0.85, 0.8):
        acc = collections.defaultdict(lambda: collections.Counter())
        for seed in range(6):
            T = Thinned(base, keep, seed)
            F, rows, kappa = run(T, anchors, kappa=res['sheridan_e1780_m3'][3])
            sm = m.summarize(rows)
            for cls in CLASSES:
                for k in ('n', 'exact', 'w1', 'w2', 'w5'):
                    acc[cls][k] += sm[cls][k]
        thin[keep] = acc
        print('thin', keep, 'done', file=sys.stderr)
    # ---------------- summary markdown
    L = []
    L.append('# D2 leave-one-out validation: Sheridan vs. control dictionaries\n')
    L.append(f'Anchors: {len(anchors)} clean (page, column, entry, word) observations (`anchors.tsv`, class = clean). '
             'For each anchor the column start is predicted from all other anchors (every observation of the same code is withheld) and the '
             'error is (index of the anchor word in the candidate sequence) - (predicted index), in headword entries. '
             'A word with several headword entries (noun/verb homographs) is scored against the nearest of them. '
             'Distance = columns to the nearest other anchored column.\n')
    L.append('The mass parameter (how text length converts to column space) was tuned per dictionary on the same anchors '
             '(one parameter; the same grid for every dictionary).\n')
    L.append('## Sequence quality\n')
    L.append('| dictionary | source | entries in sequence | anchors located | located by exact form / stem / fuzzy |')
    L.append('|---|---|---|---|---|')
    for name, desc, q in DICTS:
        S, F, rows, kappa = res[name]
        lev = collections.Counter(r['lev'] for r in rows if r['err'] is not None)
        L.append(f"| `{name}` {desc} | {q} | {S.n} | {len(F.located)}/{len(anchors)} | {lev[1]} / {lev[2]} / {lev[3]} |")
    L.append('')
    for cls in CLASSES:
        L.append(f'## Distance class: {cls}\n')
        L.append('| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |')
        L.append('|---|---|---|---|---|---|---|')
        for name, desc, q in DICTS:
            sm = m.summarize(res[name][2])[cls]
            if sm['n'] == 0:
                L.append(f'| `{name}` | 0 | | | | | |'); continue
            pc = lambda k: f"{sm[k]} ({100 * sm[k] / sm['n']:.0f}%)"
            L.append(f"| `{name}` | {sm['n']} | {pc('exact')} | {pc('w1')} | {pc('w2')} | {pc('w5')} | {sm['med']} |")
        for keep, acc in thin.items():
            a = acc[cls]
            if a['n']:
                pc = lambda k: f"{a[k] / 6:.1f} ({100 * a[k] / a['n']:.0f}%)"
                L.append(f"| *Sheridan e1780_m3 with a random {100 - int(keep * 100)}% of entries deleted (mean of 6 draws)* | {a['n'] / 6:.0f} | {pc('exact')} | {pc('w1')} | {pc('w2')} | {pc('w5')} | |")
        L.append('')
    # paired comparison on common subset
    L.append('## Paired comparison on anchors located in both sequences\n')
    L.append('Sheridan = `sheridan_e1780_m3`. "S better" = anchors where Sheridan\'s absolute error is smaller; sign-test p is two-sided on the non-ties.\n')
    L.append('| control | common anchors | S exact / control exact | S within ±2 / control within ±2 | S better / tie / control better | sign-test p |')
    L.append('|---|---|---|---|---|---|')
    key = lambda r: (r['page'], r['col'], r['entry'], r['word'], r['suffix'])
    SR = {key(r): r for r in res['sheridan_e1780_m3'][2] if r['err'] is not None}
    for name, desc, q in DICTS:
        if name.startswith('sheridan_e1780_m3'):
            continue
        CR = {key(r): r for r in res[name][2] if r['err'] is not None}
        common = [k for k in SR if k in CR]
        sb = sum(1 for k in common if abs(SR[k]['err']) < abs(CR[k]['err'])); cb = sum(1 for k in common if abs(SR[k]['err']) > abs(CR[k]['err']))
        n = sb + cb
        p = min(1.0, 2 * sum(math.comb(n, x) for x in range(0, min(sb, cb) + 1)) / 2 ** n) if n else 1.0
        L.append(f"| `{name}` | {len(common)} | {sum(1 for k in common if SR[k]['err'] == 0)} / {sum(1 for k in common if CR[k]['err'] == 0)} | "
                 f"{sum(1 for k in common if abs(SR[k]['err']) <= 2)} / {sum(1 for k in common if abs(CR[k]['err']) <= 2)} | {sb} / {len(common) - n} / {cb} | {p:.3g} |")
    L.append('')
    L.append('## Same-column and adjacent-column exact hits: Sheridan against each control (Fisher exact, two-sided)\n')
    L.append('| control | same col: S exact/n vs control exact/n | p | adjacent col: S vs control | p |')
    L.append('|---|---|---|---|---|')
    ss = m.summarize(res['sheridan_e1780_m3'][2])
    for name, desc, q in DICTS[1:]:
        cs = m.summarize(res[name][2])
        cells = []
        for cls in ('same col', 'adjacent col'):
            a, n1, c, n2 = ss[cls]['exact'], ss[cls]['n'], cs[cls]['exact'], cs[cls]['n']
            cells.append(f"{a}/{n1} vs {c}/{n2}")
            cells.append(f"{fisher(a, n1 - a, c, n2 - c):.2f}" if n2 else 'n/a')
        L.append(f"| `{name}` | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} |")
    L.append('')
    L.append('## Same-column pairs (no interpolation)\n')
    L.append('For every pair of clean anchors in one column: is entry2 - entry1 equal to the number of headword entries between the two words '
             '(best choice among homograph entries)? Full list with expected vs. actual: `same_column_pairs.tsv`.\n')
    L.append('| dictionary | pairs testable | pairs with the exact count |')
    L.append('|---|---|---|')
    for name, desc, q in DICTS:
        L.append(f"| `{name}` | {tot[name]} | {tally[name]} |")
    L.append('')
    open(OUT + '/controls_summary.md', 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
