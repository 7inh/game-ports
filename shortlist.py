import json,re,html
raw=json.load(open('raw.json'))
BAD=re.compile(r'guide|map|wiki|skill tree|companion|codes|trivia|soundboard|quiz|stats|lineup|tracker|calculator|editor|helper|database|wallpaper|fan|simulator for|tips|checklist|mod',re.I)
def norm(s): s=html.unescape(s); s=re.sub(r'[™®©:\'’\-–.,!+]',' ',s.lower()); s=re.sub(r'\b(the|sid meier s|tom clancy s|enhanced edition|edition|remastered|definitive|director s cut|special|anniversary|collection|goty|netflix)\b',' ',s); return ' '.join(s.split())
out={}
for k,r in raw.items():
    base=norm(re.sub(r'\(.*?\)','',r['name']))
    core=base.split(' ')
    def ok(t): t2=norm(t); return base in t2 or (len(base)>6 and t2 in base and len(t2)>4)
    I=[c for c in r.get('ios_cand',[]) if c['ipad'] and ok(c['name']) and not BAD.search(c['name']) or (c['id'] and str(c['id']) in r.get('wd_ios',[]))]
    A=[c for c in r.get('play_cand',[]) if c['ok'] and ((ok(html.unescape(c['title'] or '')) and not BAD.search(c['title'] or '')) or c['id'] in r.get('wd_play',[]))]
    lin=(r.get('steam') or {}).get('platforms',{}).get('linux')
    print(f"{k} | {r['name']} | L={'Y' if lin else ('?' if r.get('steam') is None else '-')}")
    for c in I: print(f"   i {c['id']} {c['name']} | {c['seller']} | {c['released']} | ipad={c['ipad']}{' WD' if str(c['id']) in r.get('wd_ios',[]) else ''}")
    for c in A: print(f"   a {c['id']} {html.unescape(c['title'] or '')} | {c['dev']}{' WD' if c['id'] in r.get('wd_play',[]) else ''}")
