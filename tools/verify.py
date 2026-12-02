import sys, json, re, os, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edition_test import read_bank, lemmas, norm
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))

def head(text):
    t = text.split(' // ')[0]
    h = re.split(r'[,;.( ]', t.strip(), 1)[0]
    return norm(h)

def sim(headword, word):
    best = 0
    for l in lemmas(word):
        for a in (headword, headword.replace('f', 's')):
            for b in (l, l.replace('f', 's')):
                best = max(best, difflib.SequenceMatcher(None, a, b).ratio())
    return best

if __name__ == '__main__':
    model = json.load(open(sys.argv[1]))
    which = sys.argv[2]
    d1, d2 = read_bank()
    bank = d1 if which == 'd1' else d2
    ok = near = bad = 0
    for page, row, col, w in sorted(bank):
        c = '1' if col == '-' else '2'
        pg = model.get(str(page), {}).get(c, {})
        cands = [(dr, pg.get(str(row + dr), '')) for dr in (0, -1, 1, -2, 2)]
        scores = [(sim(head(t), w) if t else 0, dr, t) for dr, t in cands]
        s0 = scores[0][0]
        best = max(scores)
        tag = 'OK ' if s0 >= 0.75 else ('~%+d' % best[1] if best[0] >= 0.75 else 'BAD')
        ok += tag == 'OK '; near += tag.startswith('~'); bad += tag == 'BAD'
        print(f'{tag} {page:3d}.[{row:2d}]{col} {w:15s} | {scores[0][2][:55]!r}' + (f'  best@{best[1]:+d}: {best[2][:40]!r}' if tag != 'OK ' else ''))
    print(f'exact {ok}  off-by-row {near}  mismatch {bad}  total {len(bank)}')
