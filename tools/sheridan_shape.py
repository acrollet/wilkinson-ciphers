"""Precise shape test: D2 column number vs Sheridan-1797 cumulative column number for each anchor headword.
If D2 is the same text reset in another format, D2col = k * S1797col + const with small residuals."""
import sys, os, re, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edition_test import norm
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
seq = [l.rstrip('\n').split('\t') for l in open(ROOT + '/scans/sheridan1797_entries.tsv')]
# cumulative column index, and fractional position within column
colkeys = []
for n, vol, leaf, col, hw, txt in seq:
    k = (int(vol), int(leaf), int(col))
    if not colkeys or colkeys[-1] != k:
        colkeys.append(k)
colidx = {k: i for i, k in enumerate(colkeys)}
cnt = collections.Counter((int(v), int(l), int(c)) for _, v, l, c, _, _ in seq)
first = {}
pos = collections.defaultdict(list)
for n, vol, leaf, col, hw, txt in seq:
    k = (int(vol), int(leaf), int(col))
    first.setdefault(k, int(n))
    frac = (int(n) - first[k]) / max(1, cnt[k])
    pos[hw.replace('j', 'i').replace('v', 'u')].append(colidx[k] + frac)
A = """7 1 24 acquisition;15 1 21 after;29 1 29 answer;47 1 21 attachment;65 2 17 better;75 1 29 bosom;113 1 4 cipher;
114 1 20 civility;139 1 8 confidence;152 1 5 correspondence;179 1 25 december;189 2 9 depend;192 2 10 deserve;216 2 14 dollar;
237 1 12 enclose;237 2 7 encourage;239 1 17 engage;251 2 6 every;256 1 3 exertion;259 1 12 express;269 1 29 favour;284 2 6 follow;
286 2 14 for;290 1 5 fortune;293 2 20 friend;305 1 3 gentleman;337 2 25 high;361 1 2 important;375 2 1 information;
399 2 22 just;402 1 24 king;413 2 8 letter;448 1 21 moment;464 1 13 notice;
474 2 5 opportunity;476 1 3 order;483 1 14 packet;486 1 9 paper;500 2 28 permit;510 1 16 plan;515 2 11 political;
536 1 22 property;539 1 11 protection;543 2 15 pursuit;545 2 11 put;556 1 13 receive;557 2 1 recommend;648 2 14 strongly;652 1 18 subject;
672 1 9 tell;678 2 6 this;682 1 22 timely;689 2 3 transact;696 1 15 true;697 1 8 truth;720 1 4 undertaking;724 2 12 uninformed;
743 2 12 use;754 2 24 whose;762 2 11 written;764 1 14 you;764 2 2 yourself"""
pts = []
for a in A.replace('\n', '').split(';'):
    p, c, r, w = a.split()
    d2 = 2 * (int(p) - 1) + int(c) - 1 + (int(r) - 0.5) / 26.0
    k = w.replace('j', 'i').replace('v', 'u')
    if k not in pos:
        continue
    pts.append((d2, pos[k], w, int(p)))
# fit using nearest candidate iteratively
sl, ic = 1532 / len(colkeys), 0.0
for _ in range(4):
    sel = [(x, min(ys, key=lambda y: abs(sl * y + ic - x)), w, p) for x, ys, w, p in pts]
    n = len(sel); mx = sum(s[1] for s in sel) / n; my = sum(s[0] for s in sel) / n
    sl = sum((s[1] - mx) * (s[0] - my) for s in sel) / sum((s[1] - mx) ** 2 for s in sel)
    ic = my - sl * mx
print(f'Sheridan 1797 columns with entries: {len(colkeys)};  fit D2col = {ic:.1f} + {sl:.4f} * S1797col')
res = []
for x, y, w, p in sel:
    r = x - (sl * y + ic)
    res.append(r)
    print(f'  p.{p:3d} {w:15s} D2col={x:7.1f}  S1797col={y:7.1f}  resid={r:6.1f} D2 cols ({r/2:5.1f} pages)')
print('rms residual (D2 pages):', round((sum(r * r for r in res) / len(res)) ** 0.5 / 2, 2), ' max', round(max(abs(r) for r in res) / 2, 1))
