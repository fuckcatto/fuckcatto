"""Refresh public commit cards and optional weekly music picks. No guestbook or visitor tracking."""
import json,os,re,urllib.request,urllib.parse
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
cfg=json.loads((ROOT/'config.json').read_text())
owner=cfg['owner']
def fetch(url):
    headers={'User-Agent':'catto-profile','Accept':'application/json'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=20) as r: return json.load(r)
data=[]
for p in cfg['projects']:
    result=fetch(f'https://api.github.com/repos/{owner}/{p["repo"]}/commits?per_page=12')
    commits=[{'sha':c['sha'],'date':c['commit']['committer']['date'][:10],'message':c['commit']['message'].splitlines()[0][:200]} for c in result if re.fullmatch('[a-f0-9]{40}',c['sha'])]
    if not commits: raise ValueError('Empty commit history')
    data.append(dict(p,commits=commits))
colors={'dark':('#0d1117','#161b22','#30363d','#f0f3f6','#9198a1'),'light':('#ffffff','#f6f8fa','#d0d7de','#20242a','#59636e')}
def mono(x,y,s,z,c,extra=''): return f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" font-family="Consolas,monospace" {extra}>{escape(str(s))}</text>'
def txt(x,y,s,z,c,w=400): return f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" font-weight="{w}" font-family="Arial,Helvetica,sans-serif">{escape(str(s))}</text>'
def panel(w,h,surface,border,r=10): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="{surface}" stroke="{border}"/>'
def write(name,content):
    ET.fromstring(content)
    (ROOT/'assets'/name).write_text(content,encoding='utf-8')
def pic(stem,alt,width='32.5%'):
    a=escape(alt,{'\"':'&quot;'})
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{stem}-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/{stem}-light.svg"><img src="assets/{stem}-dark.svg" alt="{a}" width="{width}"></picture>'
def linked(url,body):
    safe=escape(url,{'"':'&quot;'})
    return f'<a href="{safe}">{body}</a>'
def row(items): return '<p align="center">'+' '.join(items)+'</p>'
for theme,(bg,surface,border,fg,sub) in colors.items():
    a=panel(900,166,surface,border)+mono(17,24,'RECENT CODE / SELECTED PUBLIC REPOSITORIES',11,sub)
    for i,h in enumerate(data):
        y=55+i*39
        a+=txt(18,y+5,h['title'],15,fg,650)+f'<path d="M170 {y}H588" stroke="{border}"/>'
        for j,c in enumerate(reversed(h['commits'])):
            x=173+j*37; last=j==len(h['commits'])-1
            a+=f'<circle cx="{x}" cy="{y}" r="{5 if last else 3.5}" fill="{fg if last else sub}"/>'
        a+=mono(625,y+4,h['commits'][0]['sha'][:7],12,fg)+mono(880,y+4,h['commits'][0]['date'],11,sub,'text-anchor="end"')
        revision=panel(288,50,surface,border,8)+txt(13,21,h['title'],12,fg,700)+mono(13,37,h['commits'][0]['sha'][:7],11,sub)+f'<path d="M258 25l9-9m-8 0h8v8" fill="none" stroke="{sub}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        write(f"revision-{h['repo']}-{theme}.svg",revision+'</svg>')
    write(f'activity-{theme}.svg',a+'</svg>')
# Last.fm is optional, deliberately aggregated to a weekly ranking rather than real-time listening.
artists=cfg['artists']; connected=False
u=os.getenv('LASTFM_USERNAME','').strip(); k=os.getenv('LASTFM_API_KEY','').strip()
if u and k:
    try:
        args=urllib.parse.urlencode({'method':'user.gettopartists','user':u,'api_key':k,'format':'json','period':'7day','limit':'3'})
        result=fetch('https://ws.audioscrobbler.com/2.0/?'+args)
        names=[str(x['name'])[:100] for x in result['topartists']['artist']][:3]
        if len(names)==3 and all(names):
            artists=[{'name':n,'url':'https://open.spotify.com/search/'+urllib.parse.quote(n,safe='')} for n in names]
            connected=True
    except Exception:
        print('Music unavailable; using curated artists.')
for i,a in enumerate(artists):
    for theme in colors:
        template=(ROOT/'templates'/f'music-{i}-{theme}.svg').read_text(encoding='utf-8')
        if connected:
            template=template.replace('>'+escape(cfg['artists'][i]['name'])+'<','>'+escape(a['name'][:15])+'<').replace('SPOTIFY ↗','WEEKLY TOP ↗')
        write(f'music-{i}-{theme}.svg',template)
path=ROOT/'README.md'; readme=path.read_text(encoding='utf-8')
def replace(tag,body):
    global readme
    readme,n=re.subn(r'<!-- '+tag+r':begin -->.*?<!-- '+tag+r':end -->',lambda m:f'<!-- {tag}:begin -->\n{body}\n<!-- {tag}:end -->',readme,flags=re.S)
    if n!=1: raise ValueError('Invalid marker '+tag)
replace('music',row([linked(a['url'],pic(f'music-{i}',a['name']+' on Spotify')) for i,a in enumerate(artists)]))
replace('revisions',row([linked(f'https://github.com/{owner}/{h["repo"]}/commit/{h["commits"][0]["sha"]}',pic('revision-'+h['repo'],h['title']+' latest commit')) for h in data]))
path.write_text(readme,encoding='utf-8')
(ROOT/'data/snapshot.json').write_text(json.dumps({'projects':data,'music':[a['name'] for a in artists] if connected else None},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for p in (ROOT/'assets').glob('*.svg'): ET.parse(p)
