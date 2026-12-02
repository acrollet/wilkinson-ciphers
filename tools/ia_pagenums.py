"""Fetch IA <id>_page_numbers.json for ids (from scans/quicktest2.tsv or args) and summarise printed pagination:
overall confidence, max printed page number, count of numbered leaves. Output appended to scans/pagenums.tsv"""
import sys, os, json, subprocess, re
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))) + '/scans'
ids = sys.argv[1:] or [l.split('\t')[0] for l in open(ROOT + '/quicktest2.tsv')]
out = ROOT + '/pagenums.tsv'
done = {l.split('\t')[0] for l in open(out)} if os.path.exists(out) else set()
for i in ids:
    if i in done:
        continue
    d = f'{ROOT}/{i}'
    os.makedirs(d, exist_ok=True)
    f = d + '/page_numbers.json'
    if not os.path.exists(f):
        subprocess.run(['curl', '-sL', '--fail', '--max-time', '120', '-o', f,
                        f'https://archive.org/download/{i}/{i}_page_numbers.json'])
    try:
        j = json.load(open(f))
        nums = [(p['leafNum'], int(p['pageNumber'])) for p in j['pages'] if re.fullmatch(r'\d+', str(p.get('pageNumber') or ''))]
        mx = max((n for _, n in nums), default=0)
        line = f"{i}\tconf={j.get('confidence')}\tleaves={len(j['pages'])}\tnumbered={len(nums)}\tmaxpage={mx}"
    except Exception as e:
        line = f'{i}\tNOFILE'
    open(out, 'a').write(line + '\n')
    print(line, flush=True)
