"""Build three local-only design options from the same public website content."""
import build as base

OUT = base.ROOT / '.site-preview/styles'
STYLES = [
    ('a', 'Clean Academic', '사진과 소개를 나란히. 흰 배경과 파란 링크의 정돈된 학술형.', 'White · Blue · Sans serif'),
    ('b', 'Modern Sidebar', '왼쪽에는 프로필, 오른쪽에는 연구. 차분한 색감과 선명한 구분.', 'Cool white · Teal · Sans serif'),
    ('c', 'Quiet Editorial', '따뜻한 종이색, 세리프 제목, 넉넉한 여백. 이미지가 돋보이는 편집형.', 'Ivory · Olive · Serif headings'),
]


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(line.rstrip() for line in content.splitlines()) + '\n', encoding='utf-8', newline='\n')


def toolbar(style, title, filename):
    choices = ''.join(
        f'<a href="../{key}/{filename}" aria-label="Style {key.upper()}: {name}"'
        f'{" aria-current=\"true\"" if key == style else ""}>{key.upper()}</a>'
        for key, name, _, _ in STYLES
    )
    return f'''<aside class="preview-toolbar" aria-label="Style preview controls">
  <strong>시안 {style.upper()}<span class="style-name"> · {title}</span></strong>
  <div class="preview-links">{choices}</div>
  <a class="compare-link" href="../index.html">전체 비교</a>
</aside>'''


sidebar_page = base.sidebar_page


def decorate(source, style, title, filename):
    source = source.replace('<body>', f'<body class="design-{style}">')
    source = source.replace('<title>', f'<title>{style.upper()} — {title} | ')
    source = source.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n<link rel="stylesheet" href="assets/css/style-previews.css">\n</head>')
    if style == 'b':
        source = source.replace('</head>', f'<link rel="stylesheet" href="assets/css/sidebar.css?v={base.asset_version("assets/css/sidebar.css")}">\n</head>')
    source = source.replace('href="assets/', 'href="../../../assets/').replace('src="assets/', 'src="../../../assets/')
    source = source.replace('href="Heeyeon_Kim_CV.pdf"', 'href="../../../Heeyeon_Kim_CV.pdf"')
    return source.replace('</body>', toolbar(style, title, filename) + '\n</body>')


for style, title, _, _ in STYLES:
    for filename, projects_page in [('index.html', False), ('projects.html', True)]:
        if style == 'b':
            source = sidebar_page(projects_page)
        else:
            source = base.projects_html if projects_page else base.html
        save(OUT / style / filename, decorate(source, style, title, filename))

cards = ''.join(f'''<article class="style-card" data-style="{key}">
  <div class="card-heading"><span class="letter">{key.upper()}</span><div><h2>{title}</h2><p class="palette">{palette}</p></div></div>
  <p class="card-description">{description}</p>
  <a class="preview-window" data-style-link="{key}" href="{key}/index.html" aria-label="{key.upper()} {title} 시안 열기">
    <iframe title="{key.upper()} {title} 미리보기" data-preview="{key}" src="{key}/index.html" tabindex="-1" aria-hidden="true" loading="lazy"></iframe>
  </a>
  <a class="open-style" data-style-link="{key}" href="{key}/index.html">{key.upper()} 시안 열기 <span aria-hidden="true">↗</span></a>
</article>''' for key, title, description, palette in STYLES)

hub = f'''<!doctype html>
<html lang="ko"><head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <title>Heeyeon Kim — 사이트 스타일 비교</title>
  <link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="compare.css"><script src="compare.js" defer></script>
</head><body>
  <header class="comparison-header wrap"><div><p class="overline">HEEYEON KIM · DESIGN OPTIONS</p><h1>사이트 스타일 비교</h1><p class="intro">같은 소개와 연구 내용을 담은 세 가지 스타일입니다. 시안을 열어 전체 화면을 비교해 보세요.</p></div><a class="current-link" href="../../index.html">현재 검토본 보기 ↗</a></header>
  <main class="wrap">
    <div class="comparison-controls">
      <div class="control-group" role="group" aria-label="페이지 선택"><span>페이지</span><button type="button" data-content="index.html" aria-pressed="true">메인</button><button type="button" data-content="projects.html" aria-pressed="false">Other Projects</button></div>
      <div class="control-group" role="group" aria-label="화면 크기 선택"><span>화면</span><button type="button" data-device="desktop" aria-pressed="true">데스크톱</button><button type="button" data-device="mobile" aria-pressed="false">모바일</button></div>
    </div>
    <div class="style-grid">{cards}</div>
    <p class="comparison-note">B · Modern Sidebar가 선택되어 현재 로컬 검토본에 적용되었습니다. 각 시안 하단의 A · B · C로 비교할 수 있으며, 아직 배포하지 않았습니다.</p>
  </main>
  <footer class="wrap comparison-footer">로컬 검토용 · 문구, 논문, 연락처, CV는 세 시안 모두 동일합니다.</footer>
</body></html>'''
save(OUT / 'index.html', hub)

