"""Render the research website and project pages."""
from html import escape
import json


def e(value):
    return escape(str(value), quote=True)


def render_page(profile, site, archive, page_head, projects_page=False, project_detail=None):
    name = profile['name']
    start = 'index.html' if projects_page else ''
    analytics_token = site.get('analytics', {}).get('cloudflare_token')
    analytics = (
        '<!-- Cloudflare Web Analytics -->'
        '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
        f'data-cf-beacon="{e(json.dumps({"token": analytics_token}))}"></script>'
        '<!-- End Cloudflare Web Analytics -->'
    ) if analytics_token else ''

    def authors(value):
        return e(value).replace(e(name), '<strong>' + e(name) + '</strong>')

    def resources(items):
        if not items:
            return ''
        return '<div class="resource-links">' + ''.join(
            f'<a href="{e(item["url"])}"'
            + (' target="_blank" rel="noopener noreferrer"' if item['url'].startswith(('https:', 'http:')) or item['url'].lower().endswith('.pdf') else '')
            + f'>{e(item["label"])}</a>'
            for item in items
        ) + '</div>'

    def contact_links(include_scholar=False):
        scholar = f'<a href="{e(profile["google_scholar"])}" target="_blank" rel="noopener noreferrer">Google Scholar</a>' if include_scholar else ''
        return f'''<div class="contact-links">
  <a href="mailto:{e(profile['email'])}">Email</a>
  <a href="{e(profile['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
  {scholar}
  <a href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener noreferrer">CV <span class="file-type">PDF</span></a>
</div>'''

    def portrait():
        return '''<button class="portrait-switch" type="button" aria-label="Show portrait wearing a VR headset" aria-pressed="false">
  <img class="portrait-face" src="assets/media/portrait-face.jpg" width="986" height="1314" alt="Portrait of Heeyeon Kim." fetchpriority="high">
  <img class="portrait-vr" src="assets/media/portrait-vr.png" width="2208" height="2359" alt="" aria-hidden="true">
</button>'''

    def about():
        current = profile['experience'][0]
        company = current.get('institution_prose', current.get('institution_full', current['institution']))
        employment = f"Alongside my research, I work as an {current['role']} at {company}"
        employment += (', ' + site['employment_focus']) if site.get('employment_focus') else ''
        employment += '.'
        intro = e(site['intro']).replace('spatial and multimodal interfaces', '<strong>spatial and multimodal interfaces</strong>')
        focus = e(site['research_focus']).replace('embodied AI agents', '<strong>embodied AI agents</strong>')
        keywords = ''.join(f'<li>{e(keyword)}</li>' for keyword in site['interest_keywords'])
        return f'''<section class="about shell" id="top" aria-labelledby="name">
  <div class="about-text">
    <h1 id="name">{e(name)}<span class="name-period" aria-hidden="true">.</span></h1>
    <div class="about-copy">
      <p class="intro">{intro}</p>
      <p class="research-focus">{focus}</p>
      <p class="background-note">{e(employment)} {e(site['education_note'])}</p>
    </div>
    <ul class="interest-tags" aria-label="Research interests">{keywords}</ul>
  </div>
  <div class="about-identity">{portrait()}{contact_links()}</div>
</section>'''

    def paper(item):
        media = ''
        if item.get('image'):
            media = f'''<a class="paper-media" href="assets/media/{e(item['image'])}" target="_blank" rel="noopener noreferrer" aria-label="View full-size figure for {e(item['title'])}">
  <img src="assets/media/{e(item['image'])}" width="{item['width']}" height="{item['height']}" alt="{e(item['alt'])}" loading="lazy" decoding="async">
</a>'''
        note = f'<p class="author-note">{e(item["author_note"])}</p>' if item.get('author_note') else ''
        review = ' review-status' if item['id'] == 'social-touch' else ''
        return f'''<article class="paper{' no-image' if not media else ''}" id="{e(item['id'])}">
  {media}
  <div class="paper-copy">
    <p class="venue{review}">{e(item['venue'])}</p>
    <h3>{e(item['title'])}</h3>
    <p class="authors">{authors(item['authors'])}</p>
    {note}
    <p class="description">{e(item['description'])}</p>
    {resources(item['links'])}
  </div>
</article>'''

    def publications():
        manuscript = [p for p in site['publications'] if p['id'] == 'social-touch']
        papers = [p for p in site['publications'] if p['id'] != 'social-touch' and p.get('category') != 'collaboration']
        collaborations = [p for p in site['publications'] if p.get('category') == 'collaboration']
        groups = ''.join(f'''<div class="publication-group">
  <h3 class="group-heading">{label}</h3>
  {''.join(paper(p) for p in items)}
</div>''' for label, items in [('Manuscript under review', manuscript), ('HCI conference papers', papers), ('Interdisciplinary collaboration', collaborations)] if items)
        return f'''<section class="indexed-section publications shell" id="publication" aria-labelledby="publication-title">
  <div class="section-label"><h2 id="publication-title">Publications</h2></div>
  <div class="section-content">{groups}</div>
</section>'''

    def demos():
        items = ''.join(f'''<article class="demo">
  <p class="venue">{e(item['venue'])}</p>
  <h3>{e(item['title'])}</h3>
  <p class="authors">{authors(item['authors'])}</p>
  {f'<p class="award">{e(item["award"])}</p>' if item.get('award') else ''}
  {resources(item['links'])}
</article>''' for item in site['demos'])
        return f'''<section class="indexed-section demos shell" aria-labelledby="demos-title">
  <div class="section-label"><h2 id="demos-title">Demos &amp;<br> workshops</h2></div>
  <div class="demo-list section-content">{items}</div>
</section>'''

    def experience():
        rows = []
        for item in profile['experience']:
            role = item['role']
            paragraphs = item.get('website_bullets', [' '.join(item['bullets'])])
            if item.get('advisor'):
                role += ' | Advisor: ' + item['advisor']
                # Preserve shared CV wording while moving the website's advisor into metadata.
                paragraphs = [p.removesuffix(' Advised by ' + item['advisor'] + '.') for p in paragraphs]
            description = ''.join(f'<p class="description">{e(p)}</p>' for p in paragraphs)
            rows.append(f'''<article class="experience-row">
  <p class="dates">{e(item['dates'])}</p>
  <div><h3>{e(item.get('institution_full', item['institution']))}</h3><p class="role">{e(role)}</p>{description}{resources(item.get('website_links', []))}</div>
</article>''')
        rows = ''.join(rows)
        return f'''<section class="indexed-section experience shell" id="experience" aria-labelledby="experience-title">
  <div class="section-label"><h2 id="experience-title">Experience</h2></div>
  <div class="section-content">{rows}<p class="cv-note">Education, internships, awards, and scholarships: <a href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener noreferrer">CV <span class="file-type">PDF</span></a></p><p class="projects-note" id="project">Academic and industry projects: <a href="projects.html">Projects</a>.</p></div>
</section>'''

    def graduate_project(item):
        description = f'<p class="description">{e(item["description"])}</p>' if item.get('description') else ''
        media = ''
        if item.get('image'):
            image_url = item.get('project_url') or 'assets/media/' + item.get('image_full', item['image'])
            image_label = 'View ' + item['title'] + ' project and demo' if item.get('project_url') else 'View full-size figure: ' + item.get('image_caption', item['title']) + ' (opens in a new tab)'
            image_target = '' if item.get('project_url') else ' target="_blank" rel="noopener noreferrer"'
            media = f'''<a class="graduate-project-media" href="{e(image_url)}"{image_target} aria-label="{e(image_label)}">
  <img src="assets/media/{e(item['image'])}" width="{item['width']}" height="{item['height']}" alt="{e(item['alt'])}" loading="lazy" decoding="async">
</a>'''
            if item.get('image_caption'):
                venue = f'<span class="project-output-venue">{e(item["image_venue"])}</span>' if item.get('image_venue') else ''
                media = f'<figure class="graduate-project-figure">{media}<figcaption><span class="project-output-title">{e(item["image_caption"])}</span>{venue}</figcaption></figure>'
        project_link = resources([{'label': 'Project & demo', 'url': item['project_url']}]) if item.get('project_url') else ''
        return f'''<article class="graduate-project" id="{e(item['id'])}">
  <p class="dates">{e(item['year'])}</p>
  <div class="graduate-project-copy"><p class="venue">{e(item['context'])}</p><h3>{e(item['title'])}</h3>
    <p class="project-funding"><span>Funded by</span> {e(item['funding'])}</p>
    {description}{media}{project_link}
  </div>
</article>'''

    def projects():
        rows = []
        research_rows = []
        graduate_rows = []
        industry_rows = []
        for item in archive['projects']:
            if item.get('category') == 'graduate-research':
                graduate_rows.append(graduate_project(item))
                continue
            if item.get('category') == 'industry-rd':
                paragraphs = [item['description'], *item.get('paragraphs', [])]
                industry_rows.append(f'''<article class="industry-project" id="{e(item['id'])}">
  <p class="dates">{e(item['year'])}</p>
  <div><p class="venue">{e(item['context'])}</p><h3>{e(item['title'])}</h3>
    {''.join(f'<p class="description">{e(p)}</p>' for p in paragraphs)}
    {resources(item.get('links', []))}
  </div>
</article>''')
                continue
            if item.get('category') == 'research-internship':
                research_rows.append(f'''<article class="research-project" id="{e(item['id'])}">
  <p class="venue">{e(item['year'])} · {e(item['context'])}</p>
  <h4>{e(item['title'])}</h4><p class="description">{e(item['description'])}</p>
  {resources([{'label': 'Project details', 'url': item['project_url']}])}
</article>''')
                continue
            rows.append(f'''<article class="project" id="{e(item['id'])}">
  <a class="project-media" href="{e(item['video_url'])}" target="_blank" rel="noopener noreferrer" aria-label="Watch {e(item['title'])} video">
    <img src="assets/media/{e(item['image'])}" width="{item['width']}" height="{item['height']}" alt="{e(item['alt'])}" loading="lazy" decoding="async">
  </a>
  <div class="project-copy"><p class="venue">{e(item['year'])} · {e(item['context'])}</p><h4>{e(item['title'])}</h4><p class="description">{e(item['description'])}</p>{resources([{'label': 'Video', 'url': item['video_url']}])}</div>
</article>''')
        graduate_section = f'''<section class="graduate-projects shell" aria-labelledby="graduate-projects-title"><h2 id="graduate-projects-title" class="project-section-title">Master’s Projects</h2>{''.join(graduate_rows)}</section>''' if graduate_rows else ''
        industry_section = f'''<section class="industry-projects shell" aria-labelledby="industry-projects-title"><h2 id="industry-projects-title" class="project-section-title">Industry R&amp;D</h2>{''.join(industry_rows)}</section>''' if industry_rows else ''
        research_section = f'''<section class="research-projects" aria-labelledby="research-projects-title"><h3 id="research-projects-title" class="project-subsection-title">Research internships</h3><div class="research-project-grid">{''.join(research_rows)}</div></section>''' if research_rows else ''
        intro = f'<p>{e(archive["intro"])}</p>' if archive.get('intro') else ''
        return f'''<section class="projects-intro shell" id="top"><h1>{e(archive['title'])}<span class="name-period" aria-hidden="true">.</span></h1>{intro}</section>
{graduate_section}
{industry_section}
<section class="undergraduate-projects shell" aria-labelledby="undergraduate-projects-title">
  <h2 id="undergraduate-projects-title" class="project-section-title">Undergraduate projects</h2>
  {research_section}
  <section class="design-projects" aria-labelledby="design-projects-title"><h3 id="design-projects-title" class="project-subsection-title">Design and course projects</h3><div class="projects-grid">{''.join(rows)}</div></section>
</section><p class="archive-return shell"><a href="index.html#publication">Back to publications</a></p>'''

    def detail_gallery(figures, eager=False):
        if not figures:
            return ''
        phones = all(f['height'] > f['width'] for f in figures)
        content = ''.join(f'''<figure class="detail-figure">
  <a class="figure-image" href="assets/media/projects/{e(f['image'])}" target="_blank" rel="noopener noreferrer" aria-label="View full-size image: {e(f['alt'])}"><img src="assets/media/projects/{e(f['image'])}" width="{f['width']}" height="{f['height']}" alt="{e(f['alt'])}" loading="{'eager' if eager else 'lazy'}" decoding="async"></a>
  <figcaption>{e(f['caption'])}</figcaption>
</figure>''' for f in figures)
        return f'<div class="detail-gallery{" phone-gallery" if phones else ""}" style="--columns:{len(figures)}">{content}</div>'

    def detail_view(item):
        detail = item['detail']
        sections = ''.join(f'''<section class="detail-section">
  <div class="detail-copy"><h2>{e(section['title'])}</h2>{''.join(f'<p>{e(p)}</p>' for p in section['paragraphs'])}</div>
  {detail_gallery(section.get('figures', []))}
</section>''' for section in detail['sections'])
        document = detail.get('document')
        documentation = f'<a href="{e(document["url"])}" target="_blank" rel="noopener noreferrer">Project documentation</a>' if document else ''
        funding = f'<p class="project-funding"><span>Funded by</span> {e(item["funding"])}</p>' if item.get('funding') else ''
        video = detail.get('video')
        video_section = ''
        if video:
            video_section = f'''<section class="detail-video" aria-labelledby="demo-title">
  <p class="venue">{e(video['venue'])}</p>
  <h2 id="demo-title">{e(video['title'])}</h2>
  <p class="authors">{authors(video['authors'])}</p>
  <div class="video-frame"><iframe width="960" height="540" src="https://www.youtube-nocookie.com/embed/{e(video['youtube_id'])}?playsinline=1&amp;rel=0" title="{e(video['title'])} — demonstration video" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>
  <p class="description">{e(video['description'])}</p>
  {resources([{'label': 'Watch on YouTube', 'url': video['url']}])}
</section>'''
        return f'''<article class="project-detail shell" id="top">
  <header class="detail-header"><a class="detail-back" href="projects.html">Projects</a><p class="venue">{e(item['year'])} · {e(item['context'])}</p><h1>{e(item['title'])}</h1><p class="detail-summary">{e(detail['summary'])}</p>{funding}</header>
  {video_section}
  {detail_gallery(detail['hero'], True)}
  {sections}
  <p class="detail-return">{documentation}<a href="projects.html#{e(item['id'])}">Back to Projects</a></p>
</article>'''

    body = detail_view(project_detail) if project_detail else projects() if projects_page else about() + publications() + demos() + experience()
    projects_active = ' aria-current="true"' if project_detail else ' aria-current="page"' if projects_page else ''
    return f'''<!doctype html>
<html lang="en">
{page_head}
<body class="editorial-site{' projects-page' if projects_page else ''}{' project-detail-page' if project_detail else ''}">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header"><div class="shell header-inner">
    <nav aria-label="Main navigation">
      <a href="{start}#top">About</a>
      <a href="{start}#publication" aria-label="Publications"><span class="nav-long">Publications</span><span class="nav-short" aria-hidden="true">Papers</span></a>
      <a href="projects.html"{projects_active}>Projects</a>
      <a href="Heeyeon_Kim_CV.pdf" target="_blank" rel="noopener noreferrer">CV</a>
    </nav>
  </div></header>
  <main id="main">{body}</main>
  <footer class="site-footer shell" id="contact">
    <div><p class="eyebrow">Contact</p><a class="email-address" href="mailto:{e(profile['email'])}">{e(profile['email'])}</a><p class="phone"><a href="tel:{e(profile['phone_uri'])}">{e(profile['phone'])}</a></p></div>
    <div class="footer-right">{contact_links(include_scholar=True)}<a class="back-top" href="#top">Back to top</a></div>
  </footer>
  {analytics}
</body>
</html>'''
