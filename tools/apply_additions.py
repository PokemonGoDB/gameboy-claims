"""Merge additions.json into ../titles.json: each patch replaces one by the same translator, or is added."""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(here))
import claim  # noqa: E402  (for dump())
path = os.path.join(here, '..', 'titles.json')
data = json.load(open(path, encoding='utf-8'))
by = {}
for t in data['titles']:
    by.setdefault(t['game'], []).append(t)
key = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
missing = []
for game, who, version, status, url in json.load(open(os.path.join(here, 'additions.json')))['patches']:
    if game not in by:
        missing.append(game)
        continue
    for t in by[game]:
        pats = t.setdefault('patches', [])
        entry = {'by': who, 'version': version, 'status': status, 'url': url}
        old = [p for p in pats if key(p['by']) == key(who)]
        if old:
            old[0].update(entry)
        else:
            pats.append(entry)
        pats.sort(key=lambda p: (p['status'] != 'complete', p['by'].lower()))
        if t['english'] != 'native':
            t['english'] = 'patch' if any(p['status'] == 'complete' for p in pats) else 'partial'
open(path, 'w', encoding='utf-8').write(claim.dump('titles.json', data))
print('missing games:', missing or 'none')
