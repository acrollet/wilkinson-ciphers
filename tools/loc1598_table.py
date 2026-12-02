"""Build data/loc1598_tokens.tsv: every token of LOC 1598 with what the key gives at the code as transcribed,
the evidence for it, any emendation, and the source of each table word."""
import json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(ROOT + '/scans/gb_1784/modelA.json')); B = json.load(open(ROOT + '/scans/gb_1784/modelB.json'))
def rd(path, n):
    d = {}
    for l in open(ROOT + path, encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        f = l.rstrip('\n').split('\t'); d[f[0]] = f[1:n]
    return d
manual = rd('/data/loc1598_manual.tsv', 6)
tabem = rd('/data/loc1598_table_emendations.tsv', 3)
table = rd('/data/table1096.tsv', 3)
SRC = {'W': "aligned pair in Wheeler's 1797 cipher/plaintext", 'C': 'Chu et al. 1078-table wordbank, number minus 10', 'G': 'guess from alphabetical position and context'}
text = open(ROOT + '/data/loc1598_transcription.txt', encoding='utf8').read()
# the transcription splits one code over a line break: "142" / "[17]--"
text = text.replace('142 \n [17]--', '142.[17]- \n')
tok = re.compile(r'(\d\?\d|\d+)\.\s?\[(\d+)\](?!\^)\s?([-=]?)|\[(\d+|\?\?\?|74\?)\]?0?\^|\.(1208)\b|(?<![\d.\[])(654)(?![\d.\]])')
out = open(ROOT + '/data/loc1598_tokens.tsv', 'w', encoding='utf8')
out.write('line\ttoken_as_transcribed\tkind\tkey_reading_as_transcribed\tevidence\temended_to\treading_if_emended\tevidence_for_emendation\ttable_source\n')
n = 0
for li, line in enumerate([l for l in text.split('\n') if l.strip()], 1):
    pos = 0
    for m in tok.finditer(line):
        lit = line[pos:m.start()].strip(' .')
        if lit: out.write(f'{li}\t{lit}\tclear text\t{lit}\t-\t-\t-\t-\t-\n'); n += 1
        pos = m.end()
        if m.group(1):
            code = f'{m.group(1)}.[{m.group(2)}]{m.group(3)}'
            f = manual.get(code, ['?', 'NOT IN MANUAL FILE', '-', '-', '-'])
            out.write(f'{li}\t{code}\tdictionary\t{f[0]}\t{f[1]}\t{f[2]}\t{f[3]}\t{f[4]}\t-\n')
        else:
            num = m.group(4) or m.group(5) or m.group(6)
            code = f'[{num}]'
            em = tabem.get(code)
            look = (em[0] if em else code).strip('[]')
            g = table.get(look)
            gloss = g[0] if g else '(not attested)'
            src = SRC.get(g[1], g[1]) if g else '-'
            out.write(f'{li}\t{code}\ttable\t{gloss if not em else "(as transcribed: not attested)"}\t-\t{em[0] if em else "-"}\t{gloss if em else "-"}\t{em[1] if em else "-"}\t{src}\n')
        n += 1
    lit = line[pos:].strip(' .')
    if lit: out.write(f'{li}\t{lit}\tclear text\t{lit}\t-\t-\t-\t-\t-\n'); n += 1
out.close(); print(n, 'tokens')
