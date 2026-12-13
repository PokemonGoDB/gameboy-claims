import re, json, sys, collections
D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'dl/')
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
out={}
for sysname,f in (('gb','Nintendo_-_Game_Boy'),('gbc','Nintendo_-_Game_Boy_Color')):
    ser={}
    for g in games(D+f+'.serial.dat'): ser[g['crc']]=g.get('serial')
    rows=[]
    for g in games(D+f+'.dat'):
        g['serial']=ser.get(g['crc']); g['system']=sysname; rows.append(g)
    out[sysname]=rows
json.dump(out,open(D+'../work/all.json','w'),ensure_ascii=False,indent=0)
for s,r in out.items():
    print(s,len(r), 'with serial',sum(1 for x in r if x['serial']))
    print(collections.Counter(x.get('region') for x in r).most_common(12))
import itertools
print([ (x['name'],x['serial']) for x in out['gb'] if x['serial']][:15])
print([ (x['name'],x['serial']) for x in out['gbc'] if x['serial']][:15])
