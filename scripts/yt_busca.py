#!/usr/bin/env python3
# Busca no YouTube por termos e/ou envios recentes de canais (só leitura, chave da API). Env: K, T, D, N, C, RG, LG, OR. Saída out/busca/<N>/r.json
import os, json, urllib.request, urllib.parse
K=os.environ['K']; out=[]; ids=set()
def get(u,p):
    p['key']=K; return json.load(urllib.request.urlopen(u+'?'+urllib.parse.urlencode(p),timeout=30))
for t in [x.strip() for x in os.environ['T'].split(';') if x.strip()]:
    r=get('https://www.googleapis.com/youtube/v3/search',dict(part='snippet',q=t,type='video',maxResults=25,order=os.environ.get('OR') or 'relevance',publishedAfter=os.environ['D']+'T00:00:00Z',regionCode=os.environ.get('RG') or 'US',relevanceLanguage=os.environ.get('LG') or 'en'))
    for it in r.get('items',[]):
        v=it['id']['videoId']; s=it['snippet']
        out.append(dict(q=t,id=v,canal=s['channelTitle'],cid=s['channelId'],titulo=s['title'],data=s['publishedAt'][:16])); ids.add(v)
for c in [x.strip() for x in os.environ.get('C','').split(';') if x.strip()]:
    r=get('https://www.googleapis.com/youtube/v3/search',dict(part='snippet',q=c,type='channel',maxResults=1))
    if not r.get('items'): continue
    cid=r['items'][0]['id']['channelId']; cn=r['items'][0]['snippet']['title']
    up='UU'+cid[2:]; tok=None
    for _ in range(4):
        p=dict(part='snippet',playlistId=up,maxResults=50)
        if tok: p['pageToken']=tok
        try: r=get('https://www.googleapis.com/youtube/v3/playlistItems',p)
        except Exception as e: print('erro num canal:', type(e).__name__); break
        stop=False
        for it in r.get('items',[]):
            s_=it['snippet']; d=s_['publishedAt'][:10]
            if d<os.environ['D']: stop=True; break
            v=s_['resourceId']['videoId']; out.append(dict(q='canal:'+c,id=v,canal=cn,cid=cid,titulo=s_['title'],data=s_['publishedAt'][:16])); ids.add(v)
        tok=r.get('nextPageToken')
        if stop or not tok: break
det={}
L=list(ids)
for i in range(0,len(L),50):
    r=get('https://www.googleapis.com/youtube/v3/videos',dict(part='contentDetails,statistics',id=','.join(L[i:i+50])))
    for it in r.get('items',[]): det[it['id']]=(it['contentDetails']['duration'],it['statistics'].get('viewCount'))
for o in out: o['dur'],o['views']=det.get(o['id'],(None,None))
json.dump(out,open(f"out/busca/{os.environ['N']}/r.json",'w'),ensure_ascii=False,indent=0)
print("resultados:", len(out))
