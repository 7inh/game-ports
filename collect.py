#!/usr/bin/env python3
"""data/pocketports.json (CC BY 4.0) + games.py -> data/ledger.json + site/img/.
Release/download facts from the GitHub API (`gh api`); cover images from Wikipedia, else the repo's GitHub card."""
import json, re, time, subprocess, pathlib, urllib.request, urllib.parse, concurrent.futures as cf
from games import G, EMU, GAME_OF
D = pathlib.Path(__file__).parent
IMG = D / 'site' / 'img'; IMG.mkdir(parents=True, exist_ok=True)
CACHE = D / 'data' / 'gh-cache.json'
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
UA = {'User-Agent': 'game-ports-ledger/1.0 (static catalogue builder)'}
TYPE = {'decomp': 'Decompilation port', 'port': 'Source port', 'open': 'Open-source game', 'rom': 'ROM build', 'emu': 'Emulator / compat layer'}
PLATMAP = {'iOS': 'iPad', 'iPadOS': 'iPad'}

def gh(path):
    if path in cache: return cache[path]
    for t in range(3):
        r = subprocess.run(['gh', 'api', path], capture_output=True, text=True)
        if r.returncode == 0: cache[path] = json.loads(r.stdout); return cache[path]
        if 'Not Found' in r.stderr or '404' in r.stderr: cache[path] = None; return None
        time.sleep(10)
    return None

PLAT = {  # regex on asset name, preference order
 'Linux': (r'appimage|\.deb$|\.rpm$|\.flatpak(ref)?$|linux|ubuntu|debian|steamos', ['appimage', '.flatpak', 'x86_64', 'x64', 'amd64', '.deb', '.tar']),
 'Android': (r'\.apk$|android', ['.apk', 'arm64', 'universal']),
 'iPad': (r'\.ipa$|(^|[-_.])ios([-_.]|$)|ipados', ['.ipa']),
 'ROM': (r'\.(nes|gbc?|gba|sfc|smc)$', ['.gbc', '.gb', '.gba', '.nes']),
}
SKIP = r'\.(sha\d+|sig|asc|md5|txt|pdb|dbg|sym|json)$|debug|symbols|source'

def pick(assets, k):
    rx, pref = PLAT[k]
    c = [a for a in assets if re.search(rx, a['name'].lower()) and not re.search(SKIP, a['name'].lower())]
    if k == 'Linux': c = [a for a in c if not re.search(r'arm|aarch64|i[36]86', a['name'].lower())] or c
    if not c: return None
    c.sort(key=lambda a: min([i for i, p in enumerate(pref) if p in a['name'].lower()] or [99]))
    return {'n': c[0]['name'], 'u': c[0]['browser_download_url'], 'mb': round(c[0]['size'] / 1e6, 1)}

def build_doc(full):
    for path in ('', 'docs', 'doc'):
        ls = gh(f'repos/{full}/contents/{path}') or []
        if not isinstance(ls, list): continue
        for f in ls:
            if f['type'] == 'file' and re.search(r'build|compil|install', f['name'], re.I) and re.search(r'\.(md|txt|rst)$', f['name'], re.I):
                return f['html_url']
    return f'https://github.com/{full}#readme'

def enrich(p):
    r = gh(f"repos/{p['repo']}")
    if not r: print('REPO FAIL', p['repo']); p['gone'] = True; return p
    full = r['full_name']
    rels = [x for x in (gh(f'repos/{full}/releases?per_page=8') or []) if not x['draft']]
    rel = next((x for x in rels if not x['prerelease']), rels[0] if rels else None)
    p.update({'repo': full, 'url': f'https://github.com/{full}', 'desc': r.get('description') or '', 'stars': r['stargazers_count'],
              'lic': (r.get('license') or {}).get('spdx_id'), 'pushed': r['pushed_at'][:10], 'archived': r['archived'], 'doc': build_doc(full)})
    if rel:
        p['rel'] = {'tag': rel['tag_name'], 'date': (rel['published_at'] or '')[:10], 'u': rel['html_url'], 'pre': rel['prerelease']}
        p['dl'] = {k: v for k in PLAT if (v := pick(rel['assets'], k))}
    for k in p.get('dl', {}):
        if k in ('Linux', 'Android', 'iPad') and k not in p['platforms']:
            p['platforms'].append(k); p['evidence'][k] = p['rel']['u']
    return p

# 1. PocketPorts games
pp = json.loads((D / 'data' / 'pocketports.json').read_text())
games = {}
for g in pp['games']:
    games[g['id']] = {'id': g['id'], 'n': g['names']['en'], 'page': g['pages']['en'], 'src': 'PocketPorts',
                      'orig': sorted({o['platform'] for o in g.get('original_platforms', [])}), 'projects': []}
    for p in g['projects']:
        plats = []
        for x in p['platforms']:
            x = PLATMAP.get(x, x)
            if x not in plats: plats.append(x)
        ev = {PLATMAP.get(k, k): v for k, v in p['platform_evidence'].items()}
        games[g['id']]['projects'].append({'repo': p['repository'], 'type': p['port_type'], 'from': p['original_platform'],
                                           'platforms': plats, 'evidence': ev, 'data': p['data_requirements']['en'], 'src': 'PocketPorts'})
