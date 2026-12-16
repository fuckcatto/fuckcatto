import datetime, json, os, re, urllib.request, urllib.error
from pathlib import Path
p=Path('projects.html')
html=p.read_text()
rx=r'(<script id="catalog" type="application/json">\s*)(.*?)(\s*</script>)'
m=re.search(rx,html,re.S)
if not m: raise SystemExit('catalog missing')
items=json.loads(m[2]); allowed={'nothing','resona','Frame-ascii','devfront','geodex','softreset','formline','veil','kyro','Soundmap'}
if {x['id'] for x in items} != allowed: raise SystemExit('catalog outside explicit public allowlist')
def get(url):
    headers={'User-Agent':'catto-public-directory','Accept':'application/vnd.github+json'}
    if os.environ.get('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=20) as r: return json.load(r)
for item in items:
    u='https://api.github.com/repos/fuckcatto/'+item['id']
    meta=get(u)
    if meta.get('private') or meta.get('visibility')!='public': raise SystemExit('Refusing to publish nonpublic metadata')
    changes=get(u+'/commits?per_page=3')
    item['history']=[dict(sha=x['sha'],title=x['commit']['message'].splitlines()[0][:180] if x['commit']['message'] else 'Commit',date=x['commit']['committer']['date'][:10],url=x['html_url']) for x in changes]
    rel=get(u+'/releases?per_page=20')
    rel=sorted((x for x in rel if not x['draft'] and x.get('published_at')),key=lambda x:x['published_at'],reverse=True)
    item.update(stars=meta['stargazers_count'],forks=meta['forks_count'],updated=meta['pushed_at'],language=meta['language'])
    item['release']=dict(tag=rel[0]['tag_name'],url=rel[0]['html_url'],pre=rel[0]['prerelease'],date=rel[0]['published_at']) if rel else None
html=html[:m.start(2)]+json.dumps(items,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+html[m.end(2):]
html=re.sub(r'Repository snapshot: [^.]+\.', 'Repository snapshot: '+datetime.datetime.now(datetime.timezone.utc).date().isoformat()+'.',html,count=1)
p.write_text(html)
# Check every local directory card and link; remote repository existence checked above.
md=Path('PROJECTS.md').read_text()
for target in re.findall(r'(?:src|srcset|href)="([^"]+)"',md):
    if not target.startswith(('https://','#')) and not Path(target).is_file(): raise SystemExit('Missing directory asset: '+target)
print('Verified public metadata and local directory links for',len(items),'projects')
