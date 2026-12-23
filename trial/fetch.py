import json,sys,urllib.request,urllib.parse,zipfile,io,re,os,time
name,q,n,pat,exts=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],tuple(sys.argv[5].split(','))
KEEP=('.r','.rmd','.qmd','.py','.ipynb','.lock','.txt','.yml','.yaml','.toml','.cfg'); log=[]; owners=set(); got=0; t0=time.time()
def get(u,t=25): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-sample/0.1'}),timeout=t).read()
for page in range(1,8):
    if got>=n or time.time()-t0>85: break
    try: d=json.loads(get('https://zenodo.org/api/records?'+urllib.parse.urlencode({'q':q,'size':25,'page':page,'sort':'mostrecent','type':'software'})))
    except Exception as e: log.append(('page',page,str(e))); continue
    if page==1: print(name,'population',d['hits']['total'])
    for h in d['hits']['hits']:
        if got>=n or time.time()-t0>85: break
        m=h['metadata']; owner=(re.match(r'([\w.-]+)/',m['title']) or [0,m['creators'][0]['name']])[1].lower()
        rid=str(h['id']); why=None
        z=[f for f in h.get('files',[]) if f['key'].endswith('.zip')]
        if owner in owners: why='same owner'
        elif re.search(r'split-?brain|lfcShrink\(\)|Kamholtz',m['title']+str(m['creators'])): why='about the bug'
        elif len(z)!=1 or z[0]['size']>15e6: why='no single small zip'
        else:
            try:
                b=get(f"https://zenodo.org/api/records/{rid}/files/{urllib.parse.quote(z[0]['key'],safe='')}/content")
                zf=zipfile.ZipFile(io.BytesIO(b)); hit=False; tot=0; out=f'data/round1/{name}/{rid}'
                items=[]
                for i in zf.infolist():
                    p=i.filename
                    if i.is_dir() or not p.lower().endswith(KEEP) or i.file_size>8e6 or '..' in p.split('/') or p.startswith('/'): continue
                    tot+=i.file_size
                    if tot>8e7: break
                    c=zf.read(i); items.append((p,c))
                    if p.lower().endswith(exts) and re.search(pat.encode(),c): hit=True
                if not hit: why='target not used in code'
                else:
                    for p,c in items:
                        fp=os.path.join(out,p); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'wb').write(c)
                    owners.add(owner); got+=1
            except Exception as e: why='error '+str(e)[:60]
        log.append((rid,m['publication_date'],m['title'][:80],why or 'INCLUDED'))
json.dump(log,open(f'data/round1/{name}.log.json','w'),ensure_ascii=False,indent=1)
from collections import Counter; print(name,'got',got,Counter(x[-1] for x in log),round(time.time()-t0))
