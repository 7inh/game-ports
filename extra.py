import json,re,urllib.request,urllib.parse,time
UA={'User-Agent':'Mozilla/5.0'}
raw=json.load(open('raw.json'))
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode()
    except Exception as e: return ''
def play_page(pid):
    h=get(f'https://play.google.com/store/apps/details?id={pid}&hl=en&gl=US')
    if not h: return {'id':pid,'ok':False}
    t=re.search(r'<title[^>]*>([^<]*)',h); d=re.search(r'"author":\{"@type":"Person","name":"([^"]+)"',h)
    return {'id':pid,'ok':True,'title':t and t.group(1).replace(' - Apps on Google Play',''),'dev':d and d.group(1)}
IOS={'32370':[611436052],'208580':[963230767],'316720':[978524071],'1546990':[6468845068,6468843723,6468845173],'4700':[1477203766],'10500':[6448530928],'2060130':[1658628321],'1659040':[6742786366]}
PLAY={'4700':['com.feralinteractive.medieval2_android'],'10500':['com.feralinteractive.empire_android'],'208580':['com.aspyr.swkotorii'],'1546990':['com.rockstargames.gtasa.de','com.rockstargames.gta3.de','com.rockstargames.gtavc.de'],'203140':['com.feralinteractive.hitmanabsolution_android'],'6860':['com.feralinteractive.hitmanbloodmoney_android'],'632470':['com.ZAUM.M0_stable']}
for k,ids in IOS.items():
    d=json.loads(get('https://itunes.apple.com/lookup?country=us&id='+','.join(map(str,ids))) or '{"results":[]}')
    have={c['id'] for c in raw[k]['ios_cand']}
    for x in d['results']:
        if x['trackId'] in have: continue
        raw[k]['ios_cand'].append({'id':x['trackId'],'name':x['trackName'],'seller':x.get('sellerName'),'url':x['trackViewUrl'].split('?')[0],'ipad':any('iPad' in s for s in x.get('supportedDevices',[])),'released':x.get('releaseDate','')[:10],'price':x.get('formattedPrice'),'genre':x.get('primaryGenreName')})
    time.sleep(3)
for k,ids in PLAY.items():
    have={c['id'] for c in raw[k]['play_cand'] if c['ok']}
    raw[k]['play_cand']+=[play_page(p) for p in ids if p not in have]
# searches for unsure ones
for q in ['Grim Fandango Remastered','Darkest Dungeon','Final Fantasy VIII Remastered','Return to Monkey Island','Night in the Woods','Hades Netflix','Day of the Tentacle Remastered','Assassins Creed Shadows','Transistor Supergiant','Bastion Supergiant','The Witness']:
    h=get('https://play.google.com/store/search?c=apps&hl=en&gl=US&q='+urllib.parse.quote(q))
    ids=list(dict.fromkeys(re.findall(r'details\?id=([A-Za-z0-9._]+)',h)))[:3]
    print('PLAYSEARCH',q,[(p['id'],p.get('title'),p.get('dev')) for p in map(play_page,ids) if p['ok']])
for q in ['Darkest Dungeon','Hades','Assassins Creed Shadows']:
    d=json.loads(get('https://itunes.apple.com/search?country=us&entity=software&limit=6&term='+urllib.parse.quote(q)) or '{"results":[]}')
    print('IOSSEARCH',q,[(x['trackId'],x['trackName'],x.get('sellerName'),x.get('releaseDate','')[:10]) for x in d['results']])
    time.sleep(3)
json.dump(raw,open('raw.json','w'),ensure_ascii=False,indent=1)
for k in ['203140','6860','2060130']: print(k,raw[k]['steam'] and raw[k]['steam']['platforms'])
print('ZAUM',[c for c in raw['632470']['play_cand'] if c['id']=='com.ZAUM.M0_stable'])
