"""Build a compact academic website from its public content files."""
from pathlib import Path
from html import escape
from hashlib import sha256
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parent.parent
profile = json.loads((ROOT / 'data/profile.json').read_text(encoding='utf-8'))
site = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
archive = json.loads((ROOT / 'data/other_projects.json').read_text(encoding='utf-8'))
current_position = profile['experience'][0]
company_name = current_position.get('institution_full', current_position['institution'])
employment_note = f"Alongside my research, I work as an {current_position['role']} at {company_name}"
employment_note += (', ' + site['employment_focus']) if site.get('employment_focus') else ''
employment_note += '.'


def e(value):
    return escape(str(value), quote=True)


def asset_version(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()[:12]


def authored(value):
    return e(value).replace(e(profile['name']), '<strong>' + e(profile['name']) + '</strong>')


def icon(name):
    paths = {
        'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
        'phone': '<path d="M7.5 3H4a1 1 0 0 0-1 1c0 9.4 7.6 17 17 17a1 1 0 0 0 1-1v-3.5l-5-2-2 2a14 14 0 0 1-6.5-6.5l2-2Z"/>',
        'document': '<path d="M14 3H5v18h14V8Z"/><path d="M14 3v5h5M8 12h8M8 16h6"/>',
        'person': '<circle cx="12" cy="7" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>',
        'book': '<path d="M12 5v16M12 5C9 3 5 3 2 4v15c3-1 7-1 10 2 3-3 7-3 10-2V4c-3-1-7-1-10 1Z"/>',
        'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
        'video': '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 8 6 4-6 4Z"/>',
        'web': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18Z"/>',
        'expand': '<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',
        'linkedin': '<rect x="3" y="3" width="18" height="18" rx="2" fill="currentColor" stroke="none"/><circle cx="7.5" cy="8" r="1.3" fill="white" stroke="none"/><path d="M7.5 11v6M11.5 17v-6m0 2.2c0-3 5-3 5 0V17" stroke="white" stroke-width="2"/>',
    }
    return f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths[name]}</svg>'


def contact_icons():
    items = [
        ('mail', 'Email: ' + profile['email'], 'mailto:' + profile['email']),
        ('linkedin', 'LinkedIn profile', profile['linkedin']),
        ('phone', 'Phone: ' + profile['phone'], 'tel:' + profile['phone_uri']),
    ]
    return '<div class="contact-icons" aria-label="Contact links">' + ''.join(
        f'<a href="{e(url)}" class="icon-link" aria-label="{e(label)}" title="{e(label)}"'
        + (' target="_blank" rel="noopener noreferrer"' if url.startswith('https:') else '')
        + f'>{icon(kind)}</a>' for kind, label, url in items
    ) + '</div>'


def resource_icon(label):
    if 'video' in label.lower(): return 'video'
    if 'paper' in label.lower() or 'pdf' in label.lower(): return 'document'
    return 'web'


def links(items):
    return ''.join(
        f'<a href="{e(x["url"])}" target="_blank" rel="noopener noreferrer">'
        f'{icon(resource_icon(x["label"]))}<span>{e(x["label"])}</span><span class="sr-only"> (opens in a new tab)</span></a>'
        for x in items
    )


def site_header(projects_page=False):
    home = 'index.html' if projects_page else ''
    active = ' aria-current="page"' if projects_page else ''
    return f'''<header class="site-header">
  <div class="shell nav-shell">
    <a class="wordmark" href="{home}#top">{e(profile['name'])}</a>
    <nav aria-label="Main navigation">
      <a href="{home}#top">About</a>
      <a href="{home}#publication">Publications</a>
      <a href="projects.html"{active}>Other Projects</a>
      <a href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener">CV<span class="sr-only"> (PDF, opens in a new tab)</span></a>
    </nav>
  </div>
</header>'''


