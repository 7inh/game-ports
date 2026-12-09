#!/usr/bin/env python3
"""data/ledger.json + template.html -> site/index.html"""
import json, pathlib, datetime
D = pathlib.Path(__file__).parent
db = json.loads((D / 'data' / 'ledger.json').read_text())
today = datetime.date.today().strftime('%-d %B %Y')
gl = db['games']
n_proj = sum(len(g['projects']) for g in gl)
lede = (f"{len(gl)} games and {n_proj} community port projects: source ports, decompilations, open-source games and homebrew ROMs. "
        "Download straight from each project's GitHub release or build it from source, with no app store or game store. "
        f"Releases checked {today}.")
pp = db['pocketports']
foot = (f"Releases and stars from the GitHub API, checked {today}. Port list partly based on the "
        f"<a href=\"https://github.com/suiyecc/pocketports-catalog\">PocketPorts catalog</a> (reviewed {pp['reviewed']}), "
        "used under <a href=\"https://creativecommons.org/licenses/by/4.0/\">CC BY 4.0</a>, with additions. "
        "Cover images from Wikipedia (linked on each game) or the project's GitHub card. Games and trademarks belong to their owners; "
        "no game data is hosted here. <a href=\"https://github.com/7inh/game-ports\">Source on GitHub</a>.")
html = (D / 'template.html').read_text()
html = html.replace('__DATA__', json.dumps(db, ensure_ascii=False).replace('</', '<\\/')).replace('__LEDE__', lede).replace('__FOOT__', foot)
(D / 'site' / 'index.html').write_text(html)
print(len(gl), 'games', n_proj, 'projects')
