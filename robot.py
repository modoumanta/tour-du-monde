import json,os,re,time,urllib.request as U,xml.etree.ElementTree as E
from datetime import datetime as D
C='CCPCZNChQdGa9EkATeye4g W2QcKZiU8aUGg4yxCIditg AcAnMF0OrCtUep3Y4M-ZPw SKdvgqdnj72_SLggp7BDTg zKH70qfN_yuXq3s91fdwmg qP1Ih9mk3D3hnL_DqatHjw YpRDnhk5H8h16jpS84uqsA O6K_kkdP-lnSCiO3tPx7WA XwDLMDV86ldKoFVc_g8P0g wI-JbGNsojunnHbFAc0M4Q'.split()
H=['rts-radiotelevisionsenegalaise']
def g(u): return U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'fr'}),timeout=30).read().decode()
for h in H:
  try: C.append(re.search(r'"externalId":"UC([\w-]{22})"',g('https://www.youtube.com/@'+h))[1])
  except Exception as e: print(h,e)
try: V={v['id']:v for v in json.loads(g('https://raw.githubusercontent.com/'+os.environ['R']+'/videos/videos.json'))}
except Exception: V={}
a='{http://www.w3.org/2005/Atom}';y='{http://www.youtube.com/xml/schemas/2015}';m='{http://search.yahoo.com/mrss/}';n=0
for c in C:
  for k in range(3):
    try:
      f=E.fromstring(g('https://www.youtube.com/feeds/videos.xml?channel_id=UC'+c))
      for e in f.findall(a+'entry'):
        i=e.findtext(y+'videoId');V[i]={'id':i,'t':e.findtext(a+'title'),'x':(e.findtext('.//'+m+'description') or '')[:600],'d':int(D.fromisoformat(e.findtext(a+'published')).timestamp()),'s':f.findtext(a+'title')}
      n+=1;break
    except Exception as e: print(c,e);time.sleep(4)
assert n,'YouTube ne repond pas'
L=sorted((v for v in V.values() if v['d']>time.time()-40*86400),key=lambda v:-v['d'])[:2500]
os.makedirs('o');json.dump(L,open('o/videos.json','w'),ensure_ascii=False);print(n,'chaines',len(L),'videos')
import subprocess
subprocess.run('cd o && git init -qb videos && git add . && git -c user.name=robot -c user.email=robot@users.noreply.github.com commit -qm videos && git push -qf "https://x-access-token:$T@github.com/$R.git" videos',shell=True,check=True)
