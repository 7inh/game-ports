# Game Port Ledger

Community game ports you can install yourself on **Linux, Android and iPad**: source ports, decompilations, open-source games and homebrew ROMs. Every entry links to the project's GitHub release (or build guide) with install steps, and says which game files you must supply. No app store or game store involved.

Live: https://gameports.7inh.site

## Build

```sh
python3 collect.py   # data/pocketports.json + games.py -> data/ledger.json, GitHub facts via `gh api`, images
python3 images.py    # cover art from Wikipedia page summaries (GitHub card as fallback)
python3 build.py     # data/ledger.json + template.html -> site/index.html
```

`site/` is the static site (index.html + img/).

## Sources

- Port list partly based on the [PocketPorts catalog](https://github.com/suiyecc/pocketports-catalog), CC BY 4.0 (`data/pocketports.json`), with additions in `games.py`.
- Releases, stars and licences from the GitHub API.
- Cover images from Wikipedia (each links to its page) or the project's GitHub card.

Games and trademarks belong to their owners; no game data is hosted here.

## License

Code: MIT. `data/pocketports.json`: CC BY 4.0, © PocketPorts contributors.
