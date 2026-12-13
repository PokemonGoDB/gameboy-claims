import json,re,collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
work = HERE / 'work'
J = json.loads((work / 'matched.json').read_text(encoding='utf-8'))
# Preserve reviewed metadata, patches and additional supported CRCs on reruns.
catalog = json.loads((HERE.parent / 'titles.json').read_text(encoding='utf-8'))
existing = {(t['system'], t['game']): t for t in catalog['titles']}
def vnum(v):
    m=re.match(r'(\d+)(?:\.(\d+))?',v or ''); return (int(m.group(1)),int(m.group(2) or 0)) if m else None
out=list(existing.values())
for e in J:
    old = existing.get((e['system'], e['game']))
    if old:
        for crc in e['crc']:
            if crc not in old['crc']:
                old['crc'].append(crc)
        continue
    pats={}
    for t in e.get('tr',[]):
        by=t['by'].strip(); k=re.sub(r'[^a-z0-9]','',by.lower())
        if t['src']=='RHDN':
            st={'Fully Playable':'complete','Unfinished':'partial','Addendum':'complete'}[t['status']]
            url='https://www.romhacking.net/translations/%s/'%t['id']
        else:
            v=vnum(t['ver']); st='partial' if v and v[0]==0 else 'complete'; url=''
        p=pats.get(k)
        if p is None or (p['status']=='partial' and st=='complete') or (not p['url'] and url):
            new={'by':by,'version':t['ver'] or (p or {}).get('version',''),'status':st if not p else ('complete' if 'complete' in (st,p['status']) and t['src']=='RHDN' or st=='complete' else p['status']),'url':url or (p or {}).get('url','')}
            if p and t['src']=='RHDN': new['status']=st
            pats[k]=new
    pats=sorted(pats.values(),key=lambda p:(p['status']!='complete',p['by'].lower()))
    english='native' if e['english'] else ('patch' if any(p['status']=='complete' for p in pats) else 'partial' if pats else 'none')
    out.append({'game':e['game'],'system':e['system'],'crc':sorted(set(e['crc'])),'english':english,'patches':pats})
out.sort(key=lambda r:(r['game'].lower(),r['system']))
(work / 'titles-final.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
c=collections.Counter((r['system'],r['english']) for r in out)
print(len(out),sorted(c.items()))
