import re,json,collections
from pathlib import Path
W=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'work/'); D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'dl/')
J=json.load(open(W+'jponly.json'))
def loose(t):
    t=t.lower().replace('&','and')
    t=re.sub(r'^(.*), (the|a|an)\b',r'\2 \1',t)
    t=re.sub(r'\b(version|ban|hen)\b','',t)
    return re.sub(r'[^a-z0-9]','',t)
def key(n): return re.sub(r'\s*[\(\[][^)\]]*[\)\]]','',re.sub(r'\.zip$','',n)).strip()
bykey=collections.defaultdict(list)
for e in J: bykey[loose(e['game'])].append(e)
trans=[]
for sysn,f in (('gb','myr-gb.html.txt'),('gbc','myr-gbc.html.txt')):
    for n in open(D+f).read().splitlines():
        m=re.search(r'\[T-En by ([^\]]*?)(?: v([\d.]+[a-z]?\w*))?\]',n)
        if not m: continue
        trans.append(dict(src='T-En',sys=sysn,title=key(n),by=m.group(1),ver=m.group(2) or '',status='',raw=n))
for r in json.load(open(D+'rhdn-en.json')):
    trans.append(dict(src='RHDN',sys='',title=r['title'].replace(': ',' - '),by=r['by'],ver=r['ver'],status=r['status'],id=r['id'],date=r['date'],raw=r['title']))
manual=json.loads(Path(__file__).with_name('manual-map.json').read_text(encoding='utf-8'))
unmatched=[]
for t in trans:
    tgt=manual.get(t['title'])
    hits=[]
    if tgt=='-': continue
    if tgt: hits=[e for e in J if e['game']==tgt]
    else:
        hits=bykey.get(loose(t['title']),[])
    if t['sys']:
        hits = [e for e in hits if e['system'] == t['sys']]
    if len(hits) != 1: unmatched.append(t); continue
    for e in hits: e.setdefault('tr',[]).append(t)
json.dump(J,open(W+'matched.json','w'),ensure_ascii=False,indent=1)
print('translations',len(trans),'unmatched',len(unmatched),'games with tr',sum(1 for e in J if e.get('tr')))
seen=set()
for t in unmatched:
    if t['title'] in seen: continue
    seen.add(t['title']); print(t['src'],t['sys'],'|',t['title'],'|',t['status'])
