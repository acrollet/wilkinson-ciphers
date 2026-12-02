"""Parse an Internet Archive *_djvu.xml OCR file into leaves -> lines with coordinates.
Usage as module: leaves = load(path) -> list of dict(width,height,lines=[(x0,y0,x1,y1,text)])"""
import re, sys, html, pickle, os

def load(path):
    cache = path + '.pkl'
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(path):
        return pickle.load(open(cache, 'rb'))
    s = open(path, encoding='utf8', errors='replace').read()
    leaves = []
    for pg in s.split('<OBJECT ')[1:]:
        m = re.search(r'width="(\d+)" height="(\d+)"', pg)
        w, h = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        lines = []
        for l in re.findall(r'<LINE>(.*?)</LINE>', pg, flags=re.S):
            ws = re.findall(r'<WORD coords="([\d,]+)"[^>]*>(.*?)</WORD>', l)
            if not ws:
                continue
            xs0, ys0, xs1, ys1 = [], [], [], []
            for c, _ in ws:
                a = [int(v) for v in c.split(',')[:4]]
                # djvu coords: left,bottom,right,top
                xs0.append(a[0]); ys1.append(a[1]); xs1.append(a[2]); ys0.append(a[3])
            text = html.unescape(' '.join(t for _, t in ws))
            lines.append((min(xs0), min(ys0), max(xs1), max(ys1), text))
        leaves.append(dict(width=w, height=h, lines=lines))
    pickle.dump(leaves, open(cache, 'wb'))
    return leaves

if __name__ == '__main__':
    leaves = load(sys.argv[1])
    for i in sys.argv[2:]:
        i = int(i)
        L = leaves[i]
        print('=== leaf', i, L['width'], L['height'])
        for x0, y0, x1, y1, t in sorted(L['lines'], key=lambda r: (r[0] > L['width'] * 0.42, r[1])):
            print(f'{x0:5d} {y0:5d} | {t}')
