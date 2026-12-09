#!/usr/bin/env python3
"""raw.json + picks.json -> index.html. picks: {steamid: {"i": trackId|null, "a": "pkg"|null, "note": str}}"""
import json, pathlib, re, datetime
D = pathlib.Path(__file__).parent
raw = json.loads((D / 'raw.json').read_text())
picks = json.loads((D / 'picks.json').read_text())
today = datetime.date.today().strftime('%-d %B %Y')
out = []
for k, r in raw.items():
    p = picks.get(k, {})
    s = r.get('steam')
    g = {'n': r['name']}
    if s:
        g['dev'] = ', '.join((s.get('dev') or [])[:2])
        m = re.search(r'(19|20)\d\d', s.get('release') or '')
        if m: g['y'] = int(m.group(0))
        if s['platforms'].get('linux'):
            g['l'] = {'u': f'https://store.steampowered.com/app/{k}/', 'e': f'Steam app {k}: platforms.linux = true'}
        elif s.get('linux_os_req'):
            os_ = s['linux_os_req'].split(' Processor')[0]
            g['lw'] = {'u': f'https://store.steampowered.com/app/{k}/', 'e': f'Steam still lists Linux OS “{os_}” but platforms.linux = false'}
    if p.get('i'):
        c = next(c for c in r['ios_cand'] if c['id'] == p['i'])
        assert c['ipad'], (r['name'], c)
        g['i'] = {'u': c['url'], 'd': 'App Store', 'e': f"{c['name']} · {c['seller']} · since {c['released']}"}
    if p.get('a'):
        c = next(c for c in r['play_cand'] if c['id'] == p['a'] and c['ok'])
        g['a'] = {'u': f"https://play.google.com/store/apps/details?id={c['id']}", 'd': 'Google Play', 'e': f"{c['title']} · {c['dev'] or c['id']}"}
    if p.get('note'): g['note'] = p['note']
    if any(x in g for x in ('l','lw','a','i')): out.append(g)
n = len(out)
ported = sum(1 for g in out if g.get('l') or g.get('a') or g.get('i'))
lede = (f"{ported} of {n} well-known games checked have at least one official port. "
        "Every stamp below links to the store listing that proves it, checked on " + today + ".")
html = (D / 'template.html').read_text()
html = html.replace('__DATA__', json.dumps(out, ensure_ascii=False).replace('</', '<\\/')).replace('__LEDE__', lede).replace('__DATE__', today).replace('__N__', str(n))
(D / 'index.html').write_text(html)
print(n, ported, sum(1 for g in out if g.get('l')), sum(1 for g in out if g.get('a')), sum(1 for g in out if g.get('i')))
