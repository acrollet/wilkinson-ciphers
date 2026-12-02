import sys, json, re
model = json.load(open(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))) + '/scans/gb_1784/modelB.json'))
def look(page, col, row, ctx=1):
    pg = model.get(str(page))
    if not pg: return ['<page %s missing>' % page]
    c = pg.get(str(col), {})
    out = []
    for r in range(row - ctx, row + ctx + 1):
        t = c.get(str(r))
        out.append(('>>' if r == row else '  ') + f'{r:2d} ' + (t[:58] if t else '<none>'))
    return out
if __name__ == '__main__':
    text = open(sys.argv[1], encoding='utf8').read() if len(sys.argv) > 1 and not sys.argv[1][0].isdigit() else ' '.join(sys.argv[1:])
    lo = int(sys.argv[2]) if len(sys.argv) > 3 else None
    seen = set()
    for m in re.finditer(r'(\d+)\.\[(\d+)\]\s?([-=])', text):
        key = m.groups()
        if key in seen: continue
        seen.add(key)
        p, r, c = int(m.group(1)), int(m.group(2)), 1 if m.group(3) == '-' else 2
        print(f'{p}.[{r}]{m.group(3)}')
        for l in look(p, c, r): print('     ', l)
