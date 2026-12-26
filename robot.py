import json,os,re,random,subprocess,time,urllib.request as U,xml.etree.ElementTree as E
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
def old(f,d):
  try: return json.loads(subprocess.check_output(['git','show','FETCH_HEAD:'+f]))
  except Exception: return d
subprocess.run('git fetch -q --depth 1 origin videos',shell=True)
LV=old('lives.json',{})
AF={'RTS Sénégal':('@'+H[0],''),'TFM Sénégal':('TFM Sénégal Télé Futurs Médias',r'\bTFM\b'),'2sTV':('2sTV Sénégal',r'2s ?tv'),"RTI Côte d'Ivoire":('RTI Officiel Côte d Ivoire',r'\bRTI'),'ORTM Mali':('ORTM Mali',r'ORTM'),'CRTV Cameroun':('CRTV Cameroon',r'CRTV'),'RTB Burkina Faso':('RTB Radiodiffusion Télévision du Burkina',r'\bRTB\b|Burkina'),'ORTB Bénin':('SRTB Bénin télévision',r'[OS]RTB'),'TVT Togo':('TVT Togo télévision togolaise',r'\bTVT\b|togolaise'),'RTG Guinée':('RTG Guinée Koloma',r'\bRTG\b'),'RTNC Congo':('RTNC Congo',r'RTNC'),'2M Maroc':('2M Maroc',r'\b2M'),'Wataniya Tunisie':('Wataniya 1 Télévision Tunisienne',r'wataniya|tunisienne'),'Africanews français':('africanews français',r'africanews.*fran')}
T0=time.time();KO=[];DB={}
def gg(u):
  for k in range(2):
    if time.time()-T0>300: raise Exception('temps ecoule')
    try: time.sleep(random.random()*2);return g(u)
    except Exception as e:
      KO.append(str(e)[:60])
      if k or '404' in str(e): raise
      time.sleep(8)
def live(u):
  t=gg(u);c=re.search(r'rel="canonical" href="([^"]+)"',t);c=c[1] if c else ''
  d=re.search(r'"videoDetails":\{"videoId":"([\w-]{11})".*?"channelId":"(UC[\w-]{22})"',t)
  k=re.search(r'/channel/(UC[\w-]{22})',c) or re.search(r'"externalId":"(UC[\w-]{22})"',t)
  k=d[2] if d else k[1] if k else ''
  DB[u]=' | '.join([str(len(t)),c[:50],(re.search(r'<title>([^<]*)',t) or ['',''])[1][:50],(re.search(r'"playabilityStatus":.{0,160}',t) or [''])[0],(re.search(r'"videoDetails":.{0,120}',t) or [''])[0]])
  on=d and '"isLive":true' in t
  return [k,d[1] if on else '']
def one(x):
  n,u=x
  try:
    if n in AF:
      q,rx=AF[n]
      if q[0]=='@': u='https://www.youtube.com/'+q+'/live'
      else:
        t=gg('https://www.youtube.com/results?sp=EgIQAg%253D%253D&search_query='+quote(q));u=''
        for b in t.split('"channelRenderer":{')[1:]:
          m=re.match(r'"channelId":"(UC[\w-]{22})","title":\{"simpleText":"([^"]*)"',b)
          if m and re.search(rx,m[2],re.I) and 'BADGE_STYLE_TYPE_VERIFIED' in b: u='https://www.youtube.com/channel/'+m[1]+'/live';print(n,'->',m[2]);break
        if not u: print(n,'introuvable');return
    z=live(u)
    if z[0]: LV[n]=z
    else: KO.append('vide '+n[-25:]+' '+DB.get(u,''))
  except Exception as e: KO.append(n[-30:]+' '+repr(e)[:80])
try: L=g('https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8').split('\n')
except Exception as e: L=[];KO.append('liste '+repr(e)[:80])
J=[(u,u) for u in {u.strip() for u in L if re.match(r'https://(www\.)?youtu',u)}];random.shuffle(J)
# d'abord les chaines en francais et celles qui manquent encore
J=[(n,'') for n in AF]+sorted(J,key=lambda x:(not re.search(r'FRANCE24/|euronewsfr|africanews|tv5',x[0],re.I),x[0] in LV))
with P(3) as p: list(p.map(one,J))
C+=[LV[n][0][2:] for n in AF if n in LV and LV[n][0][2:] not in C]
KO.append('faits %d en %ds'%(len(J),time.time()-T0));print(len(LV),'chaines tele,',sum(1 for v in LV.values() if v[1]),'en direct')
V={v['id']:v for v in old('videos.json',[])}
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
os.makedirs('o');json.dump(L,open('o/videos.json','w'),ensure_ascii=False);json.dump(LV,open('o/lives.json','w'),ensure_ascii=False);json.dump({k:KO.count(k) for k in set(KO)},open('o/debug.json','w'));print(n,'chaines',len(L),'videos')
subprocess.run('cd o && git init -qb videos && git add . && git -c user.name=robot -c user.email=robot@users.noreply.github.com commit -qm videos && git push -qf "https://x-access-token:$T@github.com/$R.git" videos',shell=True,check=True)
