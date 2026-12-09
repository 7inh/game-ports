#!/usr/bin/env python3
"""Fill cover images in data/ledger.json from Wikipedia page summaries (includes non-free cover art); GitHub card stays as fallback."""
import json, re, time, pathlib, urllib.request, urllib.parse
from games import WIKI
D = pathlib.Path(__file__).parent; IMG = D / 'site' / 'img'
UA = {'User-Agent': 'game-ports-ledger/1.0 (static catalogue builder)'}
def get(u):
    for t in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print('retry', e.code, u[:90]); time.sleep(30)
        except Exception as e: print('retry', e); time.sleep(10)
def title_for(g):
    if g['n'] in WIKI: return WIKI[g['n']]
    if g.get('wiki'): return g['wiki']
    q = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'list': 'search', 'format': 'json', 'srlimit': 1, 'srsearch': g['n'] + ' video game'})
    r = json.loads(get(q) or '{}').get('query', {}).get('search', [])
    return r[0]['title'] if r else None
db = json.loads((D / 'data' / 'ledger.json').read_text())
for g in db['games']:
    if 'wikipedia' in g.get('imgsrc', '') and g['n'] not in WIKI: continue
    t = title_for(g); time.sleep(1)
    if not t: continue
    d = json.loads(get('https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(t.replace(' ', '_'), safe='')) or '{}')
    src = (d.get('thumbnail') or {}).get('source')
    if not src: print('no image', g['n'], '->', t); continue
    b = get(src); time.sleep(1.5)
    if not b: continue
    f = IMG / f"{g['id']}.jpg"; f.write_bytes(b)
    (IMG / f"{g['id']}.png").unlink(missing_ok=True)
    g['img'], g['imgsrc'] = f'img/{f.name}', d['content_urls']['desktop']['page']
    (IMG / f"{g['id']}.src").write_text(g['imgsrc'])
    print('ok', g['n'], '->', d.get('title'))
(D / 'data' / 'ledger.json').write_text(json.dumps(db, ensure_ascii=False, indent=1))
print('wiki images', sum(1 for g in db['games'] if 'wikipedia' in g.get('imgsrc', '')), 'of', len(db['games']))