# 2. my additions
have = {p['repo'].lower() for g in games.values() for p in g['projects']}
for repo, title, wiki, sysm, kind, data in G:
    if repo.lower() in have: continue
    name = re.sub(r' \((\d{4}) video game\)$', r' (\1)', wiki) if kind == 'emu' else wiki.split(' (')[0]  # keep year: NFS MW 2005 vs 2012, Doom 2016
    name = name.split(' (')[0] if not re.search(r'\(\d{4}\)$', name) else name
    gid = GAME_OF.get(repo) or re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    if gid not in games:
        games[gid] = {'id': gid, 'n': name, 'wiki': wiki, 'src': 'ledger', 'orig': [sysm] if sysm != 'Open' else [], 'projects': []}
    games[gid]['projects'].append({'repo': repo, 'title': title, 'type': TYPE[kind], 'from': sysm, 'platforms': [], 'evidence': {},
                                   'data': data, 'src': 'ledger', 'kind': kind})
# 3. GitHub facts
projects = [p for g in games.values() for p in g['projects']]
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(enrich, projects))
CACHE.write_text(json.dumps(cache))
for g in games.values():
    g['projects'] = [p for p in g['projects'] if not p.get('gone')]
    for p in g['projects']:
        if p.get('kind') == 'rom': p['platforms'] = ['ROM']
        elif p.get('kind') == 'emu':  # the emulator's own builds; Winlator is Android-only, ARM64 Linux builds don't count
            p['platforms'] = [k for k in ('Android', 'iPad') if k in p['platforms']] or ['Android']
            if p['repo'] == 'hrydgard/ppsspp': p['platforms'] = ['Android', 'Linux', 'iPad']; p['evidence']['Android'] = 'https://www.ppsspp.org/download/'
        elif p['src'] == 'ledger' and 'Linux' not in p['platforms'] and not p.get('gone'):
            p['platforms'].insert(0, 'Linux'); p['evidence']['Linux'] = p['doc']  # all my additions build on Linux from source
    g['projects'].sort(key=lambda p: -p.get('stars', 0))
games = {k: g for k, g in games.items() if g['projects']}

# 4. images
def wiki_thumb(params):
    q = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'prop': 'pageimages|info',
        'inprop': 'url', 'piprop': 'thumbnail', 'pithumbsize': 400, 'redirects': 1, **params})
    for t in range(4):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=30).read())
            for pg in (d.get('query') or {}).get('pages', {}).values():
                if 'thumbnail' in pg: return pg['thumbnail']['source'], pg['fullurl']
            return None
        except Exception as e:
            print('wiki retry', params, e); time.sleep(20)

def fetch(u, out):
    for t in range(4):
        try: out.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()); return True
        except Exception as e: print('img retry', u, e); time.sleep(20)

for g in games.values():
    for ext in ('jpg', 'png'):
        f = IMG / f"{g['id']}.{ext}"
        if f.exists() and (IMG / f"{g['id']}.src").exists():
            g['img'], g['imgsrc'] = f'img/{f.name}', (IMG / f"{g['id']}.src").read_text(); break
    else:
        hit = wiki_thumb({'titles': g['wiki']}) if g.get('wiki') else wiki_thumb({'generator': 'search', 'gsrlimit': 1, 'gsrsearch': g['n'] + ' video game'})
        if hit and fetch(hit[0], IMG / f"{g['id']}.jpg"):
            g['img'], g['imgsrc'] = f"img/{g['id']}.jpg", hit[1]
        else:
            repo = g['projects'][0]['repo']
            if fetch(f'https://opengraph.githubassets.com/1/{repo}', IMG / f"{g['id']}.png"):
                g['img'], g['imgsrc'] = f"img/{g['id']}.png", f'https://github.com/{repo}'
        if g.get('img'): (IMG / pathlib.Path(g['img']).with_suffix('.src').name).write_text(g['imgsrc'])
        time.sleep(1.2)

emus = []
for repo, name, what in EMU:
    r = gh(f'repos/{repo}')
    if r: emus.append({'repo': r['full_name'], 'n': name, 'what': what, 'stars': r['stargazers_count']})
CACHE.write_text(json.dumps(cache))
out = {'pocketports': {'reviewed': pp['reviewed'], 'source': pp['source']}, 'games': sorted(games.values(), key=lambda g: g['n'].lower()), 'emu': emus}
(D / 'data' / 'ledger.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
gl = out['games']
print(len(gl), 'games', sum(len(g['projects']) for g in gl), 'projects; img', sum(1 for g in gl if g.get('img')),
      {k: sum(1 for g in gl if any(k in p['platforms'] for p in g['projects'])) for k in ('Linux', 'Android', 'iPad', 'ROM')})
