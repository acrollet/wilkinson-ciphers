"""List the headword at every 5/6/8 and 7/9 digit variant of a dictionary code (model B key).
usage: python3 -I tools/variants.py 155.25= 50.5- ...   (page.entry followed by - or =)"""
import sys, json, itertools, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(ROOT + '/scans/gb_1784/modelB.json'))
SWAP = {'5': '568', '6': '658', '8': '856', '7': '79', '9': '97'}
def variants(s):
    return sorted({''.join(t) for t in itertools.product(*[SWAP.get(ch, ch) for ch in s])}, key=int)
for arg in sys.argv[1:]:
    m = re.match(r'(\d+)\.(\d+)([-=])$', arg)
    page, entry, col = m.group(1), m.group(2), '1' if m.group(3) == '-' else '2'
    print(f'# {page}.[{entry}]{m.group(3)}')
    for p in variants(page):
        for e in variants(entry):
            t = B.get(p, {}).get(col, {}).get(e, '')
            print(f'{p}.[{e}]{m.group(3)}\t{t[:70]}')
