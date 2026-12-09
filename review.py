#!/usr/bin/env python3
import json, pathlib
raw = json.loads((pathlib.Path(__file__).parent / 'raw.json').read_text())
for k, r in raw.items():
    s = r.get('steam')
    lin = s and s['platforms'].get('linux')
    print(f"\n## {k} {r['name']} | steam={'?' if s is None else ('LINUX' if lin else '-')} dev={s and s['dev']}")
    for i, c in enumerate(r.get('ios_cand', [])):
        print(f"  i{i} {c['id']} {c['name']} | {c['seller']} | ipad={c['ipad']} {c['released']}")
    for i, c in enumerate(r.get('play_cand', [])):
        if c['ok']: print(f"  p{i} {c['id']} {c['title']} | {c['dev']}")