def head(title, description, path='', image='portrait.jpg', structured=None):
    url = profile['website'] + path
    image_url = profile['website'] + 'assets/media/' + image
    share_card = image == 'social-preview.png'
    if share_card:
        image_url += '?v=' + asset_version('assets/media/' + image)
    image_metadata = (
        '<meta property="og:image:type" content="image/png">\n'
        '  <meta property="og:image:width" content="1200">\n'
        '  <meta property="og:image:height" content="630">\n'
        '  <meta property="og:image:alt" content="Heeyeon Kim, HCI researcher — website title and profile photograph.">'
        if share_card else ''
    )
    data = ''
    if structured:
        safe_json = json.dumps(structured, ensure_ascii=False).replace('</', '<\\/')
        data = f'<script type="application/ld+json">{safe_json}</script>'
    analytics_token = site.get('analytics', {}).get('cloudflare_token')
    analytics = (
        f'<script src="assets/js/analytics.js?v={asset_version("assets/js/analytics.js")}" '
        f'data-analytics-token="{e(analytics_token)}" '
        f'data-analytics-host="{e(urlsplit(profile["website"]).hostname)}" defer></script>'
    ) if analytics_token else ''
    return f'''<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="theme-color" content="#ffffff">
  <meta name="color-scheme" content="light">
  <link rel="canonical" href="{e(url)}">
  <meta property="og:type" content="{'website' if path else 'profile'}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(url)}">
  <meta property="og:site_name" content="{e(profile['name'])}">
  <meta property="og:image" content="{e(image_url)}">
  {image_metadata}
  <meta name="twitter:card" content="{'summary_large_image' if share_card else 'summary'}">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{e(image_url)}">
  <link rel="icon" href="assets/favicon-burgundy.svg?v={asset_version('assets/favicon-burgundy.svg')}" type="image/svg+xml">
  <link rel="stylesheet" href="assets/css/site.css?v={asset_version('assets/css/site.css')}">
  {data}
  {analytics}
</head>'''


def publication(p):
    if p.get('image'):
        media = (
            f'<a class="figure-link" href="assets/media/{e(p["image"])}" target="_blank" rel="noopener noreferrer" aria-label="View full-size figure for {e(p["title"])} (opens in a new tab)">'
            f'<img class="publication-image" src="assets/media/{e(p["image"])}" '
            f'width="{p["width"]}" height="{p["height"]}" alt="{e(p["alt"])}" '
            'loading="lazy" decoding="async">'
            f'<span class="figure-action" aria-hidden="true">{icon("expand")}</span></a>'
        )
    else:
        media = f'<p class="publication-year" aria-hidden="true">{e(p["year"])}</p>'
    description = f'<p class="paper-description">{e(p["description"])}</p>' if p.get('description') else ''
    author_note = f'<p class="author-note">{e(p["author_note"])}</p>' if p.get('author_note') else ''
    resources = f'<div class="paper-links">{links(p["links"])}</div>' if p['links'] else ''
    status_class = ' under-review' if p['id'] == 'social-touch' else ''
    paper_class = ' text-only' if not p.get('image') else ''
    return f'''<article class="publication{paper_class}" id="{e(p['id'])}">
  <div class="publication-media">{media}</div>
  <div class="publication-body">
    <p class="venue{status_class}">{e(p['venue'])}</p>
    <h3>{e(p['title'])}</h3>
    <p class="authors">{authored(p['authors'])}</p>
    {author_note}
    {description}
    {resources}
  </div>
</article>'''


def demo(p):
    award = f'<span class="award">{e(p["award"])}</span>' if p.get('award') else ''
    resources = f'<div class="paper-links">{links(p["links"])}</div>' if p['links'] else ''
    return f'''<li>
  <h4>{e(p['title'])}</h4>
  <p class="authors">{authored(p['authors'])}</p>
  <p class="demo-venue">{e(p['venue'])}{award}</p>
  {resources}
</li>'''


