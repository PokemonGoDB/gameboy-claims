import re, json, collections
from pathlib import Path

def games(path):
    txt=open(path,encoding='utf-8').read()
    for blk in re.findall(r'game \((.*?)\n\)', txt, re.S):
        g={}
        for k in ('name','comment','region','language','serial'):
            m=re.search(r'^\s*%s "([^"]*)"'%k, blk, re.M)
            if m: g[k]=m.group(1)
        m=re.search(r'crc ([0-9A-Fa-f]{8})', blk); g['crc']=m.group(1).upper() if m else None
        m=re.search(r'rom \( name "([^"]*)"', blk); g['rom']=m.group(1) if m else None
        yield g

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    work = here / 'work'
    work.mkdir(exist_ok=True)
    out = {}
    for system, filename in [('gb', 'Nintendo_-_Game_Boy'), ('gbc', 'Nintendo_-_Game_Boy_Color')]:
        base = here / 'dl' / filename
        serials = base.with_suffix('.serial.dat')
        lookup = {r['crc']: r.get('serial') for r in games(serials)} if serials.exists() else {}
        rows = list(games(base.with_suffix('.dat')))
        for row in rows:
            row['serial'] = lookup.get(row['crc']) or row.get('serial')
            row['system'] = system
        out[system] = rows
        print(system, len(rows), collections.Counter(r.get('region') for r in rows).most_common(12))
    (work / 'all.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
