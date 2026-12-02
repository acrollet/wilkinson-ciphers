"""Build headword sequences (candidate S for the D2 layout model) for Sheridan and for control dictionaries.
Output: work/d2/seq/<name>.tsv  with columns  idx, key, headword, to(0/1), size(relative text mass), nsupport, sources
Usage: python3 -I tools/d2_build.py [name ...]
"""
import sys, os, re, collections, statistics, pickle, bisect
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
import d2_seq as D
OUT = ROOT + '/work/d2/seq'
os.makedirs(OUT, exist_ok=True)
CACHE = ROOT + '/work/d2/seq/_cache'
os.makedirs(CACHE, exist_ok=True)


def cached(name, fn):
    p = f'{CACHE}/{name}.pkl'
    if os.path.exists(p):
        return pickle.load(open(p, 'rb'))
    v = fn()
    pickle.dump(v, open(p, 'wb'))
    return v


def scan_seq(ids, mode='caps'):
    """ids: list of scan ids forming one copy (volumes in order).  Returns alpha-filtered, stably key-sorted list
    of (key, raw, to, size)."""
    def go():
        seq = []
        for sid in ids:
            seq += D.extract_caps(sid) if mode == 'caps' else (D.extract_spell(sid) if mode == 'spell' else D.extract_first(sid))
        if mode == 'caps':
            seq = D.alpha_filter(seq)
        else:
            seq = D.rank_filter(D.rank_filter(seq))
        seq = sorted(seq, key=lambda e: e[0])          # stable: repairs OCR reading-order interleaving
        return seq
    return cached('scan_' + '+'.join(ids)[-80:] + '_' + mode, go)


