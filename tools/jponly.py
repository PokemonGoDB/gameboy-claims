import re, json, collections
W=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'work/'); D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'dl/')
allg=json.load(open(W+'all.json'))
# The 2025 Yu-Gi-Oh! Early Days Collection re-released the Japanese games as "(World)": not English releases.
BAD=re.compile(r'\((Early Days Collection|Proto|Beta|Demo|Sample|Unl|Aftermarket|Pirate|Kiosk|Program|Test Program|Enhancement Chip|Possible Proto|Alt Proto)[^)]*\)|\[BIOS\]|BIOS', re.I)
ENG_REG={'USA','Europe','World','Australia','UK','Canada','USA / Europe','USA / Australia','Europe / Australia'}
def key(name): return re.sub(r'\s*\([^)]*\)','',name).strip()
def norm(t):
    t=key(t).lower(); t=re.sub(r'^(.*), (the|a|an)(\b.*)$',r'\2 \1\3',t)
    return re.sub(r'[^a-z0-9]','',t)
def code(serial):
    if not serial: return None
    m=re.match(r'(?:DMG|CGB)-([A-Z0-9]+)',serial)
    if not m: return None
    tok=m.group(1)
    if len(tok)>=4: return tok[:3]
    if len(tok)==3: return tok[:2]
    return tok
rows=[]
for s,rs in allg.items():
    for g in rs:
        g['bad']=bool(BAD.search(g['rom'] or g['name']) or BAD.search(g['name']))
        g['key']=key(g['name']); rows.append(g)
# union find
par={}
def f(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def u(a,b): par[f(a)]=f(b)
for g in rows:
    n='n:'+norm(g['name']); u('r:'+g['name'],n)
    c=code(g['serial'])
    pass
for fn in ('clone-Nintendo_-_Game_Boy_(No-Intro).json','clone-Nintendo_-_Game_Boy_Color_(No-Intro).json'):
    for v in json.load(open(D+fn))['variants']:
        terms=['n:'+norm(t['searchTerm']) for t in v['titles']]
        for t in terms[1:]: u(terms[0],t)
groups=collections.defaultdict(list)
for g in rows: groups[f('r:'+g['name'])].append(g)
cands=collections.OrderedDict()
for gid,ms in groups.items():
    retail=[m for m in ms if not m['bad']]
    jp=[m for m in retail if m.get('region')=='Japan']
    if not jp: continue
    english_release=[m for m in retail if m.get('region') in ENG_REG or (m.get('region') and any(r in ENG_REG for r in m['region'].split(', ')))]
    if english_release: continue
    for m in jp:
        k=(m['system'],m['key'])
        e=cands.setdefault(k,{'game':m['key'],'system':m['system'],'crc':[],'serial':None,'langs':set(),'names':[]})
        e['crc'].append(m['crc']); e['names'].append(m['name']); e['serial']=e['serial'] or m['serial']
        if m.get('language'): e['langs'].add(m['language'])
        elif re.search(r'\(En\)',m['name']): e['langs'].add('English')
res=[]
for e in cands.values():
    e['langs']=sorted(e['langs'])
    e['english']=any('English' in l for l in e['langs']) or any(re.search(r'\((En|En,Ja|Ja,En)\)',n) for n in e['names'])
    res.append(e)
# a game on both GB and GBC (dual) keep both rows
json.dump(res,open(W+'jponly.json','w'),ensure_ascii=False,indent=1)
c=collections.Counter((e['system'],e['english']) for e in res); print(c, len(res))
import random; random.seed(1)
for e in random.sample(res,25): print(e['system'],e['game'],e['langs'])