def experience(x):
    return f'''<div class="experience-row">
  <p class="experience-date">{e(x['dates'])}</p>
  <div><h3>{e(x['institution'])} <span>· {e(x['role'])}</span></h3>
  <p>{e(' '.join(x['bullets']))}</p></div>
</div>'''


def undergraduate_project(p):
    credits = ''.join(
        f'<p class="project-credit"><strong>{label}:</strong> {e(p[field])}</p>'
        for field, label in [('role', 'Role'), ('team', 'Team')] if p.get(field)
    )
    return f'''<article class="project-row" id="{e(p['id'])}">
  <a class="project-video" href="{e(p['video_url'])}" target="_blank" rel="noopener noreferrer" aria-label="Watch {e(p['title'])} demo on YouTube (opens in a new tab)">
    <img src="assets/media/{e(p['image'])}" width="{p['width']}" height="{p['height']}" alt="{e(p['alt'])}" loading="lazy" decoding="async">
    <span class="play-mark" aria-hidden="true">▶</span>
  </a>
  <div class="project-body">
    <p class="project-context">{e(p['year'])} · {e(p['context'])}</p>
    <h2>{e(p['title'])}</h2>
    <p>{e(p['description'])}</p>
    {credits}
    <div class="paper-links">{links([{'label': 'Video', 'url': p['video_url']}])}</div>
  </div>
</article>'''


def footer():
    return f'''<footer class="site-footer shell">
  <p>© {e(profile['name'])}</p>
  <a href="#top">Back to top</a>
</footer>'''


person = {
    '@context': 'https://schema.org',
    '@type': 'Person',
    'name': profile['name'],
    'url': profile['website'],
    'image': profile['website'] + 'assets/media/portrait.jpg',
    'email': 'mailto:' + profile['email'],
    'telephone': profile['phone_uri'],
    'jobTitle': profile['experience'][0]['role'],
    'worksFor': {'@type': 'Organization', 'name': company_name},
    'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'POSTECH'},
    'sameAs': [profile['linkedin'], profile['google_scholar']],
    'knowsAbout': [
        'Human-Computer Interaction', 'Embodied AI', 'Extended Reality',
        'Multimodal Interaction', 'Haptics', 'Social Interaction'
    ]
}
interest_tags = '<ul class="interest-tags" aria-label="Research interests">' + ''.join(
    f'<li>{e(keyword)}</li>' for keyword in site['interest_keywords']
) + '</ul>'
about_intro = e(site['intro']).replace('spatial and multimodal interfaces', '<strong>spatial and multimodal interfaces</strong>')
about_focus = e(site['research_focus']).replace('embodied AI agents', '<strong>embodied AI agents</strong>')
collaboration_papers = [p for p in site['publications'] if p.get('category') == 'collaboration']
collaboration_block = (
    '<div class="collaborations"><h3>Interdisciplinary collaboration</h3>'
    '<div class="publication-list">' + ''.join(publication(p) for p in collaboration_papers) + '</div></div>'
) if collaboration_papers else ''

