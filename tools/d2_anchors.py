"""Build the D2 anchor list (page, col, entry, word) with provenance.
Sources:
  eval   = token alignment of vendor/wilkinson/data/eval ciphertext/plaintext (LOC 3044-3045, real plaintext)
  wb     = vendor/wilkinson/wordbanks/wordbank (Chu et al. 2020 guesses for LOC 1652, 1633, 2916, 2877)
  clean2 = vendor/wilkinson/wordbanks/wordbank.clean2 (their cleaned/lemmatised revision)
Writes work/d2/anchors_raw.tsv (every (code, word) observation) -- no dictionary is consulted here.
"""
import re, sys, collections
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
V = ROOT + '/vendor/wilkinson/'
CODE = re.compile(r'^0*(\d+)\.\[(\d+)\]([-=])(.*)$')


def eval_pairs():
    C = [l.split() for l in open(V + 'data/eval/ciphertext.txt').read().strip().split('\n')]
    P = [l.split() for l in open(V + 'data/eval/plaintext.txt').read().strip().split('\n')]
    out = []
    for n, (c, p) in enumerate(zip(C, P)):
        toks = []
        for t in c:
            if t.startswith('+') and toks:
                toks[-1] += t
            else:
                toks.append(t)
        # "always" = [170]^ [1167]^+s
        fixed = []
        i = 0
        while i < len(toks):
            if toks[i] == '[170]^' and i + 1 < len(toks) and toks[i + 1].startswith('[1167]^'):
                fixed.append('[170]^' + toks[i + 1]); i += 2
            else:
                fixed.append(toks[i]); i += 1
        assert len(fixed) == len(p), (n, fixed, p)
        for k, (t, w) in enumerate(zip(fixed, p)):
            out.append((n + 1, k + 1, t, w))
    return out


def main():
    rows = []   # page, col, entry, suffix, word, source, loc, note
    for line, k, t, w in eval_pairs():
        m = CODE.match(t)
        if not m:
            continue
        page, entry, col, suf = int(m.group(1)), int(m.group(2)), 1 if m.group(3) == '-' else 2, m.group(4)
        note = 'plaintext unreadable' if '?' in w else ''
        rows.append((page, col, entry, suf, w, 'eval', '3044-45', f'line{line}.{k}', note))
    for fn, src in (('wordbanks/wordbank', 'wb'), ('wordbanks/wordbank.clean2', 'clean2')):
        for line in open(V + fn, encoding='utf8'):
            raw = line.rstrip('\n')
            commented = raw.lstrip().startswith('#')
            body = raw.lstrip('#\t ').strip()
            parts = body.split('\t')
            if len(parts) < 3:
                continue
            m = re.match(r'^0*(\d+)\.\[?([\d?]+)\]?([-=^])$', parts[0].strip())
            if not m or parts[1].strip() == '2880':
                continue
            if m.group(3) == '^' or '?' in m.group(2):
                continue
            page, entry, col = int(m.group(1)), int(m.group(2)), 1 if m.group(3) == '-' else 2
            w = parts[2].strip()
            note = []
            if commented: note.append('commented out in clean2')
            if '?' in w: note.append('bank marks uncertain')
            if w.startswith('???') or not w: note.append('no reading')
            rows.append((page, col, entry, '', w, src, parts[1].strip(), '', '; '.join(note)))
    with open(ROOT + '/work/d2/anchors_raw.tsv', 'w') as f:
        f.write('page\tcol\tentry\tsuffix\tword\tsource\tloc\twhere\tnote\n')
        for r in sorted(rows):
            f.write('\t'.join(str(x) for x in r) + '\n')
    print(len(rows), 'observations')


# ---------------------------------------------------------------------------------------------------------
# Stage 2: cleaned anchor list work/d2/anchors.tsv.  All rules are dictionary-independent.
W_LOCS = {'1652', '1633', '2877'}      # letters whose page numbers run one lower than LOC 3044-47 / 2916
CONFLICT = {   # (G page, col, entry, word-prefix) -> reason
    (294, 2, 20, 'garrison'): 'same code is "friend" elsewhere in the same letter',
    (182, 2, 9, 'depend'): 'same word is 189.[9]= in LOC 2916 and "dependence" is 189.[14]=: 182 is a misread 189',
    (555, 1, 12, 'reason'): 'same word is 555.[19]- twice in the same letter: [12] is a misread [19]',
    (91, 2, 26, 'can'): 'same word is 91.[26]- four times: column mark slip',
    (626, 1, 11, 'sorry'): '"sorry" is also 629.[16]-; one of the two plaintext words must be another word',
    (629, 1, 16, 'sorry'): '"sorry" is also 626.[11]-; one of the two plaintext words must be another word',
    (161, 2, 20, 'countr'): '"countries" is both 161.[20]= and 162.[1]-',
    (162, 1, 1, 'countr'): '"countries" is both 161.[20]= and 162.[1]-',
    (62, 1, 30, 'before'): '"before" at entry 30 and "beginning" at entry 17 of the same column contradict alphabetical order',
    (62, 1, 17, 'beginning'): '"before" at entry 30 and "beginning" at entry 17 of the same column contradict alphabetical order',
    (269, 1, 29, 'favor'): '"favorable" is entry 1 of the same column; "favor" cannot follow it at entry 29',
    (371, 1, 21, 'independence'): '"indeed" is 371.[20]- ; "independence" cannot be the next entry (the unsolved transcript reads 391.[21]-)',
    (516, 2, 11, 'political'): 'bank assigns 515.[11]= to LOC 1652, but 515.[11]= is the 3044-45 (G) code; W numbering would be 514',
}


