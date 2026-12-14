"""Generate independent compact dashboard cards from the public snapshot."""
import datetime as dt
import json
import math
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'data/metrics.json').read_text())
today=dt.date.fromisoformat(data['as_of'])
end=today+dt.timedelta(days=6-today.weekday())
start=end-dt.timedelta(days=363)
days=Counter()
seen=set()
for p in data['projects']:
    for c in p['commits']:
        if c['sha'] in seen:continue
        seen.add(c['sha'])
        if start.isoformat()<=c['date']<=today.isoformat():days[c['date']]+=1
total=sum(days.values())
active=len(days)
langs=sorted(data['languages'].items(),key=lambda e:(-e[1],e[0]))
den=sum(n for _,n in langs)
entries=langs if len(langs)<=4 else langs[:3]+[('Other',sum(n for _,n in langs[3:]))]
themes={
'dark':('#0a0a0a','#111111','#252525','#ededed','#a1a1a1','#202520',['#18351f','#285632','#3e8046','#69ae70'],['#e28b63','#e8d073','#72a8d2','#a6b88b']),
'light':('#ffffff','#f6f6f6','#dedede','#222222','#606060','#e4e9e4',['#c0e0c2','#8fc593','#5b9e61','#31743a'],['#b35d35','#a78d35','#487cab','#64844a'])}
def t(x,y,s,z,c,w=400,ex=''):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{z}" font-weight="{w}" fill="{c}" {ex}>{escape(str(s))}</text>'
def write(name,w,h,b):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
    ET.fromstring(s)
    (ROOT/'assets'/name).write_text(s,encoding='utf-8')
def date_at(i):return start+dt.timedelta(days=i)
stats=[
('repos',data['public_repositories'],'Public repositories','M3 3h11v13H3zM6 6h5M6 9h5'),
('commits',total,'Sampled commits','M2 8h4m6 0h4M9 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8'),
('days',active,'Active sample days','M2 9h3l2-5 3 10 2-5h4'),
('stars',data['stars'],'Stars · sample','M9 2l2 5h5l-4 3 2 5-5-3-5 3 2-5-4-3h5z')]
for theme,(bg,panel,edge,fg,sub,zero,heat,colors) in themes.items():
    def frame(w,h):return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="5" fill="{panel}" stroke="{edge}"/>'
    for key,n,label,path in stats:
        b=frame(218,76)+f'<g transform="translate(101 9)" fill="none" stroke="{sub}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></g>'+t(109,46,n,25,fg,700,'text-anchor="middle"')+t(109,63,label,11,sub,500,'text-anchor="middle"')
        write(f'hub-stat-{key}-{theme}.svg',218,76,b)
    b=frame(900,145)+t(14,22,'Activity',15,fg,650)+t(886,22,f'{total} sampled commits · last 52 weeks',11,sub,400,'text-anchor="end"')
    for w in range(52):
        x=42+w*16.1;day=date_at(w*7)
        if w<50 and (w==0 or day.month!=date_at((w-1)*7).month):b+=t(x,39,day.strftime('%b'),10,sub)
        for dd in range(7):
            date=date_at(w*7+dd);n=days.get(date.isoformat(),0)
            fill='none' if date>today else zero if not n else heat[0 if n<5 else 1 if n<15 else 2 if n<30 else 3]
            b+=f'<rect x="{x:.1f}" y="{45+dd*11.4}" width="13.6" height="9" rx="1.5" fill="{fill}"><title>{date}: {n} sampled commits</title></rect>'
    for i,label in [(0,'Mon'),(2,'Wed'),(4,'Fri'),(6,'Sun')]:b+=t(12,52+i*11.4,label,9,sub)
    b+=t(14,134,'Public repo sample · up to 100 commits per repo',10,sub)+t(771,134,'Less',9,sub)
    for i,f in enumerate([zero]+heat):b+=f'<rect x="{795+i*12}" y="126" width="9" height="9" rx="1.5" fill="{f}"/>'
    b+=t(887,134,'More',9,sub,400,'text-anchor="end"')
    write(f'hub-activity-{theme}.svg',900,145,b)
    b=frame(444,140)+t(14,23,'Tech stack',15,fg,650)+t(14,43,'Primary languages in selected repositories',10,sub)
    x=14;y=56
    for i,(name,n) in enumerate(entries):
        w=30+len(name)*7
        if x+w>425:x=14;y+=31
        b+=f'<rect x="{x}" y="{y}" width="{w}" height="23" rx="11.5" fill="{bg}" stroke="{edge}"/><circle cx="{x+12}" cy="{y+11.5}" r="4" fill="{colors[i]}"/>'+t(x+22,y+15,name,11,fg,500)
        x+=w+7
    b+=t(14,124,f'{den} repositories with a reported primary language',10,sub)
    write(f'hub-tech-{theme}.svg',444,140,b)
    b=frame(444,140)+t(14,23,'Languages',15,fg,650)+t(430,23,'By repository',10,sub,400,'text-anchor="end"')
    circ=2*math.pi*39;offset=0
    b+=f'<circle cx="68" cy="85" r="39" fill="none" stroke="{zero}" stroke-width="11"/>'
    for i,(name,n) in enumerate(entries):
        span=n/max(den,1)*circ
        b+=f'<circle cx="68" cy="85" r="39" fill="none" stroke="{colors[i]}" stroke-width="11" stroke-dasharray="{max(0,span-1.8):.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 68 85)"/>'
        offset+=span;y=51+i*23
        b+=f'<circle cx="138" cy="{y-4}" r="4" fill="{colors[i]}"/>'+t(150,y,name,12,fg,500)+t(430,y,f'{round(n/max(den,1)*100)}%',11,sub,400,'text-anchor="end"')
    b+=t(68,83,len(langs),20,fg,700,'text-anchor="middle"')+t(68,98,'languages',9,sub,400,'text-anchor="middle"')
    write(f'hub-languages-{theme}.svg',444,140,b)
