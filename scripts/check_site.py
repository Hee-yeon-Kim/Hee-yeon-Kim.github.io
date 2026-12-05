"""Validate the generated pages, internal links, contacts, and project video links."""
from html.parser import HTMLParser
from html import escape
from pathlib import Path
from urllib.parse import urlparse, unquote
import json

ROOT=Path(__file__).resolve().parent.parent
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.urls=[]; self.imgs=[]; self.links=[]; self.h1=0; self.lang=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag=='html': self.lang=a.get('lang')
        if tag=='h1': self.h1+=1
        if tag=='img': self.imgs.append(a)
        if tag=='a': self.links.append(a)
        for key in ('href','src'):
            if key in a: self.urls.append(a[key])

pages={}
texts={}
archive=json.loads((ROOT/'data/other_projects.json').read_text(encoding='utf-8'))
filenames=['index.html','projects.html']+[p['project_url'] for p in archive['projects'] if p.get('detail')]
for filename in filenames:
    s=(ROOT/filename).read_text(encoding='utf-8')
    page=Page(); page.feed(s); pages[filename]=page; texts[filename]=s
    assert page.lang=='en' and page.h1==1,filename
    assert len(page.ids)==len(set(page.ids)),'Duplicate IDs in '+filename
    for img in page.imgs:
        decorative = img.get('aria-hidden') == 'true' and img.get('alt') == ''
        assert (img.get('alt') or decorative) and img.get('width') and img.get('height'),'Image accessibility/dimensions'

for filename,page in pages.items():
    for u in page.urls:
        parsed=urlparse(u)
        if parsed.scheme or parsed.netloc: continue
        target=((ROOT/filename).parent/unquote(parsed.path)).resolve() if parsed.path else (ROOT/filename).resolve()
        assert target.is_file(),'Missing local resource '+u+' in '+filename
        key=target.relative_to(ROOT.resolve()).as_posix()
        if parsed.fragment and key in pages:
            assert unquote(parsed.fragment) in pages[key].ids,'Broken anchor '+u

data=json.loads((ROOT/'data/profile.json').read_text(encoding='utf-8'))
for key in [data['email'], 'tel:'+data['phone_uri']]:
    assert escape(key,quote=True) in texts['index.html'],'Contact data not reflected: '+key
site=json.loads((ROOT/'data/site.json').read_text(encoding='utf-8'))
for paper in site['publications']:
    assert paper['id'] in pages['index.html'].ids
    for field in ['title','venue']:
        assert escape(paper[field],quote=True) in texts['index.html'],'Publication data not reflected: '+paper[field]
    for link in paper['links']:
        assert escape(link['url'],quote=True) in texts['index.html']
for project in archive['projects']:
    assert project['id'] in pages['projects.html'].ids
    resource = project.get('video_url') or project.get('project_url')
    if not resource and project.get('links'):
        resource = project['links'][0]['url']
    if resource:
        assert escape(resource,quote=True) in texts['projects.html']
    if project.get('category') == 'graduate-research':
        for field in ['title', 'year', 'funding']:
            assert escape(project[field],quote=True) in texts['projects.html']
    else:
        assert resource and project['description'].strip()
assert any(a.get('href')=='projects.html' and a.get('aria-current')=='page' for a in pages['projects.html'].links)
for filename in ['projects.html',*[p['project_url'] for p in archive['projects'] if p.get('detail')]]:
    assert 'sites.google.com' not in texts[filename], 'Legacy project link remains in '+filename
    assert '<strong>Role:</strong>' not in texts[filename] and '<strong>Team:</strong>' not in texts[filename]
for filename,page in pages.items():
    print(f'PASS {filename}: {len(page.ids)} anchors, {len(page.urls)} links/assets, {len(page.imgs)} images.')
print(f'PASS: contacts, {len(site["publications"])} publications, {len(archive["projects"])} projects, and local resources.')