def stage2():
    import csv, bisect
    sys.path.insert(0, ROOT + '/tools')
    from d2_seq import key
    from d2_model import lemma_levels
    raw = list(csv.DictReader(open(ROOT + '/work/d2/anchors_raw.tsv', encoding='utf8'), delimiter='\t'))
    have_clean2 = {(r['page'], r['col'], r['entry'], r['loc']) for r in raw if r['source'] == 'clean2'}
    obs = collections.OrderedDict()
    for r in raw:
        page, col, entry = int(r['page']), int(r['col']), int(r['entry'])
        src, loc, w, note = r['source'], r['loc'], r['word'], r['note']
        if src == 'wb' and (r['page'], r['col'], r['entry'], loc) in have_clean2:
            continue                                     # superseded by the cleaned bank
        numbering = 'W' if loc in W_LOCS else 'G'
        gpage = page + 1 if numbering == 'W' else page
        cls = 'clean'; why = []
        if 'no reading' in note or w.strip('?') == '':
            cls = 'unread'
        elif '?' in w or 'uncertain' in note or 'commented' in note:
            cls = 'doubtful'; why.append(note or 'uncertain')
        if src == 'wb' and cls == 'clean':
            cls = 'doubtful'; why.append('only in the uncleaned bank')
        if entry > 34 or gpage > 767:
            cls = 'doubtful'; why.append('impossible page/entry number')
        w2 = w.strip('?').strip()
        for (p, c, e, pre), reason in CONFLICT.items():
            if (gpage, col, entry) == (p, c, e) and w2.lower().startswith(pre) and cls == 'clean':
                if pre == 'political' and numbering != 'W':
                    continue
                cls = 'conflict'; why.append(reason)
        k = (gpage, col, entry, w2.lower(), r['suffix'])
        o = obs.setdefault(k, dict(page=gpage, col=col, entry=entry, word=w2.lower(), suffix=r['suffix'], cls=cls, why=why,
                                   prov=[], numbering=set()))
        o['prov'].append(f"{src}:{loc}" + (f":{r['where']}" if r['where'] else ''))
        o['numbering'].add(numbering)
        rank = ['clean', 'conflict', 'doubtful', 'unread']
        if rank.index(cls) < rank.index(o['cls']):
            o['cls'] = cls; o['why'] = why
    A = list(obs.values())
    # merge inflected duplicates of the same code (depends/depend, orders/order ...) : keep the first clean one
    seen = {}
    out = []
    for a in sorted(A, key=lambda a: (a['page'], a['col'], a['entry'], a['cls'] != 'clean')):
        L1, L2 = lemma_levels(a['word'], a['suffix'])
        a['lemmas'] = set(L1 + L2)
        kk = (a['page'], a['col'], a['entry'])
        dup = None
        for b in seen.get(kk, []):
            if b['cls'] == a['cls'] and (b['lemmas'] & a['lemmas']):
                dup = b; break
        if dup:
            dup['prov'] += a['prov']; dup['numbering'] |= a['numbering']
            continue
        seen.setdefault(kk, []).append(a); out.append(a)
    # alphabetical monotonicity among clean anchors (longest non-decreasing subsequence of lemma keys by position)
    C = [a for a in out if a['cls'] == 'clean']
    C.sort(key=lambda a: (a['page'], a['col'], a['entry']))
    ks = []
    for a in C:
        L1, L2 = lemma_levels(a['word'], a['suffix'])
        ks.append((L1 + L2)[0][:5])
    tails, tidx, prev = [], [], [-1] * len(ks)
    for i, k in enumerate(ks):
        j = bisect.bisect_right(tails, k)
        if j == len(tails):
            tails.append(k); tidx.append(i)
        else:
            tails[j] = k; tidx[j] = i
        prev[i] = tidx[j - 1] if j > 0 else -1
    keep = set(); i = tidx[-1]
    while i >= 0:
        keep.add(i); i = prev[i]
    for i, a in enumerate(C):
        if i not in keep:
            a['cls'] = 'nonmono'; a['why'].append('word out of alphabetical order relative to the other anchors')
    with open(ROOT + '/work/d2/anchors.tsv', 'w') as f:
        f.write('page\tcol\tentry\tword\tsuffix\tclass\tnumbering\tprovenance\tnote\n')
        for a in sorted(out, key=lambda a: (a['page'], a['col'], a['entry'])):
            f.write(f"{a['page']}\t{a['col']}\t{a['entry']}\t{a['word']}\t{a['suffix']}\t{a['cls']}\t{'+'.join(sorted(a['numbering']))}\t"
                    f"{' | '.join(a['prov'])}\t{'; '.join(a['why'])}\n")
    c = collections.Counter(a['cls'] for a in out)
    print('anchors.tsv:', dict(c))
    for a in out:
        if a['cls'] in ('nonmono', 'conflict'):
            print('  ', a['cls'], a['page'], a['col'], a['entry'], a['word'], a['why'])


if __name__ == '__main__':
    main()
    stage2()
