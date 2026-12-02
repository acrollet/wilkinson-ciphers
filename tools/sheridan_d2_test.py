"""Test D2 codes against the Sheridan headword sequence (scans/sheridan1797_entries.tsv).
For each D2 (page,row,col,word): idx = position of headword in Sheridan's sequence; E = idx - row = number of
entries before that column.  If D2 is an edition of Sheridan, E rises smoothly with column number
c = 2*(page-1)+col, with slope = entries per column, and anchors sharing a column give equal E."""
import sys, os, re, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edition_test import norm
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
seq = [l.rstrip('\n').split('\t') for l in open(ROOT + '/scans/sheridan1797_entries.tsv')]
pos = collections.defaultdict(list)
for n, vol, leaf, col, hw, txt in seq:
    pos[hw.replace('j', 'i').replace('v', 'u')].append(int(n))
SPELL = {'favor': 'favour', 'dollars': 'dollar', 'depends': 'depend', 'encouraged': 'encourage', 'engaged': 'engage',
         'exertions': 'exertion', 'orders': 'order', 'papers': 'paper', 'recommends': 'recommend', 'transacted': 'transact',
         'enclosed': 'enclose', 'bears': 'bear', 'concerns': 'concern', 'interesting': 'interest', 'strongly': 'strongly',
         'written': 'written', 'uninformed': 'uninformed', 'honor': 'honour'}
rows = []
for line in open(ROOT + '/vendor/wilkinson/wordbanks/wordbank', encoding='utf8'):
    m = re.match(r'(\d+)\.?\[?(\d+)\]?([-=])\t(\d+)\t(.*)', line.strip())
    if not m or m.group(4) == '2880':
        continue
    page, row, col, word = int(m.group(1)), int(m.group(2)), 1 if m.group(3) == '-' else 2, m.group(5).strip()
    w = norm(word)
    if not w:
        continue
    w = SPELL.get(w, w)
    rows.append((page, col, row, word, w))
rows = sorted(set(rows))
total = len(seq)
print(f'Sheridan entries detected: {total}; D2 columns 1532 -> {total/1532:.1f} entries/col expected')
print(' page c r  word                 idx(s)->chosen   E=idx-row   E/col   dev_from_fit')
pts = []
for page, col, row, word, w in rows:
    c = 2 * (page - 1) + col
    k = w.replace('j', 'i').replace('v', 'u')
    cand = pos.get(k, [])
    exp = (c - 1) * total / 1532.0 + row
    if not cand:
        print(f'{page:4d} {col} {row:2d}  {word:20s} (not in Sheridan seq)   expected idx~{exp:.0f}')
        continue
    best = min(cand, key=lambda n: abs(n - exp))
    pts.append((c, best - row, page, col, row, word, len(cand)))
# robust line fit through unqualified words
good = [p for p in pts if '?' not in p[5]]
xs = [p[0] for p in good]; ys = [p[1] for p in good]
sl = statistics.median([(y2 - y1) / (x2 - x1) for i, (x1, y1) in enumerate(zip(xs, ys)) for x2, y2 in list(zip(xs, ys))[i + 1:] if x2 - x1 > 100])
ic = statistics.median([y - sl * x for x, y in zip(xs, ys)])
print(f'fit: entries before column c = {ic:.0f} + {sl:.2f}*c')
for c, E, page, col, row, word, nc in pts:
    print(f'{page:4d} {col} {row:2d}  {word:20s} E={E:6d}  c={c:4d}  dev={E - (ic + sl * c):7.1f} entries ({(E - (ic + sl * c)) / sl:5.1f} cols)  ncand={nc}')
