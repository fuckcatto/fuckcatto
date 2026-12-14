"""Public-only, dependency-free SVG feature generator; run from repository root."""
import argparse, datetime as dt, json, math, os, re, urllib.request, urllib.error
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/living.json'; OUT=ROOT/'assets/living'; OUT.mkdir(parents=True,exist_ok=True)
OWNER='fuckcatto'
FEATURED={'nothing':'nothing.','resona':'Resona','Frame-ascii':'frame/'}
SAMPLE=['Frame-ascii','softreset','Soundmap','formline','kyro','app','bs-idk','quiet','resona','nothing']
MARK='M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656'
THEMES={'dark':('#1a1c20','#30333a','#eeeff1','#a0a4ad','#30343a','#59bd80'),'light':('#f9f5ec','#d0c7b8','#282724','#71695e','#e4e0d8','#377b42')}
COLORS=['#da956e','#d8bf69','#78a7d5','#a1b987','#b5a3d0']
def get(path):
    req=urllib.request.Request('https://api.github.com/'+path,headers={'User-Agent':'catto-public-profile','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req,timeout=25) as f:return json.load(f)
def refresh():
    repos=[]
    for page in range(1,11):
        batch=get(f'users/{OWNER}/repos?type=owner&per_page=100&page={page}');repos+=batch
        if len(batch)<100:break
    else:raise RuntimeError('Repository listing truncated')
    public={r['name']:r for r in repos if not r['private'] and not r['archived'] and r['name'].lower()!=OWNER}
    seen=set();counts=Counter();langs=Counter();releases={};changes=[]
    for name in SAMPLE:
        if name not in public:continue
        meta=public[name]
        if meta.get('language'):langs[meta['language']]+=1
        try: commits=get(f'repos/{OWNER}/{name}/commits?per_page=100')
        except urllib.error.HTTPError as e:
            if e.code!=409:raise
            commits=[]
        for c in commits:
            sha=c['sha']; day=c['commit']['committer']['date'][:10]
            if sha not in seen:seen.add(sha);counts[day]+=1
        if name in FEATURED:
            rs=get(f'repos/{OWNER}/{name}/releases?per_page=100')
            published=[r for r in rs if not r['draft']]
            stable=next((r for r in published if not r['prerelease']),None)
            rel=stable or (published[0] if published else None)
            releases[name]={'label':('Pre-release ' if rel['prerelease'] else '')+rel['tag_name'] if rel else 'No published release','url':rel['html_url'] if rel else f'https://github.com/{OWNER}/{name}/releases'}
            for c in commits[:2]:
                msg=c['commit']['message'].splitlines()[0][:100]
                changes.append({'repo':name,'title':FEATURED[name],'date':c['commit']['committer']['date'][:10],'sha':c['sha'],'message':msg})
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    changes=sorted(changes,key=lambda x:x['date'],reverse=True)[:3]
    return dict(as_of=today,public_repositories=len(public),counts=dict(counts),languages=dict(langs),releases=releases,changes=changes,code_change=code_details(changes[0] if changes else None))

def code_details(change):
    if not change:return None
    try:
        detail=get(f'repos/{OWNER}/{change["repo"]}/commits/{change["sha"]}')
        stats=detail['stats']; files=detail.get('files',[])
        ranked=sorted((f for f in files if f['additions']+f['deletions']>0),key=lambda f:-(f['additions']+f['deletions']))[:2]
        return dict(sha=change['sha'],additions=stats['additions'],deletions=stats['deletions'],file_count=len(files),files=[dict(path=f['filename'],additions=f['additions'],deletions=f['deletions']) for f in ranked])
    except (urllib.error.URLError,KeyError,ValueError,TimeoutError):
        return None

def shorten(value,n):
    value=str(value)
    return value if len(value)<=n else value[:n-1]+'…'

def generate_insights(data):
    changes=data.get('changes',[])[:3]
    extra=ROOT/'assets/extra';extra.mkdir(parents=True,exist_ok=True)
    for theme,(panel,edge,fg,muted,empty,green) in THEMES.items():
        red='#e47c82' if theme=='dark' else '#a83c43'
        b=card(820,148,panel,edge)+text(16,24,'Development replay',16,fg,700)+text(804,24,'Recent public commits · oldest first',11,muted,400,'text-anchor="end"')
        if changes:
            if len(changes)>1:b+=f'<path d="M21 51V{51+31*(len(changes)-1)}" stroke="{edge}" stroke-width="2"/>'
            for i,c in enumerate(reversed(changes)):
                y=51+i*31
                b+=f'<circle cx="21" cy="{y}" r="4" fill="{green if i==len(changes)-1 else muted}"/>'
                b+=text(35,y+4,c['date'][5:],12,muted)+text(83,y+4,c['title'],14,fg,700)+text(164,y+4,shorten(c['message'],68),14,fg)
        else:b+=text(16,62,'No recent public commits available.',14,muted)
        content=svg(820,148,b,'Development replay: recent public commits in chronological order')
        ET.fromstring(content);(extra/f'project-insights-{theme}.svg').write_text(content,encoding='utf-8')
        b=card(820,144,panel,edge)+text(16,24,'Code changes',16,fg,700)+text(804,24,'Latest public commit',11,muted,400,'text-anchor="end"')
        if changes:
            c=changes[0];info=data.get('code_change') or {}
            b+=text(16,49,c['title']+' · '+c['sha'][:7],13,muted,600)+text(16,70,shorten(c['message'],85),15,fg,600)
            if info.get('sha')==c['sha']:
                b+=text(804,48,'+'+str(info['additions']),13,green,700,'text-anchor="end"')
                b+=text(730,48,'−'+str(info['deletions']),13,red,700,'text-anchor="end"')
                b+=f'<path d="M16 83H804" stroke="{edge}"/>'
                for i,f in enumerate(info['files'][:2]):
                    y=103+i*22
                    b+=text(16,y,shorten(f['path'],72),13,muted)+text(730,y,'−'+str(f['deletions']),12,red,600,'text-anchor="end"')+text(804,y,'+'+str(f['additions']),12,green,600,'text-anchor="end"')
            else:b+=text(16,107,'Line counts unavailable · open commit for details',13,muted)
        else:b+=text(16,62,'No recent public commits available.',14,muted)
        content=svg(820,144,b,'Code changes: latest public commit and changed file line counts')
        ET.fromstring(content);(extra/f'change-insights-{theme}.svg').write_text(content,encoding='utf-8')

def code_snippet(data):
    body='<picture><source media="(prefers-color-scheme: dark)" srcset="assets/extra/change-insights-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/extra/change-insights-light.svg"><img src="assets/extra/change-insights-dark.svg" alt="Latest public commit and changed file line counts" width="100%"></picture>'
    changes=data.get('changes',[])
    if changes:
        c=changes[0];url=f'https://github.com/{OWNER}/{c["repo"]}/commit/{c["sha"]}'
        return f'<a href="{url}">{body}</a>'
    return body

def text(x,y,s,size,fill,weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(str(s))}</text>'
def svg(w,h,body,description):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(description)}</title><style>@media(prefers-reduced-motion:reduce){{.animated{{display:none}}}}@media(prefers-reduced-motion:no-preference){{.still{{display:none}}}}</style>{body}</svg>'
def save(name,content):
    ET.fromstring(content); (OUT/name).write_text(content,encoding='utf-8')
def card(w,h,panel,edge):return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="7" fill="{panel}" stroke="{edge}"/>'
def mark(x,y,size,color):return f'<path d="{MARK}" transform="translate({x} {y}) scale({size/16})" fill="{color}"/>'
def season_for(today):
    if today.strftime('%m-%d')==os.getenv('CATTO_CELEBRATION_DAY'):return 'birthday'
    return 'winter' if today.month in (12,1,2) else 'summer' if today.month in (6,7,8) else 'autumn' if today.month in (9,10,11) else 'plain'
def ambience(season,w=820,h=128,fg='#ffffff'):
    if season=='plain':return ''
    colors={'winter':['#b4cde4','#ffffff'],'birthday':['#ee7488','#efc86c','#9acbc2','#9cb3f3'],'autumn':['#b86135','#ca8c4e','#9a493b'],'summer':['#92b6c3']}[season]
    b=''; count={'winter':36,'birthday':28,'autumn':16,'summer':3}[season]
    if season=='summer':return ''
    for i in range(count):
        x=(i*97+29)%w;y=(i*47+13)%h; size=1.1+(i%4)*.45; c=colors[i%len(colors)]; dur=7+i%7*1.5; drift=8+(i%6)*3
        if season=='winter': shape=f'<circle r="{size:.2f}" fill="{c}"/>'; op=.19+(i%4)*.09
        elif season=='birthday':shape=f'<rect x="-1.5" y="-3" width="3" height="6" rx=".6" fill="{c}" transform="rotate({i*47%180})"/>';op=.55
        else:shape=f'<path d="M0 -4Q6 -3 3 2Q1 5 -3 3Q-5 -1 0 -4Z M-2 4L2 -2" fill="{c}" stroke="{c}" stroke-width=".4" transform="rotate({i*39%360})"/>';op=.48
        b+=f'<g class="animated" opacity="{op}" transform="translate({x} {y})">{shape}<animateTransform attributeName="transform" type="translate" values="{x} -8;{x+drift} {h+9}" begin="-{(i*.73)%dur:.2f}s" dur="{dur}s" repeatCount="indefinite"/></g>'
        b+=f'<g class="still" opacity="{op*.65:.2f}" transform="translate({x} {y})">{shape}</g>'
    return b
def accessory(season):
    if season=='winter':return '<g transform="rotate(-12 56 23)"><path d="M28 30Q34 4 57 5Q74 4 88 20L78 26Q69 13 64 16L70 30Z" fill="#c9474e"/><circle cx="88" cy="20" r="6" fill="#f5f1e9"/><rect x="26" y="27" width="48" height="8" rx="4" fill="#f5f1e9"/></g>'
    if season=='birthday':return '<g transform="rotate(-12 58 27)"><path d="M37 29L55 2L75 29Z" fill="#ffda36" stroke="#f8f4ff" stroke-width=".7"/><path d="M45 17l19 0M40 24h30" stroke="#e91e8d" stroke-width="3"/><circle cx="55" cy="3" r="4" fill="#ff49a9"/></g>'
    if season=='summer':return '<g transform="translate(0 1)" stroke="#343c44" stroke-width="1.5"><path d="M36 56h24q2 12-11 12t-13-12ZM66 56h24q0 12-12 12t-12-12Z" fill="#10151c"/><path d="M60 59q3-3 6 0M40 59l8-1M70 59l8-1" fill="none" stroke="#91bac8"/></g><g transform="translate(110 18)" stroke="#ffc64f" stroke-width="1.5" stroke-linecap="round"><circle r="5" fill="#ffc64f" stroke="none"/><path d="M0-9V-7M0 7V9M-9 0H-7M7 0H9M-6-6l1.4 1.4M6 6L4.6 4.6M-6 6l1.4-1.4M6-6L4.6-4.6" fill="none"/></g>'
    return ''
def generate(data, seasonal_date=None):
    today=dt.date.fromisoformat(data['as_of']); end=today+dt.timedelta(days=6-today.weekday()); start=end-dt.timedelta(days=55)
    dates=[start+dt.timedelta(days=i) for i in range(56)]
    counts=[data['counts'].get(d.isoformat(),0) if d<=today else 0 for d in dates]
    recent=sum(n for d,n in zip(dates,counts) if today-d<=dt.timedelta(days=6) and d<=today)
    pace=8 if recent>=15 else 12 if recent else 18
    season=season_for(seasonal_date or today)
    langs=sorted(data['languages'].items(),key=lambda x:(-x[1],x[0])); total=sum(v for _,v in langs)
    if len(langs)>5:langs=langs[:4]+[('Other',sum(v for _,v in langs[4:]))]
    for theme,(panel,edge,fg,muted,empty,green) in THEMES.items():
        # Exact mark, five animated render treatments, activity-based speed.
        defs=f'<defs><path id="mark" d="{MARK}"/><clipPath id="clip"><use href="#mark"/></clipPath><pattern id="dots" width=".48" height=".48" patternUnits="userSpaceOnUse"><circle cx=".24" cy=".24" r=".16" fill="{fg}"/></pattern><pattern id="lines" width="1" height=".65" patternUnits="userSpaceOnUse"><path d="M0 .2H1" stroke="{fg}" stroke-width=".32"/></pattern></defs>'
        ascii_art=''.join(f'<text x="0" y="{.6+y*.65:.2f}" font-family="monospace" font-size=".63" fill="{fg}">'+escape(''.join('.:+*#@'[(x*7+y*3+x*y)%6] for x in range(44)))+'</text>' for y in range(25))
        layers=[f'<use href="#mark" fill="{fg}"/>','<rect width="16" height="16" fill="url(#dots)" clip-path="url(#clip)"/>',f'<g clip-path="url(#clip)">{ascii_art}</g>','<rect width="16" height="16" fill="url(#lines)" clip-path="url(#clip)"/>',f'<use href="#mark" fill="none" stroke="{fg}" stroke-width=".22"/>']
        # Each mode is visible for part of the cycle; crossfade via SMIL, no scripts.
        anim=''
        for i,layer in enumerate(layers):
            vals=[1 if j%5==i else 0 for j in range(6)]
            anim+=f'<g opacity="{vals[0]}">{layer}<animate attributeName="opacity" values="'+ ';'.join(map(str,vals))+f'" keyTimes="0;.2;.4;.6;.8;1" dur="{pace}s" repeatCount="indefinite"/></g>'
        detail=accessory(season)
        body=defs+f'<g transform="translate(15 27) scale(6.125)"><g class="animated">{anim}</g><g class="still">{layers[0]}</g></g>'+detail
        save(f'mascot-{theme}.svg',svg(128,128,body,f'GitHub mark; {season} artwork; {recent} sampled commits in seven days'))
        save(f'ambience-{theme}.svg',svg(820,128,ambience(season),f'{season} ambient artwork'))
        # Native README header: background effects and mascot in one SVG image.
        hero=ambience(season)+text(16,62,'catto',44,fg,700)+text(119,62,'.',44,('#d28455' if theme=='dark' else '#9b4828') if season=='autumn' else ('#e05862' if theme=='dark' else '#b04442'),700)+text(18,84,'Building software & creative tools.',13,muted)+f'<svg x="676" y="0" width="128" height="128" viewBox="0 0 128 128">{body}</svg>'
        save(f'hero-{theme}.svg',svg(820,128,hero,f'catto. profile header, {season}'))
        # Animated proportional language bar, not falsely presented as byte share.
        b=card(360,126,panel,edge)+text(12,19,'Languages',13,fg,650)+text(348,19,'By repository',10,muted,400,'text-anchor="end"');x=12
        for i,(name,n) in enumerate(langs):
            width=336*n/max(1,total);color=COLORS[i];b+=f'<rect x="{x:.2f}" y="32" width="{max(0,width-2):.2f}" height="8" rx="2" fill="{color}"/>';x+=width
            xx=12+(i%2)*171;yy=59+(i//2)*19;b+=f'<circle cx="{xx+4}" cy="{yy-3.5}" r="3.5" fill="{color}"/>'+text(xx+12,yy,name,11,muted)+text(xx+155,yy,n,11,fg,500,'text-anchor="end"')
        b+=f'<rect class="animated" x="12" y="31" width="336" height="10" fill="{panel}"><animate attributeName="width" values="336;0" dur=".95s" fill="freeze"/><animate attributeName="x" values="12;348" dur=".95s" fill="freeze"/></rect>'
        b+=text(12,117,f'{total} repos with a primary language',10,muted)
        save(f'languages-{theme}.svg',svg(360,126,b,'Animated language proportions by sampled repository'))
        for i,c in enumerate(data['changes'][:3]):
            msg=c['message']; msg=msg[:65]+'…' if len(msg)>66 else msg
            b=card(820,49,panel,edge)+text(12,18,c['title'],12,fg,700)+text(807,18,c['date']+' · '+c['sha'][:7],10,muted,400,'text-anchor="end"')+text(12,35,msg,12,muted)+text(807,35,'↗',13,muted,400,'text-anchor="end"')
            save(f'change-{i}-{theme}.svg',svg(820,49,b,'Public commit: '+c['title']+' '+msg))
        for name,label in FEATURED.items():
            rel=data['releases'].get(name,{'label':'Not available'});status=rel['label'][:35]
            schedule=ROOT/'data/release-dates.json'
            if schedule.exists():
                launch=json.loads(schedule.read_text()).get(name)
                if launch:
                    days=(dt.date.fromisoformat(launch)-today).days
                    if days>=0:status='Launch today' if days==0 else f'Launch in {days} days'
            b=card(220,29,panel,edge)+text(9,19,label+' · '+status,10,fg,500)
            save(f'release-{name}-{theme}.svg',svg(220,29,b,label+' '+status))
    generate_insights(data)
    return dict(season=season,recent=recent,pace=pace,counts=counts,dates=[d.isoformat() for d in dates],total=sum(counts),active=sum(n>0 for n in counts))
def picture(stem,alt,width='100%'):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/{stem}-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/{stem}-light.svg"><img src="assets/living/{stem}-dark.svg" alt="{escape(alt, {chr(34):"&quot;"})}" width="{width}"></picture>'
def snippet(data):
    lines=[]
    for i,c in enumerate(data['changes'][:3]):
        url=f'https://github.com/{OWNER}/{c["repo"]}/commit/{c["sha"]}'
        lines.append(f'<a href="{url}">'+picture(f'change-{i}',c['title']+' public commit')+'</a>')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true');args=parser.parse_args()
    data=refresh() if args.refresh else json.loads(DATA.read_text()); state=generate(data,dt.datetime.now(dt.timezone.utc).date() if args.refresh else None);DATA.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n');(ROOT/'FEATURES.md').write_text(snippet(data));
    for readme in (ROOT/'README.md', ROOT/'index.html'):
        if not readme.exists():continue
        original=readme.read_text(encoding='utf-8')
        marker=r'<!-- living:begin -->.*?<!-- living:end -->'
        updated,n=re.subn(marker,lambda _: '<!-- living:begin -->\n'+snippet(data)+'<!-- living:end -->',original,flags=re.S)
        if n>1:raise ValueError('Duplicate living feature markers')
        updated,m=re.subn(r'<!-- code:begin -->.*?<!-- code:end -->',lambda _: '<!-- code:begin -->\n'+code_snippet(data)+'\n<!-- code:end -->',updated,flags=re.S)
        if m>1:raise ValueError('Duplicate code feature markers')
        if n or m:readme.write_text(updated,encoding='utf-8')
    (ROOT/'data/living-state.json').write_text(json.dumps(state,indent=2));print('Generated public features:',state['season'],state['recent'],'recent commits')
