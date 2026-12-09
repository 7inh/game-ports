#!/usr/bin/env python3
"""Collect store evidence for each game in games.txt -> raw.json.
Steam is fetched via ssh hwang (Steam is unreachable from this host)."""
import json, re, subprocess, time, urllib.parse, urllib.request, pathlib, sys

D = pathlib.Path(__file__).parent
UA = {'User-Agent': 'Mozilla/5.0 (game-ports-list)'}
games = []
for line in (D / 'games.txt').read_text().splitlines():
    if line.strip():
        a, n = line.split(' ', 1)
        games.append({'steam': a, 'name': n})
out_p = D / 'raw.json'
raw = json.loads(out_p.read_text()) if out_p.exists() else {}

def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 404: return 404, ''
            time.sleep(3)
        except Exception:
            time.sleep(3)
    return 0, ''

def save(): out_p.write_text(json.dumps(raw, ensure_ascii=False, indent=1))

# 1. Steam
for g in games:
    r = raw.setdefault(g['steam'], {'name': g['name']})
    if 'steam' in r: continue
    url = f"https://store.steampowered.com/api/appdetails?appids={g['steam']}&cc=us&l=en"
    txt = subprocess.run(['ssh', 'hwang', f"curl -sS -m 30 '{url}'"], capture_output=True, text=True).stdout
    try:
        d = json.loads(txt)[g['steam']]
    except Exception:
        print('steam fail', g); continue
    if d.get('success'):
        x = d['data']
        r['steam'] = {'name': x.get('name'), 'platforms': x.get('platforms'), 'release': x.get('release_date', {}).get('date'),
                      'dev': x.get('developers'), 'pub': x.get('publishers'),
                      'req_linux': bool(x.get('linux_requirements'))}
    else:
        r['steam'] = None
    print('steam', g['name'], r['steam'] and r['steam']['platforms']); save(); time.sleep(1.2)

# 2. Wikidata ids
vals = ' '.join(f'"{g["steam"]}"' for g in games)
q = f'''SELECT ?s ?g ?play ?ios WHERE {{ VALUES ?s {{ {vals} }} ?g wdt:P1733 ?s.
 OPTIONAL {{?g wdt:P3418 ?play}} OPTIONAL {{?g wdt:P3861 ?ios}} }}'''
st, txt = get('https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(q))
for b in json.loads(txt)['results']['bindings']:
    r = raw[b['s']['value']]
    r['wikidata'] = b['g']['value'].rsplit('/', 1)[1]
    for k in ('play', 'ios'):
        if k in b: r.setdefault('wd_' + k, set() if False else [])
        if k in b and b[k]['value'] not in r['wd_' + k]: r['wd_' + k].append(b[k]['value'])
save()

# 3. App Store: lookup wikidata ids, plus name search candidates
def itunes(results):
    return [{'id': x['trackId'], 'name': x['trackName'], 'seller': x.get('sellerName'), 'url': x['trackViewUrl'].split('?')[0],
             'ipad': any('iPad' in d for d in x.get('supportedDevices', [])), 'released': x.get('releaseDate', '')[:10],
             'price': x.get('formattedPrice'), 'genre': x.get('primaryGenreName')} for x in results if x.get('kind') == 'software']
for k, r in raw.items():
    if 'ios_cand' in r: continue
    c = []
    if r.get('wd_ios'):
        st, txt = get('https://itunes.apple.com/lookup?country=us&id=' + ','.join(r['wd_ios']))
        if st == 200: c += itunes(json.loads(txt)['results'])
    term = re.sub(r'[^\w\s]', ' ', r['name'])
    st, txt = get('https://itunes.apple.com/search?country=us&entity=software&limit=8&term=' + urllib.parse.quote(term))
    if st == 200: c += [x for x in itunes(json.loads(txt)['results']) if x['id'] not in {y['id'] for y in c}]
    r['ios_cand'] = c; save(); time.sleep(3.2)
    print('ios', r['name'], len(c))

# 4. Google Play: wikidata ids + search candidates
def play_page(pid):
    st, html = get(f'https://play.google.com/store/apps/details?id={pid}&hl=en&gl=US')
    if st != 200: return {'id': pid, 'ok': False}
    t = re.search(r'<title[^>]*>([^<]*)', html)
    dev = re.search(r'"author":\{"@type":"Person","name":"([^"]+)"', html) or re.search(r'href="/store/apps/dev(?:eloper)?\?id=[^"]+"[^>]*><span>([^<]+)', html)
    return {'id': pid, 'ok': True, 'title': t and t.group(1).replace(' - Apps on Google Play', ''), 'dev': dev and dev.group(1)}
for k, r in raw.items():
    if 'play_cand' in r: continue
    c = [play_page(p) for p in r.get('wd_play', [])]
    st, html = get('https://play.google.com/store/search?c=apps&hl=en&gl=US&q=' + urllib.parse.quote(r['name']))
    ids = []
    for p in re.findall(r'details\?id=([A-Za-z0-9._]+)', html):
        if p not in ids and p not in r.get('wd_play', []): ids.append(p)
    c += [play_page(p) for p in ids[:4]]
    r['play_cand'] = c; save()
    print('play', r['name'], [(x.get('title'), x.get('dev')) for x in c if x['ok']][:3])