html = f'''<!doctype html>
<html lang="en">
{head('Heeyeon Kim — HCI Researcher', profile['profile'], structured=person)}
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  {site_header()}
  <main id="main" class="shell">
    <section class="about" id="top" aria-labelledby="name">
      <div class="profile-overview">
        <div class="profile-copy">
          <h1 id="name">{e(profile['name'])}</h1>
          <p class="role">{e(profile['headline'])}</p>
          <p>{about_intro}</p>
          <p>{about_focus}</p>
          <p class="background-note"><span class="employment-note">{e(employment_note)}</span> <span class="education-note">{e(site['education_note'])}</span></p>
        </div>
        <img class="portrait" src="assets/media/portrait.webp" width="640" height="640" alt="Heeyeon Kim wearing a virtual reality headset." fetchpriority="high" decoding="async">
      </div>
      {interest_tags}
      <div class="profile-contact" id="contact" aria-label="Contact details">
        <a href="mailto:{e(profile['email'])}">{e(profile['email'])}</a>
        <a href="tel:{e(profile['phone_uri'])}">{e(profile['phone'])}</a>
        {links([{'label': 'LinkedIn', 'url': profile['linkedin']}])}
      </div>
    </section>

    <section class="section publications" id="publication" aria-labelledby="publication-title">
      <h2 id="publication-title">Publications</h2>
      <div class="publication-list">{''.join(publication(p) for p in site['publications'] if p.get('category') != 'collaboration')}</div>
      {collaboration_block}
      <div class="demos">
        <h3>Demos &amp; workshops</h3>
        <ul class="demo-list">{''.join(demo(p) for p in site['demos'])}</ul>
      </div>
    </section>

    <section class="section experience" id="experience" aria-labelledby="experience-title">
      <h2 id="experience-title">Experience</h2>
      {''.join(experience(x) for x in profile['experience'])}
      <p class="cv-note">Education, internships, awards, and scholarships: <a href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener">CV (PDF)<span class="sr-only"> (opens in a new tab)</span></a>.</p>
      <p class="projects-note" id="project">Undergraduate projects: <a href="projects.html">Other Projects</a>.</p>
    </section>
  </main>
  {footer()}
</body>
</html>
'''

projects_html = f'''<!doctype html>
<html lang="en">
{head('Other Projects — Heeyeon Kim', 'Undergraduate AR, VR, and biofeedback projects by Heeyeon Kim, with video demonstrations.', 'projects.html', 'project-public-speaking.webp')}
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  {site_header(True)}
  <main id="main" class="shell">
    <section class="projects-intro" id="top">
      <h1>{e(archive['title'])}</h1>
      <p>{e(archive['intro'])}</p>
    </section>
    <section class="project-list" aria-label="Undergraduate projects">
      {''.join(undergraduate_project(p) for p in archive['projects'] if p.get('category') not in ('research-internship', 'graduate-research', 'industry-rd'))}
    </section>
    <p class="archive-return"><a href="index.html#publication">Back to publications</a></p>
  </main>
  {footer()}
</body>
</html>
'''

def sidebar(projects_page=False):
    home = 'index.html' if projects_page else ''
    name = e(profile['name'])
    identity_title = (
        f'<p class="identity-name"><a href="index.html#top">{name}</a></p>'
        if projects_page else f'<h1 id="name">{name}</h1>'
    )
    active = ' aria-current="page"' if projects_page else ''
    current = profile['experience'][0]
    return f'''<aside class="identity" aria-label="Profile and navigation">
  <img class="portrait" src="assets/media/portrait.webp" width="640" height="640" alt="{name} wearing a virtual reality headset." fetchpriority="high" decoding="async">
  {identity_title}
  <p class="role">{e(profile['headline'])}</p>
  <nav aria-label="Main navigation">
    <a href="{home}#top">{icon('person')}<span>About</span></a>
    <a href="{home}#publication" aria-label="Publications">{icon('book')}<span class="nav-label-full">Publications</span><span class="nav-label-short" aria-hidden="true">Papers</span></a>
    <a href="projects.html"{active} aria-label="Other Projects">{icon('grid')}<span class="nav-label-full">Other Projects</span><span class="nav-label-short" aria-hidden="true">Projects</span></a>
    <a class="nav-cv" href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener">{icon('document')}<span>CV (PDF)</span><span class="sr-only"> (opens in a new tab)</span></a>
  </nav>
  <div class="profile-contact" id="contact" aria-label="Contact details">
    {contact_icons()}
  </div>
</aside>'''


