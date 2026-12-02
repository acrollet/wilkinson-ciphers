"""Build data/d1_verification.tsv: every confident LOC 2880 wordbank pair against the Entick 1784 key.
Automatic evidence: the two independent row models (A = Vision text boxes, B = ink-projection lines).
Manual evidence overrides: data/d1_manual_checks.tsv."""
import json, re, sys, os, difflib, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from edition_test import lemmas
from decode import get, head, norm
A = json.load(open(ROOT + '/scans/gb_1784/modelA.json')); B = json.load(open(ROOT + '/scans/gb_1784/modelB.json'))
manual = {}
for l in open(ROOT + '/data/d1_manual_checks.tsv', encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    code, finding, read, ev = l.rstrip('\n').split('\t'); manual[code] = (finding, read, ev)
def sim(t, w):
    h = norm(head(t))
    return max(difflib.SequenceMatcher(None, h, l.replace('f', 's')).ratio() for l in lemmas(w)) if h else 0
rows = []; seen = collections.OrderedDict()
for line in open(ROOT + '/vendor/wilkinson/wordbanks/wordbank', encoding='utf8'):
    m = re.match(r'(\d+)\.?\[?(\d+)\]?([-=])\t2880\t(.*)', line.strip())
    if not m or '?' in m.group(4) or not m.group(4).strip(): continue
    page, row, col, word = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4).strip()
    seen.setdefault((page, row, col), []).append(word)
cnt = collections.Counter()
out = open(ROOT + '/data/d1_verification.tsv', 'w', encoding='utf8')
out.write('code\twordbank_word(s)\tfinding\tevidence\theadword_read\tkey_text_model_B\tkey_text_model_A\n')
for (page, row, col), words in sorted(seen.items()):
    code = f'{page}.[{row}]{col}'; c = 1 if col == '-' else 2
    tb, ta = get(B, page, c, row), get(A, page, c, row)
    if code in manual:
        finding, read, ev = manual[code]
    else:
        okb = any(sim(tb, re.sub(r'[^a-z]', '', w.lower())) >= 0.72 for w in words)
        oka = any(sim(ta, re.sub(r'[^a-z]', '', w.lower())) >= 0.72 for w in words)
        if okb and oka: finding, read, ev = 'exact', head(tb), 'ocr-both-models'
        else: finding, read, ev = 'UNRESOLVED', '', 'needs manual check'
    cnt[finding] += 1
    out.write('\t'.join([code, ' / '.join(words), finding, ev, read, tb[:60], ta[:60]]) + '\n')
out.close()
print(len(seen), 'distinct codes from', sum(len(v) for v in seen.values()), 'wordbank lines:', dict(cnt))
