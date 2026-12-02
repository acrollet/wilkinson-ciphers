"""Estimate entries per column (non-indented lines) and lines per column for sample leaves.
usage: entry_count.py <djvu.xml> [start end step]"""
import sys, os, statistics, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import djvu_pages

def columns(leaf):
    W = leaf['width']
    lines = [l for l in leaf['lines'] if (l[2] - l[0]) > 0.12 * W]
    if len(lines) < 20:
        return []
    b = W / 80.0
    hist = collections.Counter(int(l[0] / b) for l in lines)
    peaks = sorted(((hist[k] + hist.get(k + 1, 0), k) for k in hist), reverse=True)
    p1 = peaks[0][1]
    p2 = next((k for t, k in peaks[1:] if abs(k - p1) > 20), None)
    if p2 is None:
        return []
    out = []
    for p in sorted((p1, p2)):
        x0 = p * b
        col = sorted((l for l in lines if x0 - 2 * b <= l[0] < x0 + 12 * b), key=lambda l: l[1])
        if len(col) < 8:
            continue
        left = statistics.median(sorted(l[0] for l in col)[:max(3, len(col) // 3)])
        ents = [l for l in col if l[0] - left < 0.9 * b]
        out.append((len(col), len(ents)))
    return out

if __name__ == '__main__':
    leaves = djvu_pages.load(sys.argv[1])
    a, z, st = (int(x) for x in sys.argv[2:5]) if len(sys.argv) > 4 else (60, len(leaves) - 30, 23)
    L, E = [], []
    for i in range(a, z, st):
        for nl, ne in columns(leaves[i]):
            L.append(nl); E.append(ne)
    print(os.path.basename(os.path.dirname(sys.argv[1]))[-45:], 'cols sampled', len(L),
          'lines/col median', statistics.median(L), 'max', max(L),
          '| entries/col median', statistics.median(E), 'p90', sorted(E)[int(len(E) * 0.9)], 'max', max(E))
