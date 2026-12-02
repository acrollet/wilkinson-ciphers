import sys, re
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
from decode import A, B, get, head, norm
import difflib
table = {}
for l in open(ROOT + '/data/table1096.tsv'):
    if l.startswith('#') or not l.strip(): continue
    n, w, src = l.rstrip('\n').split('\t'); table[int(n)] = w + ('' if src == 'W' else '°')
def snip(t, n=30):
    t = re.sub(r'^[\s|¡I(\[:;.•]+(?=[A-Z])', '', t)
    return t[:n].strip()
def dw(p, c, r):
    b, a = get(B, p, c, r), get(A, p, c, r)
    agree = b and a and difflib.SequenceMatcher(None, norm(head(a)), norm(head(b))).ratio() > 0.7
    return ('{' + snip(b) + '}') if agree else ('{' + snip(b, 24) + ' ‖A: ' + snip(a, 14) + '}')
tok = re.compile(r'(\d+)\.\s?\[(\d+)\]\s?([-=]?)|\[(\d+)\]\^')
lines = open(sys.argv[1], encoding='utf8').read().split('\n')
lo, hi = int(sys.argv[2]), int(sys.argv[3])
for i, line in enumerate(lines[lo:hi], lo):
    if not line.strip(): continue
    if 'LIBRARY' in line: print('##', line.strip()); continue
    out = []; pos = 0
    for m in tok.finditer(line):
        lit = line[pos:m.start()].strip()
        if lit: out.append('«' + lit + '»')
        pos = m.end()
        if m.group(1):
            p, r = int(m.group(1)), int(m.group(2))
            if m.group(3): out.append(dw(p, 1 if m.group(3) == '-' else 2, r))
            else: out.append('{nocol ' + snip(get(B, p, 1, r), 16) + ' / ' + snip(get(B, p, 2, r), 16) + '}')
        else:
            n = int(m.group(4)); out.append(table.get(n, f'[{n}]'))
    rest = line[pos:].strip()
    if rest: out.append('«' + rest + '»')
    print(f'{i} ' + ' '.join(out))