save(OUT / 'compare.css', '''
:root { color-scheme: light; --ink: #26332e; --muted: #6b756f; --line: #dfe5e0; --accent: #315c48; }
* { box-sizing: border-box; }
body { margin: 0; background: #f3f5f2; color: var(--ink); font: 14px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; -webkit-font-smoothing: antialiased; }
h1, h2, p { margin: 0; }
a { color: inherit; text-underline-offset: 4px; }
a:focus-visible, button:focus-visible { outline: 2px solid var(--accent); outline-offset: 4px; }
.wrap { width: min(1320px, calc(100% - 64px)); margin-inline: auto; }
.comparison-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 25px; padding-block: 40px 26px; }
.overline { font-size: 10px; font-weight: 650; letter-spacing: 1.5px; color: var(--muted); margin-bottom: 9px; }
h1 { font-size: 31px; line-height: 1.3; letter-spacing: -1.2px; font-weight: 650; }
.intro { font-size: 13px; color: var(--muted); margin-top: 12px; }
.current-link { font-size: 12px; white-space: nowrap; margin-top: 12px; }
.comparison-controls { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding-bottom: 21px; }
.control-group { display: flex; align-items: center; gap: 4px; }
.control-group > span { margin-right: 7px; color: var(--muted); font-size: 12px; }
button { border: 1px solid transparent; background: transparent; color: #627068; font: inherit; font-size: 12px; padding: 6px 12px; border-radius: 5px; cursor: pointer; }
button[aria-pressed="true"] { background: #fff; color: var(--ink); border-color: var(--line); font-weight: 600; }
button:hover { background: #e7ece7; }
.style-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; }
.style-card { min-width: 0; background: #fff; border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
.card-heading { display: flex; align-items: center; gap: 12px; padding: 20px 18px 0; }
.letter { display: grid; place-items: center; width: 34px; height: 34px; background: #f0f3f1; border-radius: 7px; font-size: 15px; font-weight: 600; }
h2 { font-size: 18px; font-weight: 600; letter-spacing: -.35px; }
.palette { font-size: 10px; color: #737c75; margin-top: 1px; }
.card-description { padding: 14px 18px 17px; min-height: 73px; font-size: 12px; color: var(--muted); word-break: keep-all; }
.preview-window { position: relative; display: block; margin: 0 12px; height: 450px; overflow: hidden; border: 1px solid #e4e7e4; border-radius: 5px; background: #fff; }
.preview-window iframe { width: 1120px; height: 3000px; border: 0; display: block; transform-origin: top left; pointer-events: none; }
.open-style { display: flex; align-items: center; justify-content: space-between; padding: 16px 19px; font-size: 13px; font-weight: 600; text-decoration: none; }
.open-style:hover { background: #f8faf7; color: var(--accent); }
.open-style span { font-size: 18px; font-weight: 400; }
.comparison-note { color: var(--muted); font-size: 12px; margin-top: 20px; }
.comparison-footer { padding-block: 25px; font-size: 11px; color: #7a837c; }
@media (max-width: 1000px) { .wrap { width: calc(100% - 40px); } .style-grid { gap: 13px; } .card-heading { padding-inline: 13px; gap: 9px; } h2 { font-size: 16px; } .card-description { padding-inline: 13px; min-height: 86px; } .preview-window { margin-inline: 8px; height: 380px; } }
@media (max-width: 720px) { .comparison-header { display: block; padding-top: 28px; } .current-link { display: inline-block; margin-top: 16px; } h1 { font-size: 28px; } .style-grid { grid-template-columns: 1fr; gap: 22px; } .card-heading { padding: 18px 18px 0; } h2 { font-size: 19px; } .card-description { padding-inline: 18px; min-height: 0; } .preview-window { margin-inline: 13px; height: 460px; } .comparison-controls { gap: 8px; } }
''')

save(OUT / 'compare.js', '''
(() => {
  'use strict';
  let device = 'desktop';
  let page = 'index.html';
  const frames = [...document.querySelectorAll('[data-preview]')];
  const resize = () => {
    const width = device === 'mobile' ? 390 : 1120;
    frames.forEach(frame => {
      frame.style.width = width + 'px';
      frame.style.transform = 'scale(' + frame.parentElement.clientWidth / width + ')';
    });
  };
  document.querySelectorAll('[data-device]').forEach(button => {
    button.addEventListener('click', () => {
      device = button.dataset.device;
      document.querySelectorAll('[data-device]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      resize();
    });
  });
  document.querySelectorAll('[data-content]').forEach(button => {
    button.addEventListener('click', () => {
      page = button.dataset.content;
      document.querySelectorAll('[data-content]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      frames.forEach(frame => { frame.src = frame.dataset.preview + '/' + page; });
      document.querySelectorAll('[data-style-link]').forEach(link => { link.href = link.dataset.styleLink + '/' + page; });
    });
  });
  new ResizeObserver(resize).observe(document.querySelector('.style-grid'));
  resize();
})();
''')
print('Built local style comparison and six preview pages:', OUT)
