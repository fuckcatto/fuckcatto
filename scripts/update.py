"""Generate public profile cards. No comment bodies, usernames or private data."""
import os,json,re,urllib.request,urllib.parse
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree
ROOT=Path(__file__).resolve().parents[1]
config=json.loads((ROOT/'config.json').read_text())
snap=json.loads((ROOT/'data/snapshot.json').read_text())
def fetch(url, github=False):
    headers={'User-Agent':'catto-profile','Accept':'application/json'}
    if github and os.getenv('GH_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    req=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(req,timeout=20) as r: return json.load(r)
def gh(path): return fetch('https://api.github.com/'+path,True)
owner=config['owner']
for h in snap['projects']:
    repo=h['repo']
    result=gh(f'repos/{owner}/{repo}/commits?per_page=12')
    h['commits']=[{'sha':c['sha'],'date':c['commit']['committer']['date'][:10],'message':c['commit']['message'].splitlines()[0][:200]} for c in result if re.fullmatch('[a-f0-9]{40}',c['sha'])]
    if not h['commits']: raise ValueError('Empty commit result')
issue=gh(f"repos/{owner}/{config['repo']}/issues/{config['guestbook']}")
snap['guestbook']={'comments':int(issue['comments']),'reactions':{k:int(issue.get('reactions',{}).get(k,0)) for k in ['+1','heart','rocket']}}
# Optional explicit opt-in: seven-day artist rankings only, not a live activity feed.
user=os.environ.get('LASTFM_USERNAME','').strip()
key=os.environ.get('LASTFM_API_KEY','').strip()
if user and key:
    try:
        params=urllib.parse.urlencode({'method':'user.gettopartists','user':user,'api_key':key,'format':'json','period':'7day','limit':'3'})
        result=fetch('https://ws.audioscrobbler.com/2.0/?'+params)
        snap['music']=[str(a['name'])[:60] for a in result['topartists']['artist']][:3]
    except Exception:
        print('Music data unavailable; keeping curated picks.')
        snap['music']=None
else:
    snap['music']=None
def mono(x,y,s,z,c,extra=''):
    return f'<text x="{x}" y="{y}" font-family="Consolas,Menlo,monospace" font-size="{z}" fill="{c}" {extra}>{escape(str(s))}</text>'
def txt(x,y,s,z,c,w=700):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{z}" fill="{c}" font-weight="{w}">{escape(str(s))}</text>'
def start(w,h,bg,line):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>@media(prefers-reduced-motion:reduce){{.motion{{display:none}}}}</style><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13" fill="{bg}" stroke="{line}"/><path d="M1 31H{w-1}" stroke="{line}"/>'
def write(name,s):
    s+='</svg>'
    ElementTree.fromstring(s)
    (ROOT/'assets'/name).write_text(s,encoding='utf-8')
g=snap['guestbook']; r=g['reactions']; total=sum(r.values())
# Community chooses one shared mascot state through native reactions.
mode=max(r,key=r.get) if total else None
state={'+1':'WAVING','heart':'HEART MODE','rocket':'LAUNCH MODE',None:'IDLE'}[mode]
for theme,bg,panel,ink,mut,line,accent,shade,cat,eye in [
    ('dark','#111113','#19191c','#f2efeb','#9e9b9e','#353438','#ff5e77','#29272c','#efeeeb','#161518'),
    ('light','#f3f1ed','#fffdf9','#212025','#69656c','#d7d2d0','#c52c53','#e7e1de','#27242a','#f3f1ed')]:
    a=start(900,180,bg,line)+mono(20,20,'PUBLIC CODE / LAST 12 COMMITS',11,ink)+mono(880,20,'LATEST →',10,mut,'text-anchor="end"')
    for i,h in enumerate(snap['projects']):
        y=59+i*40
        a+=txt(20,y+5,h['title'],17,ink)+f'<path d="M180 {y}H638" stroke="{line}"/>'
        for j,c in enumerate(reversed(h['commits'])):
            x=182+j*41
            fill=accent if j==len(h['commits'])-1 else mut
            a+=f'<rect x="{x}" y="{y-5}" width="10" height="10" rx="2" fill="{fill}"/>'
        a+=mono(665,y+4,h['commits'][0]['sha'][:7],11,accent)+mono(879,y+4,h['commits'][0]['date'],11,mut,'text-anchor="end"')
    write(f'activity-{theme}.svg',a)
    # Preserve original mascot artwork and change its community animation.
    path=ROOT/'assets'/f'guest-{theme}.svg'
    original=path.read_text(encoding='utf-8')
    # A stable template is stored separately; regeneration is deterministic.
    template=(ROOT/'templates'/f'guest-{theme}.svg').read_text(encoding='utf-8')
    guest=template.replace('0 NOTES',f"{g['comments']} NOTES").replace('0 REACTIONS',f'{total} REACTIONS').replace('REACT TO CHANGE CATTO',state+' / REACT TO CHANGE')
    effect=''
    if mode=='heart':
        effect=f'<g fill="{accent}"><path d="M-9-2Q-9-12 0-6Q9-12 9-2L0 8Z"/><animateMotion path="M725 63 L749 40 L767 36" dur="2s" repeatCount="indefinite"/></g>'
    elif mode=='rocket':
        effect=f'<g fill="{accent}"><path d="M-5 7L0-8L5 7L0 3Z"/><animateMotion path="M745 100 L764 60 L786 38" dur="2s" repeatCount="indefinite"/></g>'
    elif mode=='+1':
        effect=f'<g stroke="{accent}" stroke-width="2" fill="none"><path d="M0-8L7 0L0 8M8-8L15 0L8 8"><animate attributeName="opacity" values=".1;1;.1" dur="1.6s" repeatCount="indefinite"/></path></g>'
        effect=f'<g transform="translate(749 61)">{effect}</g>'
    guest=guest.replace('</svg>',f'<g class="motion">{effect}</g></svg>')
    ElementTree.fromstring(guest); path.write_text(guest,encoding='utf-8')
    music=(ROOT/'templates'/f'music-{theme}.svg').read_text(encoding='utf-8')
    if snap['music']:
        music=music.replace('MUSIC / CURATED ARTISTS','MUSIC / WEEKLY TOP ARTISTS').replace('NOT LIVE PLAYBACK','7-DAY RANKING / OPT-IN')
        for old,new in zip(config['artists'],snap['music']):
            music=music.replace('>'+escape(old)+'<','>'+escape(new[:20])+'<')
    ElementTree.fromstring(music)
    (ROOT/'assets'/f'music-{theme}.svg').write_text(music,encoding='utf-8')
latest=' · '.join(f"[{h['title']} · {h['commits'][0]['sha'][:7]}](https://github.com/{owner}/{h['repo']}/commit/{h['commits'][0]['sha']})" for h in snap['projects'])
def replace(path,tag,body):
    text=path.read_text(encoding='utf-8')
    text,n=re.subn(r'<!-- '+tag+r':begin -->.*?<!-- '+tag+r':end -->',lambda m:f'<!-- {tag}:begin -->\n{body}\n<!-- {tag}:end -->',text,flags=re.S)
    if n!=1: raise ValueError('Missing or duplicate marker: '+tag)
    path.write_text(text,encoding='utf-8')
replace(ROOT/'README.md','latest','<sub>'+latest+'</sub>')
# Only names are included. HTML escaping prevents injection by remote artist strings.
music_note='<sub>Curated picks, not a live listening history.</sub>'
if snap['music']:
    music_note='<sub>Optional weekly music ranking: '+' · '.join(escape(a) for a in snap['music'])+'. No live playback or timestamps.</sub>'
for filename in ['README.md','music.md']:
    replace(ROOT/filename,'music',music_note)
(ROOT/'data/snapshot.json').write_text(json.dumps(snap,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
for path in (ROOT/'assets').glob('*.svg'): ElementTree.parse(path)
