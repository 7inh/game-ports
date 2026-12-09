import json,urllib.request,urllib.parse,re,html,time
UA={'User-Agent':'Mozilla/5.0'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode()
res={'ios':{},'play':{}}
for dev in ['Feral Interactive','Aspyr','Netflix','Playdigious','Double Fine','Rockstar Games','Ubisoft','CAPCOM','SQUARE ENIX','Devolver','THQ Nordic','Beamdog','Overhaul Games','2K','Annapurna','Humble Bundle','Kepler','Lucasfilm','Disney','Larian','Klei','Supergiant','Raw Fury','505 Games','Warner Bros','Sega','SNK','Bandai Namco','Konami','Paradox','Dotemu','Lucas Pope','Team17','Devolver Digital','Krafton']:
    try:
        d=json.loads(get('https://itunes.apple.com/search?country=us&entity=software&limit=200&attribute=softwareDeveloper&term='+urllib.parse.quote(dev)))
        res['ios'][dev]=[(x['trackId'],x['trackName'],x.get('sellerName'),x.get('releaseDate','')[:10],any('iPad' in s for s in x.get('supportedDevices',[]))) for x in d['results'] if x.get('primaryGenreName')=='Games' or 'Games' in x.get('genres',[])]
    except Exception as e: print('ios fail',dev,e)
    time.sleep(3)
for dev in ['Feral Interactive','Aspyr Media, Inc.','Netflix, Inc.','Playdigious','Rockstar Games','SQUARE ENIX Co.,Ltd.','CAPCOM CO., LTD.','Ubisoft Entertainment','THQ Nordic','Beamdog','Double Fine Productions','Devolver','Kepler Interactive','Klei Entertainment Inc.','Larian Studios Games Ltd.','2K, Inc.','Humble Games','Annapurna Interactive','Dotemu','Supergiant Games']:
    try:
        h=get('https://play.google.com/store/apps/developer?id='+urllib.parse.quote_plus(dev)+'&hl=en&gl=US')
        ids=list(dict.fromkeys(re.findall(r'details\?id=([A-Za-z0-9._]+)',h)))
        res['play'][dev]=ids
    except Exception as e: print('play fail',dev,e)
json.dump(res,open('porters.json','w'),indent=0)
for d,l in res['ios'].items(): print('IOS',d,len(l))
for d,l in res['play'].items(): print('PLAY',d,len(l))
