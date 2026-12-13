import json,re,collections
W=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'work/')
J=json.load(open(W+'matched.json'))
EXCLUDE={('gb','Game Boy Gallery'),('gb','Bomberman GB 2'),('gb','Bitamina Oukoku Monogatari'),('gb','Ganbare Goemon - Sarawareta Ebisumaru'),('gb','Soreyuke!! Kid'),('gb','Bugs Bunny Collection'),('gb','Bomberman Collection'),('gb','Selection I & II - Erabareshi Mono & Ankoku no Fuuin'),('gb','Taito Variety Pack')}
def vnum(v):
    m=re.match(r'(\d+)(?:\.(\d+))?',v or ''); return (int(m.group(1)),int(m.group(2) or 0)) if m else None
out=[]
for e in J:
    if (e['system'],e['game']) in EXCLUDE: continue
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
json.dump(out,open(W+'titles-final.json','w'),ensure_ascii=False,indent=1)
c=collections.Counter((r['system'],r['english']) for r in out)
print(len(out),sorted(c.items()))