def sheridan1797_coords():
    """Coordinate-based (left-margin) extraction from the djvu.xml of the London 1797 edition: print order."""
    def go():
        import djvu_pages
        out = []
        for path in ('completedictiona01sheriala', 'completedictiona02sheriala'):
            for leaf in djvu_pages.load(f'{ROOT}/scans/{path}/djvu.xml'):
                W = leaf['width']
                lines = [l for l in leaf['lines'] if l[4].strip()]
                if len(lines) < 30:
                    continue
                mid = W * 0.47
                for sel in ([l for l in lines if l[0] < mid * 0.75], [l for l in lines if mid * 0.95 < l[0] < W * 0.8]):
                    if len(sel) < 15:
                        continue
                    xs = sorted(l[0] for l in sel)
                    left = xs[len(xs) // 6]
                    sel.sort(key=lambda l: l[1])
                    for x0, y0, x1, y1, t in sel:
                        ok = not (x0 - left > 0.012 * W or left - x0 > 0.03 * W)
                        m = re.match(r"\s*(T[o0<?]+\s+)?([A-Z][A-Z' \-]{1,}[A-Z])\b", t.replace('ſ', 's')) if ok else None
                        k = D.key(m.group(2)) if m else ''
                        if m and len(k) >= 2:
                            out.append([k, m.group(2), bool(m.group(1)), len(t)])
                        elif out:
                            out[-1][3] += len(t)
        out = [tuple(e) for e in out]
        return D.alpha_filter(out)
    return cached('sheridan1797_coords', go)


def merge_into(M, name, seq, window=10):
    """M: list of entry dicts in backbone order.  seq: sorted scan list.  Adds support / inserts new entries."""
    km = [D.rep_key(e) for e in M]
    ks = [e[0] for e in seq]
    al = D.align(km, ks)
    N = []          # (entry, new_from_j or None)
    for i, j in al:
        if i is not None and j is not None:
            e = M[i]; s = seq[j]
            e['keys'][name] = s[0]; e['raws'][name] = s[1]; e['sizes'][name] = s[3]; e['tos'][name] = s[2]
            N.append((e, None))
        elif i is not None:
            N.append((M[i], None))
        else:
            s = seq[j]
            N.append((dict(keys={name: s[0]}, raws={name: s[1]}, sizes={name: s[3]}, tos={name: s[2]}), j))
    # crossing repair: an inserted scan entry equal/similar to a nearby backbone entry lacking this scan
    drop = set()
    for p, (e, j) in enumerate(N):
        if j is None:
            continue
        k = seq[j][0]
        best = None
        for q in range(max(0, p - window), min(len(N), p + window + 1)):
            f, jj = N[q]
            if jj is not None or name in f['keys']:
                continue
            s = D.sim(k, D.rep_key(f))
            if s >= 0.8 and (best is None or s > best[0]):
                best = (s, q)
        if best:
            f = N[best[1]][0]
            s = seq[j]
            f['keys'][name] = s[0]; f['raws'][name] = s[1]; f['sizes'][name] = s[3]; f['tos'][name] = s[2]
            drop.add(p)
    return [e for p, (e, j) in enumerate(N) if p not in drop]


def build(sources, backbone=None):
    """sources: list of (name, seq).  backbone: (name, seq in print order) or None (then first source, sorted)."""
    if backbone is None:
        backbone = sources[0]; sources = sources[1:]
    name0, seq0 = backbone
    M = [dict(keys={name0: e[0]}, raws={name0: e[1]}, sizes={name0: e[3]}, tos={name0: e[2]}) for e in seq0]
    for name, seq in sources:
        M = merge_into(M, name, seq)
        print(f'   merged {name}: {len(seq)} -> total {len(M)}', file=sys.stderr)
    return M


def finalize(M, allsrc, valid=None, minsup=2, exclude_only=None):
    """Keep an entry if it is supported by >= minsup scans, or by one scan with a key known from other scans
    (valid) that is not a same-scan duplicate of a neighbour (re-photographed page).  exclude_only: set of source
    names; entries supported only by those sources are dropped (edition-specific additions)."""
    scale = {}
    for n in allsrc:
        v = [e['sizes'][n] for e in M if n in e['sizes']]
        scale[n] = statistics.median(v) if v else 1.0
    keys = [D.rep_key(e) for e in M]
    rows = []
    for p, e in enumerate(M):
        sup = len(e['keys'])
        k = keys[p]
        if exclude_only and set(e['keys']) <= exclude_only:
            continue
        if sup < minsup and len(allsrc) >= minsup:
            if not (valid and k in valid):
                continue
            src = next(iter(e['keys']))
            if any(q != p and keys[q] == k and src in M[q]['keys'] for q in range(max(0, p - 8), min(len(M), p + 9))):
                continue
        raw = next(r for n, r in e['raws'].items() if e['keys'][n] == k)
        to = sum(e['tos'].values()) * 2 >= len(e['tos'])
        size = statistics.median([e['sizes'][n] / scale[n] for n in e['sizes']])
        rows.append((k, re.sub(r'\s+', ' ', raw), int(to), round(size, 3), sup, ','.join(sorted(e['keys']))))
    return rows


def write(name, rows):
    with open(f'{OUT}/{name}.tsv', 'w') as f:
        for i, r in enumerate(rows):
            f.write('\t'.join(str(x) for x in (i,) + tuple(r)) + '\n')
    ks = [r[0] for r in rows]
    inv = sum(1 for i in range(len(ks) - 1) if ks[i] > ks[i + 1])
    print(f'{name}: {len(rows)} entries, {inv} adjacent inversions, support hist '
          f'{sorted(collections.Counter(r[4] for r in rows).items())}', file=sys.stderr)


SHERIDAN_SCANS = [
    ('s1789a', ['11925164bsb']),
    ('s1789b', ['completedictiona00sher']),
    ('s1790a', ['acompletedictio00shergoog', 'acompletedictio01shergoog']),
    ('s1790b', ['10582311bsb', '10582312bsb']),
    ('s1780a', ['generaldictionar00sher']),
    ('s1780b', ['generaldictionar01sher', 'generaldictionar02sher']),
    ('s1797b', ['acompletedictio00unkngoog']),
]
JOHNSON_SCANS = [
    ('j1756a', ['dictionaryofengl01john', 'dictionaryofengl02john']),
    ('j1768', ['adictionaryengl00johngoog']),
    ('j1756b2', ['10582164bsb']),
    ('j1766v2', ['adictionaryengl03johngoog']),
]


def valid_keys():
    def go():
        c = collections.Counter()
        for name, ids in SHERIDAN_SCANS + JOHNSON_SCANS:
            for k in set(e[0] for e in scan_seq(ids)):
                c[k] += 1
        for k in set(e[0] for e in sheridan1797_coords()):
            c[k] += 1
        return {k for k, n in c.items() if n >= 2}
    return cached('valid_keys', go)


def build_sheridan(which='family', order='print'):
    srcs = [(n, scan_seq(ids)) for n, ids in SHERIDAN_SCANS]
    bb = ('s1797a', sheridan1797_coords())
    if order == 'sorted':
        bb = ('s1797a', sorted(bb[1], key=lambda e: e[0]))
    M = build(srcs, backbone=bb)
    return M, ['s1797a'] + [n for n, _ in srcs]


def build_johnson():
    srcs = [(n, scan_seq(ids)) for n, ids in JOHNSON_SCANS]
    M = build(srcs)
    return M, [n for n, _ in srcs]


def edition_lists(M, names, V):
    """Per-edition lists: the family list minus entries that an edition demonstrably lacks (no scan of the edition
    yields the headword and the headword does not occur as an upper-case token anywhere in its raw text)."""
    eds = {'e1780': ['s1780a', 's1780b'], 'e1789': ['s1789a', 's1789b'], 'e1790': ['s1790a', 's1790b'], 'e1797': ['s1797a', 's1797b']}
    ids = dict(SHERIDAN_SCANS)
    ids['s1797a'] = ['completedictiona01sheriala', 'completedictiona02sheriala']
    fam = finalize(M, names, V)
    out = {}
    for ed, srcs in eds.items():
        toks = set()
        for sname in srcs:
            for sid in ids[sname]:
                toks |= cached('caps_' + sid, lambda sid=sid: D.caps_tokens(sid))
        if ed == 'e1797':
            # vol. 1 has only one scan in the caps-token set; fine
            pass
        rows = []
        for r in fam:
            sup = set(r[5].split(','))
            if sup & set(srcs) or r[0] in toks:
                rows.append(r)
        out[ed] = rows
    return out


def entick1784():
    rows = []
    cur = None
    for line in open(ROOT + '/key/entick1784_key.tsv', encoding='utf8'):
        if line.startswith('#'):
            continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 4:
            continue
        raw = p[3]
        m = re.match(r"\s*[^A-Za-zÀ-ÿ]{0,2}([A-Za-zÀ-ÿſ'\-]+)", raw) or re.match(r'()', raw)
        k = D.key(m.group(1)) or 'zzz'
        rows.append((k, m.group(1), False, 1 + raw.count('¶'), f'{p[0]}.{p[1]}.{p[2]}'))
    return [(e[0], e[1], 0, float(e[3]), 1, 'entick1784key:' + e[4]) for e in rows]


def single(ids, mode, tag):
    seq = scan_seq(ids, mode)
    med = statistics.median([e[3] for e in seq]) or 1
    return [(e[0], re.sub(r'\s+', ' ', e[1]), int(e[2]), round(e[3] / med, 3), 1, tag) for e in seq]


if __name__ == '__main__':
    todo = sys.argv[1:] or ['sheridan', 'sheridan_sorted', 'johnson8vo', 'singles', 'controls']
    V = valid_keys()
    if 'sheridan' in todo:
        M, names = build_sheridan()
        pickle.dump((M, names), open(CACHE + '/M_sheridan.pkl', 'wb'))
        write('sheridan', finalize(M, names, V))
        write('sheridan_pre97', finalize(M, names, V, exclude_only={'s1797a', 's1797b'}))
        for ed, rows in edition_lists(M, names, V).items():
            write('sheridan_' + ed, rows)
    if 'singles' in todo:
        write('sheridan_single1780', single(['generaldictionar00sher'], 'caps', 's1780a'))
        write('sheridan_single1789', single(['11925164bsb'], 'caps', 's1789a'))
        write('johnson_single1756', single(['dictionaryofengl01john', 'dictionaryofengl02john'], 'caps', 'j1756a'))
    if 'controls' in todo:
        write('entick1784', entick1784())
        write('walker1791', single(['acriticalpronou00conggoog'], 'first', 'walker1791'))
        write('perry1788', single(['10797901bsb'], 'spell', 'perry1788'))
        write('jones1798', single(['bim_eighteenth-century_sheridan-improved-a-gen_jones-stephen_1798'], 'caps', 'jones1798'))
        write('kenrick1773', single(['bim_eighteenth-century_a-new-dictionary-of-the-_kenrick-w-william_1773'], 'caps', 'kenrick1773'))
    if 'sheridan_sorted' in todo:
        M, names = build_sheridan(order='sorted')
        write('sheridan_sorted', finalize(M, names, V))
    if 'johnson8vo' in todo:
        M, names = build_johnson()
        pickle.dump((M, names), open(CACHE + '/M_johnson.pkl', 'wb'))
        write('johnson8vo', finalize(M, names, V))