def sidebar_page(projects_page=False):
    source = projects_html if projects_page else html
    main = source.split('<main id="main" class="shell">', 1)[1].split('</main>', 1)[0]
    if not projects_page:
        about = f'''<section class="about" id="top" aria-labelledby="about-title">
  <h2 id="about-title">About</h2>
  <p>{about_intro}</p>
  <p>{about_focus}</p>
  <p class="background-note"><span class="employment-note">{e(employment_note)}</span> <span class="education-note">{e(site['education_note'])}</span></p>
  {interest_tags}
</section>'''
        main = re.sub(r'<section class="about".*?</section>', lambda _: about, main, count=1, flags=re.S)
    page_head = source.split('<head>', 1)[1].split('</head>', 1)[0]
    return f'''<!doctype html>
<html lang="en"><head>{page_head}</head><body>
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="sidebar-layout">
    {sidebar(projects_page)}
    <div class="sidebar-content"><main id="main">{main}</main>{footer()}</div>
  </div>
</body></html>'''


def selected_page(projects_page=False):
    from editorial import render_page
    if projects_page:
        page_head = head('Projects — Heeyeon Kim', archive['description'], 'projects.html', 'comfort-en.png')
    else:
        person['image'] = profile['website'] + 'assets/media/portrait-face.jpg'
        page_head = head('Heeyeon Kim — HCI Researcher', profile['profile'], image='social-preview.png', structured=person)
    page_head = page_head.replace(
        f'assets/css/site.css?v={asset_version("assets/css/site.css")}',
        f'assets/css/editorial.css?v={asset_version("assets/css/editorial.css")}'
    ).replace('</head>',
        '<link rel="stylesheet" href="assets/fonts/fonts.css">\n'
        f'<script src="assets/js/portrait.js?v={asset_version("assets/js/portrait.js")}" defer></script>\n</head>'
    )
    return render_page(profile, site, archive, page_head, projects_page)


def selected_project_detail(item):
    from editorial import render_page
    from urllib.parse import urlsplit
    page_head = head(
        item['title'] + ' — Heeyeon Kim', item['detail']['summary'],
        item['project_url'], item.get('share_image') or 'projects/' + item['detail']['hero'][0]['image']
    ).replace(
        f'assets/css/site.css?v={asset_version("assets/css/site.css")}',
        f'assets/css/editorial.css?v={asset_version("assets/css/editorial.css")}'
    ).replace('</head>', '<link rel="stylesheet" href="assets/fonts/fonts.css">\n</head>')
    page = render_page(profile, site, archive, page_head, projects_page=True, project_detail=item)
    prefix = '../' * len(Path(item['project_url']).parent.parts)

    def relative_url(match):
        value = match.group(2)
        if value.startswith(('#', '/')) or urlsplit(value).scheme:
            return match.group(0)
        return match.group(1) + prefix + value + match.group(3)

    return re.sub(r'((?:href|src)=")([^"]+)(")', relative_url, page)


if __name__ == '__main__':
    detail_pages = [(p['project_url'], selected_project_detail(p)) for p in archive['projects'] if p.get('detail')]
    generated_pages = [('index.html', selected_page()), ('projects.html', selected_page(True)), *detail_pages]
    for name, content in generated_pages:
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text('\n'.join(line.rstrip() for line in content.splitlines()) + '\n', encoding='utf-8', newline='\n')
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://hee-yeon-kim.github.io/</loc><lastmod>' + site['updated'] + '</lastmod></url>'
        '<url><loc>https://hee-yeon-kim.github.io/projects.html</loc><lastmod>' + site['updated'] + '</lastmod></url>'
        + ''.join('<url><loc>' + profile['website'] + path + '</loc><lastmod>' + site['updated'] + '</lastmod></url>' for path, _ in detail_pages)
        + '</urlset>\n', encoding='utf-8', newline='\n'
    )
    (ROOT / 'robots.txt').write_text(
        'User-agent: *\nAllow: /\nSitemap: https://hee-yeon-kim.github.io/sitemap.xml\n',
        encoding='utf-8', newline='\n'
    )
    print(f'Built {len(generated_pages)} pages, sitemap.xml, and robots.txt.')
