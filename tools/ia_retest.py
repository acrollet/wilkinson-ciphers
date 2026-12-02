"""Re-run ia_quicktest.test (current algorithm) on every item already logged in scans/quicktest.tsv,
writing scans/quicktest2.tsv (skips ones already there)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ia_quicktest as q
src = q.SCANS + '/quicktest.tsv'
dst = q.SCANS + '/quicktest2.tsv'
done = {l.split('\t')[0] for l in open(dst)} if os.path.exists(dst) else set()
for l in open(src):
    i = l.split('\t')[0]
    if i in done:
        continue
    done.add(i)
    try:
        line = q.test(i)
    except Exception as e:
        line = f'{i}\tERROR {e!r}'
    open(dst, 'a').write(line + '\n')
