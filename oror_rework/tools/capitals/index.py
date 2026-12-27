"""The 761 entries of docs/three_capitals_v2_4_761.md as a table: index.py [prefix] [width] prints them, index.py json writes docs/three_capitals_index.json (id, must, name, where, text)."""
import json
import re
import sys
from pathlib import Path

DOC = Path(__file__).resolve().parents[2] / 'docs' / 'three_capitals_v2_4_761.md'
HEAD = re.compile(r'^### ([A-Z]+-[A-Z]+\d+)[｜|]([^｜|\n]*)(?:[｜|](.*))?$')


def entries():
    out, cur, part = [], None, ''
    for line in DOC.read_text('utf-8').split('\n'):
        m = HEAD.match(line)
        if m:
            cur = {'id': m[1], 'must': m[2].strip() if m[3] else '', 'name': (m[3] or m[2]).strip(), 'part': part, 'text': ''}
            out.append(cur)
        elif line.startswith('## ') or line.startswith('# '):
            part, cur = line.lstrip('# ').strip(), None
        elif cur is not None and line.strip():
            cur['text'] += ('' if not cur['text'] else ' ') + line.strip()
    return out


if __name__ == '__main__':
    all_ = entries()
    if sys.argv[1:2] == ['json']:
        (DOC.parent / 'three_capitals_index.json').write_text(json.dumps(all_, ensure_ascii=False, indent=0), 'utf-8')
        print(len(all_), 'entries')
    else:
        pre, wide = (sys.argv[1:] + ['', ''])[:2]
        for e in all_:
            if e['id'].startswith(pre):
                print(e['id'], e['must'], e['name'], '：', e['text'][:int(wide or 10000)])
