import json,sys,urllib.request,urllib.parse,zipfile,io,re,os,time
from concurrent.futures import ThreadPoolExecutor
name,q,n,pat,exts=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],tuple(sys.argv[5].split(','))
OUT='data/round3'; LIM=float(sys.argv[6]) if len(sys.argv)>6 else 540
KEEP=('.r','.rmd','.qmd','.py','.ipynb','.lock','.txt','.yml','.yaml','.toml','.cfg','.csv','.tsv','.xlsx'); log=[]; got=0; t0=time.time()
T='trial/'
def own(title,creator): return (re.match(r'([\w.-]+)/',title) or [0,creator])[1].lower()
old=[x for s in ('deseq2','torch','era5','gsynth') for x in json.load(open(T+f'sample-{s}.json'))]
old+=[x for s in ('deseq2','torch','era5') for x in json.load(open(T+f'validation/sample-{s}.json'))]
seen={str(x[0]) for x in old}; owners=set(json.load(open('data/oldowners.json')))|{own(x[2],'') for x in old if '/' in x[2]}
def get(u,t=40):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-sample/0.1'}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code!=429 or k==3: raise
            time.sleep(15*(k+1))
def fetch(h):
    z=[f for f in h.get('files',[]) if f['key'].endswith('.zip')]
    if len(z)!=1 or z[0]['size']>15e6: return 'no single small zip',None
    try:
        zf=zipfile.ZipFile(io.BytesIO(get(f"https://zenodo.org/api/records/{h['id']}/files/{urllib.parse.quote(z[0]['key'],safe='')}/content")))
        hit=False; tot=0; items=[]
        for i in zf.infolist():
            p=i.filename
            if i.is_dir() or not p.lower().endswith(KEEP) or i.file_size>(1e6 if p.lower().endswith(('.csv','.tsv','.xlsx','.txt')) else 8e6) or '..' in p.split('/') or p.startswith('/'): continue
            tot+=i.file_size
            if tot>8e7: break
            c=zf.read(i); items.append((p,c))
            if p.lower().endswith(exts) and re.search(pat.encode(),c): hit=True
        return ('INCLUDED',items) if hit else ('target not used in code',None)
    except Exception as e: return 'error '+str(e)[:60],None
for page in range(1,40):
    if got>=n or time.time()-t0>LIM: break
    try: d=json.loads(get('https://zenodo.org/api/records?'+urllib.parse.urlencode({'q':q,'size':25,'page':page,'sort':'mostrecent','type':'software'})))
    except Exception as e: log.append(('page',page,'',str(e))); continue
    if page==1: print(name,'population',d['hits']['total'])
    if not d['hits']['hits']: break
    cand=[]
    for h in d['hits']['hits']:
        m=h['metadata']; o=own(m['title'],m['creators'][0]['name'])
        why='seen earlier' if str(h['id']) in seen or o in owners or m['creators'][0]['name'].lower() in owners else 'about the bug' if re.search(r'split-?brain|lfcShrink\(\)|Kamholtz',m['title']+str(m['creators'])) else None
        cand.append((h,m,o,why))
    with ThreadPoolExecutor(3) as ex: res=list(ex.map(lambda c:(c[3],None) if c[3] else fetch(c[0]),cand))
    for (h,m,o,_),(why,items) in zip(cand,res):
        if got>=n: break
        if why=='INCLUDED' and o in owners: why='same owner'
        if why=='INCLUDED':
            for p,c in items:
                fp=os.path.join(OUT,name,str(h['id']),p); os.makedirs(os.path.dirname(fp),exist_ok=True)
                try: open(fp,'wb').write(c)
                except OSError: pass
            owners.add(o); got+=1
        log.append((str(h['id']),m['publication_date'],m['title'][:80],why))
json.dump(log,open(f'{OUT}/{name}.log.json','w'),ensure_ascii=False,indent=1)
from collections import Counter; print(name,'got',got,Counter(x[-1][:25] for x in log),round(time.time()-t0))
