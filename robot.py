import json,os,re,time,urllib.request as U,xml.etree.ElementTree as E
from datetime import datetime as D
C='CCPCZNChQdGa9EkATeye4g W2QcKZiU8aUGg4yxCIditg AcAnMF0OrCtUep3Y4M-ZPw SKdvgqdnj72_SLggp7BDTg zKH70qfN_yuXq3s91fdwmg qP1Ih9mk3D3hnL_DqatHjw YpRDnhk5H8h16jpS84uqsA O6K_kkdP-lnSCiO3tPx7WA XwDLMDV86ldKoFVc_g8P0g wI-JbGNsojunnHbFAc0M4Q'.split()
H=['rts-radiotelevisionsenegalaise']
def g(u): return U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'fr'}),timeout=30).read().decode()
for h in H:
  try: C.append(re.search(r'"externalId":"UC([\w-]{22})"',g('https://www.youtube.com/@'+h))[1])
  except Exception as e: print(h,e)
# Directs YouTube de l'onglet Tele : lives.json = {adresse ou nom: [chaine, video en direct]}
from concurrent.futures import ThreadPoolExecutor as P
from urllib.parse import quote
B='https://raw.githubusercontent.com/'+os.environ['R']+'/videos/'
try: LV=json.loads(g(B+'lives.json'))
except Exception: LV={}
AF={'RTS Sénégal':('@'+H[0],''),'TFM Sénégal':('TFM Sénégal Télé Futurs Médias',r'\bTFM\b'),'2sTV':('2sTV Sénégal',r'2s ?tv'),"RTI Côte d'Ivoire":('RTI Officiel Côte d Ivoire',r'\bRTI'),'ORTM Mali':('ORTM Mali',r'ORTM'),'CRTV Cameroun':('CRTV Cameroon',r'CRTV'),'RTB Burkina Faso':('RTB Radiodiffusion Télévision du Burkina',r'\bRTB\b|Burkina'),'ORTB Bénin':('SRTB Bénin télévision',r'[OS]RTB'),'TVT Togo':('TVT Togo télévision togolaise',r'\bTVT\b|togolaise'),'RTG Guinée':('RTG Guinée Koloma',r'\bRTG\b'),'RTNC Congo':('RTNC Congo',r'RTNC'),'2M Maroc':('2M Maroc',r'\b2M'),'Wataniya Tunisie':('Wataniya 1 Télévision Tunisienne',r'wataniya|tunisienne'),'Africanews français':('africanews français',r'africanews.*fran')}
ER={}
def live(u):
  t=g(u);c=re.search(r'rel="canonical" href="([^"]+)"',t);c=c[1] if c else ''
  d=re.search(r'"videoDetails":\{"videoId":"([\w-]{11})".*?"channelId":"(UC[\w-]{22})"',t)
  k=re.search(r'/channel/(UC[\w-]{22})',c) or re.search(r'"externalId":"(UC[\w-]{22})"',t)
  k=d[2] if d else k[1] if k else ''
  on=d and '"isLive":true' in t and '"playableInEmbed":true' in t
  return [k,d[1]] if on else [k,'',len(t),c[:60],bool(d),'"isLive":true' in t,'"playableInEmbed":true' in t,(re.search(r'<title>([^<]*)',t) or ['',''])[1][:60],(re.search(r'"playabilityStatus":.{0,200}',t) or [''])[0]]
def one(x):
  n,u=x
  try:
    if n in AF:
      q,rx=AF[n]
      if q[0]=='@': u='https://www.youtube.com/'+q+'/live'
      else:
        t=g('https://www.youtube.com/results?sp=EgIQAg%253D%253D&search_query='+quote(q));u=''
        for b in t.split('"channelRenderer":{')[1:]:
          m=re.match(r'"channelId":"(UC[\w-]{22})","title":\{"simpleText":"([^"]*)"',b)
          if m and re.search(rx,m[2],re.I) and 'BADGE_STYLE_TYPE_VERIFIED' in b: u='https://www.youtube.com/channel/'+m[1]+'/live';print(n,'->',m[2]);break
        if not u: print(n,'introuvable');return
    z=live(u)
    if z[0]: LV[n]=z[:2]
    if not z[1]: ER[n]=z[2:]
  except Exception as e: ER[n]=str(e)
try: L=g('https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8').split('\n')
except Exception: L=[]
J=[(n,'') for n in AF]+[(u,u) for u in {u.strip() for u in L if re.match(r'https://(www\.)?youtu',u)}]
with P(6) as p: list(p.map(one,J))
C+=[LV[n][0][2:] for n in AF if n in LV and LV[n][0][2:] not in C]
print(len(LV),'chaines tele,',sum(1 for v in LV.values() if v[1]),'en direct')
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
os.makedirs('o');json.dump(L,open('o/videos.json','w'),ensure_ascii=False);json.dump(LV,open('o/lives.json','w'),ensure_ascii=False);json.dump(ER,open('o/debug.json','w'),ensure_ascii=False);print(n,'chaines',len(L),'videos')
import subprocess
subprocess.run('cd o && git init -qb videos && git add . && git -c user.name=robot -c user.email=robot@users.noreply.github.com commit -qm videos && git push -qf "https://x-access-token:$T@github.com/$R.git" videos',shell=True,check=True)
