"""Public-only repository activity. No personal contribution claims or private data."""
import datetime as dt
import collections
import json
import math
import re
import urllib.request
import urllib.error
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
cfg=json.loads((ROOT/'config.json').read_text())
owner=cfg['owner']
def get(path):
    url='https://api.github.com/'+path
    req=urllib.request.Request(url,headers={'User-Agent':'catto-public-index','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req,timeout=25) as res:return json.load(res)
today=dt.datetime.now(dt.timezone.utc).date()
end=today-dt.timedelta(days=(today.weekday()+1)%7)+dt.timedelta(days=6)
# The grid ends on the Sunday of the current week.
end=today+dt.timedelta(days=6-today.weekday())
start=end-dt.timedelta(days=83)
repos=[]
for page in range(1,11):
    batch=get(f'users/{owner}/repos?type=owner&per_page=100&page={page}')
    if not isinstance(batch,list):raise ValueError('Repository listing unavailable')
    repos.extend(batch)
    if len(batch)<100:break
else:raise ValueError('Repository listing exceeds configured pagination')
public={r['name']:r for r in repos if not r['private'] and not r['archived'] and r['name'].lower()!=owner.lower()}
projects=[]
for p in cfg['projects']:
    r=public.get(p['repo'])
    if not r:continue
    try: rows=get(f'repos/{owner}/{p["repo"]}/commits?per_page=100')
    except urllib.error.HTTPError as e:
        if e.code==409:rows=[]
        else:raise
    cs=[{'sha':c['sha'],'date':c['commit']['committer']['date'][:10]} for c in rows if re.fullmatch('[a-f0-9]{40}',c['sha'])]
    projects.append(dict(p,commits=cs,language=r.get('language'),stars=r['stargazers_count'],forks=r['forks_count']))
counts=collections.Counter()
seen=set()
for p in projects:
    for c in p['commits']:
        if c['sha'] in seen:continue
        seen.add(c['sha'])
        if start.isoformat()<=c['date']<=today.isoformat():counts[c['date']]+=1
ranked=sorted(projects,key=lambda p:len(p['commits']),reverse=True)
langs=collections.Counter(p['language'] for p in projects if p['language'])
stars=sum(p['stars'] for p in projects); forks=sum(p['forks'] for p in projects)
total=sum(counts.values()); active=len(counts)
themes={
'dark':('#090909','#111111','#242424','#ededed','#999999','#777777','#4b9b59','#202420',['#17351e','#22542d','#387a43','#65ab69'],['#d28b67','#d9c16a','#75a3cf','#a0bb85']),
'light':('#ffffff','#f6f6f6','#dedede','#222222','#646464','#777777','#377b42','#e4e9e4',['#c0e0c2','#8fc593','#5b9e61','#31743a'],['#b35d35','#a78d35','#487cab','#64844a'])}
def t(x,y,s,z,c,w=400,extra='',mono=False):
    font='Consolas,Menlo,monospace' if mono else 'Arial,Helvetica,sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{z}" font-weight="{w}" fill="{c}" {extra}>{escape(str(s))}</text>'
def m(x,y,s,z,c,extra=''):return t(x,y,s,z,c,400,extra,True)
def date_at(i):return (start+dt.timedelta(days=i)).isoformat()
def write(name,w,h,b):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
    ET.fromstring(s)
    (ROOT/'assets'/name).write_text(s,encoding='utf-8')
for theme,(bg,panel,edge,fg,sub,mut,accent,zero,heat,colors) in themes.items():
    def box(h):return f'<rect x=".5" y=".5" width="899" height="{h-1}" rx="10" fill="{panel}" stroke="{edge}"/>'
    def pv(n):return zero if not n else heat[0 if n<5 else 1 if n<15 else 2 if n<30 else 3]
    b=box(344)+m(22,27,'01 / PUBLIC CODE',11,sub)+m(878,27,'REPOSITORY ACTIVITY · '+today.isoformat(),10,sub,'text-anchor="end"')+f'<path d="M22 41H878" stroke="{edge}"/>'
    for i,(x,n,label) in enumerate([(22,len(public),'PUBLIC REPOS'),(310,total,'OBSERVED COMMITS'),(596,active,'ACTIVE SAMPLE DAYS')]):
        b+=t(x,96,n,44,fg,750,'letter-spacing="-2"')+m(x,115,label,10,sub)
        if i<2:b+=f'<path d="M{x+265} 57V119" stroke="{edge}"/>'
    b+=f'<path d="M22 134H878" stroke="{edge}"/>'+m(22,157,'DAILY COMMIT DENSITY / 12 WEEKS',10,sub)+m(582,157,'REPO HISTORY / LAST ≤100',10,sub)
    for j in (0,4,8):b+=m(70+j*40,176,date_at(j*7)[5:],9,mut)
    for d,label in enumerate(['MON','','WED','','FRI','','SUN']):
        b+=m(22,191+d*18,label,9,sub)
        for w in range(12):
            day=date_at(w*7+d);n=counts[day]
            b+=f'<rect x="{70+w*40}" y="{181+d*18}" width="34" height="13" rx="2" fill="{pv(n)}"><title>{day}: {n} observed commits</title></rect>'
    # Counter indexing adds zero entries, so active is captured before rendering.
    maxrepo=max([len(p['commits']) for p in ranked]+[1])
    for i,p in enumerate(ranked[:4]):
        y=188+i*31;n=len(p['commits'])
        b+=t(582,y,p['title'],13,fg,650)+m(875,y,n,12,fg,'text-anchor="end"')
        b+=f'<rect x="582" y="{y+7}" width="293" height="5" rx="2.5" fill="{zero}"/><rect x="582" y="{y+7}" width="{293*n/maxrepo:.2f}" height="5" rx="2.5" fill="{accent}"/>'
    b+=m(22,321,'0',10,sub)
    for i,c in enumerate([zero]+heat):b+=f'<rect x="{42+i*16}" y="310" width="12" height="12" rx="2" fill="{c}"/>'
    b+=m(128,321,'30+',10,sub)+m(878,321,f'SAMPLE: {len(projects)} PUBLIC REPOS · NOT PERSONAL CONTRIBUTION TOTAL',9,sub,'text-anchor="end"')
    write(f'telemetry-{theme}.svg',900,344,b)
    b=box(360)+m(22,26,'COMMIT TERRAIN / 12 WEEKS',11,sub)+m(878,26,'HEIGHT = OBSERVED COMMITS / DAY',10,sub,'text-anchor="end"')+f'<path d="M22 40H878" stroke="{edge}"/>'
    for w,d in sorted(((w,d) for w in range(12) for d in range(7)),key=lambda a:sum(a)):
        n=counts[date_at(w*7+d)]; x=337+(w-d)*25;y=125+(w+d)*12;z=min(104,math.sqrt(n)*12)
        if z:
            b+=f'<path d="M{x-23} {y-z+11}l23 11v{z}l-23-11z" fill="{heat[0 if n<15 else 1]}" stroke="{bg}" stroke-width=".5"/><path d="M{x} {y-z+22}l23-11v{z}l-23 11z" fill="{heat[1 if n<15 else 2]}" stroke="{bg}" stroke-width=".5"/>'
        b+=f'<path d="M{x} {y-z}l23 11-23 11-23-11z" fill="{pv(n)}" stroke="{bg}" stroke-width=".75"/>'
    b+=m(22,66,'WEEK 01 → 12',10,sub)+t(22,105,'Activity',29,fg,700)+m(22,126,f'{total} observed commits',11,sub)+m(22,145,f'{active} active days',11,sub)+m(878,337,f'PUBLIC SAMPLE / {start} → {today}',10,sub,'text-anchor="end"')
    write(f'terrain-{theme}.svg',900,360,b)
    b=box(162)+m(20,24,'02 / CODE BREAKDOWN',11,sub)+m(880,24,'PRIMARY LANGUAGE / SELECTED REPOS',10,sub,'text-anchor="end"')+f'<path d="M20 37H880M615 50V145" stroke="{edge}"/>'
    entries=langs.most_common(3); other=sum(langs.values())-sum(n for _,n in entries)
    if other:entries.append(('Other',other))
    elif len(langs)==4:entries=langs.most_common(4)
    x=20
    for i,(label,n) in enumerate(entries):
        width=572*n/max(sum(langs.values()),1)
        b+=f'<rect x="{x:.2f}" y="54" width="{max(0,width-3):.2f}" height="24" rx="3" fill="{colors[i]}"/>'
        x+=width;xx=20+(i%2)*285;yy=103+(i//2)*26
        b+=f'<circle cx="{xx+5}" cy="{yy-4}" r="4" fill="{colors[i]}"/>'+t(xx+16,yy,label,12,fg,600)+m(xx+224,yy,f'{n} repos',10,sub,'text-anchor="end"')
    if not entries:b+=m(20,72,'No primary languages reported',11,sub)
    b+=t(636,85,stars,32,fg,750)+m(638,104,'STARS',10,sub)+t(760,85,forks,32,fg,750)+m(762,104,'FORKS',10,sub)+m(638,137,f'{len(projects)} SELECTED PUBLIC REPOS',9,mut)
    write(f'metrics-{theme}.svg',900,162,b)
    # Separate compact cards; no common enclosing dashboard.
    def card(w,h):
        return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="6" fill="{panel}" stroke="{edge}"/>'
    stats=[
        ('repos',len(public),'Public repositories','M3 3h11v13H3zM6 6h5M6 9h5'),
        ('commits',total,'Observed commits','M2 8h4m6 0h4M9 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8'),
        ('days',active,'Active sample days','M2 9h3l2-5 3 10 2-5h4'),
        ('stars',stars,'Stars · sampled repos','M9 2l2 5h5l-4 3 2 5-5-3-5 3 2-5-4-3h5z')]
    for key,n,label,path in stats:
        b=card(218,78)+f'<g transform="translate(13 12)" fill="none" stroke="{sub}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></g>'+t(39,25,label,11,sub,500)+t(14,62,n,29,fg,700)
        write(f'stat-{key}-{theme}.svg',218,78,b)
    b=card(444,166)+t(14,23,'Activity',15,fg,650)+t(429,23,'12 weeks',11,sub,400,'text-anchor="end"')
    for w in range(12):
        if w%3==0:b+=t(44+w*30,42,date_at(w*7)[5:],9,sub)
        for day in range(7):
            date=date_at(w*7+day); n=counts.get(date,0)
            b+=f'<rect x="{44+w*30}" y="{49+day*12}" width="27" height="9" rx="1.5" fill="{pv(n)}"><title>{date}: {n} observed commits</title></rect>'
    for i,label in [(0,'M'),(2,'W'),(4,'F'),(6,'S')]:b+=t(18,57+i*12,label,10,sub)
    b+=t(14,151,'Sampled repository commits',10,sub)+t(321,151,'Less',9,sub)
    for i,c in enumerate([zero]+heat):b+=f'<rect x="{348+i*12}" y="143" width="9" height="9" rx="1" fill="{c}"/>'
    b+=t(432,151,'More',9,sub,400,'text-anchor="end"')
    write(f'compact-activity-{theme}.svg',444,166,b)
    b=card(444,166)+t(14,23,'Languages',15,fg,650)+t(430,23,'By repository',11,sub,400,'text-anchor="end"')
    entries=langs.most_common(4)
    if len(langs)>4: entries=langs.most_common(3)+[('Other',sum(langs.values())-sum(n for _,n in langs.most_common(3)))]
    x=15; den=max(1,sum(langs.values()))
    for i,(label,n) in enumerate(entries):
        width=414*n/den
        b+=f'<rect x="{x:.2f}" y="42" width="{max(0,width-3):.2f}" height="11" rx="2" fill="{colors[i]}"/>'
        x+=width;y=76+i*22
        b+=f'<circle cx="20" cy="{y-4}" r="4" fill="{colors[i]}"/>'+t(32,y,label,12,fg,500)+t(429,y,f'{n} repos',11,sub,400,'text-anchor="end"')
    if not entries:b+=t(14,80,'No primary languages reported',12,sub)
    write(f'compact-languages-{theme}.svg',444,166,b)

snapshot={'as_of':today.isoformat(),'public_repositories':len(public),'projects':projects,'languages':dict(langs),'stars':stars,'forks':forks,'language_basis':'Primary languages of selected public repositories','artists':cfg['artists']}
(ROOT/'data/metrics.json').write_text(json.dumps(snapshot,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
for path in (ROOT/'assets').glob('*.svg'):ET.parse(path)
