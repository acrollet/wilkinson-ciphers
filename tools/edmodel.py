"""Build a (page, col, row) -> text model of a two-column dictionary from IA djvu.xml OCR."""
import sys, re, os, collections, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import djvu_pages

def norm(t):
    t = t.replace('ſ', 's').replace('ﬅ', 'st').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    t = unicodedata.normalize('NFKD', t)
    return re.sub(r'[^a-z]', '', t.lower())

def leaf_columns(leaf):
    """Return (header_lines, col1_rows, col2_rows); rows are (ycenter, text) sorted by y."""
    W, H = leaf['width'], leaf['height']
    lines = [l for l in leaf['lines'] if (l[2] - l[0]) > 0.02 * W]
    if not lines:
        return [], [], []
    # body lines: reasonably wide
    body = [l for l in lines if (l[2] - l[0]) > 0.18 * W]
    if len(body) < 10:
        return lines, [], []
    # find two dominant left edges (column starts)
    xs = sorted(l[0] for l in body)
    # histogram of x0 with bin W/60
    b = W / 60.0
    hist = collections.Counter(int(x / b) for x in xs)
    # merge adjacent bins
    peaks = []
    for k, c in hist.items():
        tot = c + hist.get(k + 1, 0)
        peaks.append((tot, k))
    peaks.sort(reverse=True)
    p1 = peaks[0][1]
    p2 = None
    for tot, k in peaks[1:]:
        if abs(k - p1) > 12:  # at least 20% page width apart
            p2 = k
            break
    if p2 is None:
        return lines, [], []
    c1x, c2x = sorted([(p1 + 0.5) * b, (p2 + 0.5) * b])
    colw = c2x - c1x
    def col_of(l):
        x = l[0]
        if c1x - 0.12 * colw <= x < c1x + 0.75 * colw:
            return 1
        if c2x - 0.12 * colw <= x < c2x + 0.75 * colw:
            return 2
        return 0
    cols = {1: [], 2: []}
    for l in lines:
        c = col_of(l)
        if c and (l[2] - l[0]) > 0.1 * W:
            cols[c].append(((l[1] + l[3]) / 2.0, l[3] - l[1], l[4]))
    for c in cols:
        cols[c].sort()
    # header = lines above first body lines with short text
    ys = [r[0] for c in cols for r in cols[c]]
    if not ys:
        return lines, [], []
    top = min(ys)
    header = [l for l in lines if (l[1] + l[3]) / 2.0 <= top + 0.012 * H or ((l[1]+l[3])/2.0 < top + 0.05*H and len(norm(l[4])) <= 4)]
    return header, cols[1], cols[2]

def assign_rows(rows):
    """rows: sorted (y, h, text). Returns list of (rowno, text), using line pitch to tolerate missed lines.
    The first row may be the running head (e.g. 'L I A'); caller strips."""
    if len(rows) < 5:
        return []
    ys = [r[0] for r in rows]
    gaps = [b - a for a, b in zip(ys, ys[1:]) if b - a > 0]
    if not gaps:
        return []
    pitch = statistics.median(gaps)
    out = []
    n = 1
    prev = ys[0]
    out.append((1, rows[0][2]))
    for y, h, t in rows[1:]:
        step = (y - prev) / pitch
        k = max(0, round(step))
        if k == 0 and step > 0.45:
            k = 1
        n += k
        prev = y
        out.append((n, t))
    return out

def is_running_head(text):
    n = re.sub(r'[^A-Za-z]', '', text)
    return len(n) <= 5 and (n.isupper() or len(n) <= 3)

class Edition:
    def __init__(self, path):
        self.leaves = djvu_pages.load(path)
        self.model = {}   # leaf -> {1: [(row, text)], 2: [...]}
        self.rawpage = {}
        for i, leaf in enumerate(self.leaves):
            header, c1, c2 = leaf_columns(leaf)
            cols = {}
            for c, rows in ((1, c1), (2, c2)):
                rows = [r for r in rows]
                # drop running head row(s)
                while rows and is_running_head(rows[0][2]):
                    rows = rows[1:]
                cols[c] = assign_rows(rows)
            self.model[i] = cols
            nums = []
            for l in header:
                for m in re.finditer(r'(?<!\d)(\d{1,3})(?!\d)', l[4]):
                    nums.append(int(m.group(1)))
            self.rawpage[i] = nums
        self._smooth_pages()

    def _smooth_pages(self):
        # offset = leaf - page; assume locally constant. Vote within window.
        n = len(self.leaves)
        votes = {i: [i - p for p in self.rawpage[i] if 0 < p <= i + 5] for i in range(n)}
        self.page_of = {}
        for i in range(n):
            c = collections.Counter()
            for j in range(max(0, i - 6), min(n, i + 7)):
                for v in votes[j]:
                    c[v] += 1
            if c:
                off, cnt = c.most_common(1)[0]
                if cnt >= 3:
                    self.page_of[i] = i - off
        self.leaf_of = collections.defaultdict(list)
        for i, p in self.page_of.items():
            self.leaf_of[p].append(i)

    def lookup(self, page, col, row, slack=0):
        res = []
        for i in self.leaf_of.get(page, []):
            for r, t in self.model[i][col]:
                if abs(r - row) <= slack:
                    res.append((i, r, t))
        return res

    def find(self, lemma_set):
        """find headword occurrences: returns list of (page, leaf, col, row, text)"""
        out = []
        for i, cols in self.model.items():
            for c in (1, 2):
                for r, t in cols[c]:
                    toks = re.split(r'[ ,]+', t.strip())
                    if toks and norm(toks[0]) in lemma_set:
                        out.append((self.page_of.get(i), i, c, r, t))
        return out

if __name__ == '__main__':
    ed = Edition(sys.argv[1])
    for a in sys.argv[2:]:
        i = int(a)
        print('leaf', i, 'page', ed.page_of.get(i), 'raw', ed.rawpage[i])
        for c in (1, 2):
            print(' col', c)
            for r, t in ed.model[i][c]:
                print(f'   {r:3d} {t[:70]}')
