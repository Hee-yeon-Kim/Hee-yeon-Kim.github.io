# Heeyeon Kim

Personal research website: https://hee-yeon-kim.github.io/

A lightweight, responsive academic portfolio. GitHub Pages serves the committed static files from the root of `main`.

## 직접 문구 수정하기

선택한 디자인은 **A · Editorial Research의 전체 테마 + B · Swiss Index의 논문 목록**입니다. 흰 배경과 버건디(`#812a3e`)를 사용하며, CV도 같은 강조색을 사용합니다. 아래 파일을 VS Code 같은 텍스트 편집기로 수정하고 저장하세요.

| 수정할 내용 | 파일 | 주요 항목 |
| --- | --- | --- |
| 홈페이지 소개와 관심 키워드 | `data/site.json` | `intro`, `research_focus`, `education_note`, `interest_keywords` |
| 홈페이지 논문 설명·저자·학회·링크 | `data/site.json` | `publications`, `demos` |
| CV 내용 | `data/profile.json` | `research_interests`, `education`, `experience`, `additional_experience`, `manuscript`, `publications`, `cv_presentations`, `awards` |
| 사이트와 CV의 공통 연락처·경력 | `data/profile.json` | `email`, `phone`, `phone_uri`, `linkedin`, `google_scholar`(사이트 하단만), `experience` |
| 이전 프로젝트 소개·영상·상세 페이지 | `data/other_projects.json` | 각 프로젝트의 `title`, `description`, `context`, `video_url`, `project_url`, `category`, `detail` |

`site.json`의 `intro`는 홈페이지 About의 첫 문단이고, `research_focus`는 두 번째 문단입니다. 같은 About 안에 현재 직장 소개와 `education_note`, `interest_keywords` 태그가 이어집니다. 학력·소개 문단은 아래 Experience에서 반복하지 않습니다. `profile.json`의 `profile`은 검색·공유 미리보기용 요약입니다. 현재 직장 소개와 Experience의 현재 직장은 `experience`의 첫 번째 항목을 사용하며, 회사명은 `institution_full`이 있으면 이를 표시합니다. CV의 이름 아래에는 연락처만 표시하고, Research Interests는 4줄 정도의 연구 소개 문단입니다. 기관·기간이 겹치는 경력은 각각의 실제 활동으로 기록합니다.

CV 논문은 `profile.json`의 `manuscript`와 `publications`에서 수정합니다. CHI 원고의 저자는 `authors`, 상태는 `status`, 소제목은 `section_title`입니다. 논문은 제목·저자·학회/저널·게재 상태로 표기하고, 공동 제1저자 주석과 협업 역할처럼 필요한 정보만 `note`에 적습니다. `note_inline: true`이면 주석을 학회 정보와 같은 문단에 이어 표시합니다. Acta 논문의 `category: "collaboration"`은 HCI 논문 뒤의 협업 구분에 표시합니다. 사이트에서도 같은 `category`를 사용합니다.

데모와 워크숍은 `cv_presentations`의 전체 목록을 표시합니다. 수상·장학금은 `awards`의 `title`, `year`, `detail`에서 수정합니다. `research`, `methods`, `technical_skills`에는 이전 노트가 남아 있지만 현재 CV에는 표시하지 않습니다. 공개 CV와 사이트에는 업데이트 날짜와 코드 GitHub 프로필 링크를 표시하지 않습니다.

**사이트 논문 목록과 CV 논문 목록은 각각 편집합니다.** 같은 논문의 제목·저자·게재 상태를 바꾸면 `site.json`과 `profile.json` 양쪽을 맞춰 주세요. 홈페이지의 짧은 소개와 CV의 Research Interests도 별도 문구입니다. 연락처와 경력은 `profile.json`을 수정하면 양쪽에 반영됩니다.

전화번호를 바꿀 때 `phone`은 화면에 보일 번호, `phone_uri`는 클릭해 전화할 국제 형식 번호입니다. JSON의 항목 이름과 따옴표·쉼표 구조는 유지하고, 문장 안에 큰따옴표를 쓸 때는 `\"`로 적으세요.

## 수정 내용 반영하기

1. JSON 파일을 수정하고 저장합니다.
2. 이 폴더의 **`Update-Website.cmd`를 더블클릭**합니다.
3. 완료 메시지 후 로컬 미리보기를 새로고침하거나 `index.html`과 `Heeyeon_Kim_CV.pdf`를 엽니다.

실행 파일은 로컬 사이트 생성 → CV PDF 생성 → 링크와 데이터 반영 확인을 차례로 실행합니다. GitHub 푸시나 배포는 실행하지 않습니다. Python 실행 파일은 이 PC의 Codex 번들 경로를 먼저 사용하고, 없으면 `python`을 사용합니다.

`index.html`, `projects.html`, `projects/` 안의 상세 HTML, `Heeyeon_Kim_CV.pdf`는 생성 결과물입니다. 직접 고친 내용은 다음 생성 때 덮어쓰이므로 문구 수정은 위의 JSON 파일에서 해 주세요. 수정 후 CV의 페이지 수와 줄바꿈도 확인하세요.

터미널에서 개별 실행할 수도 있습니다:

```sh
python scripts/build.py
python scripts/generate_cv.py
python scripts/check_site.py
```

The page builder and checks use Python's standard library. PDF generation requires `reportlab` (`python -m pip install reportlab`).

현재 페이지의 색상·글꼴·간격은 `assets/css/editorial.css`, HTML 구조는 `scripts/editorial.py`, 페이지 생성·메타데이터는 `scripts/build.py`에서 수정합니다. CV의 강조색·글자 크기·여백·섹션 배치는 `scripts/generate_cv.py`에서 수정합니다. 사진과 연구 이미지는 `assets/media/`, 자체 호스팅 글꼴과 OFL 라이선스는 `assets/fonts/`에 있습니다. 핵심 내용과 메뉴는 JavaScript 없이도 표시되며, `assets/js/portrait.js`는 사진의 클릭·터치 전환과 키보드 동작만 처리합니다.

About은 이름·소개·구체적인 연구 관심사·현재 업무와 학력·키워드 태그를 한 영역에 모읍니다. 오른쪽의 기본 얼굴 사진(`portrait-face.jpg`)에 마우스를 올리거나 키보드로 포커스하면 VR 사진(`portrait-vr.png`)으로 전환됩니다. 터치·클릭은 VR 사진을 유지하거나 해제합니다. 흑백과 크롭은 CSS에서만 적용하므로 원본 사진 파일은 보존됩니다. 논문 목록은 그림과 설명을 일정하게 정렬하고, 심사 중 원고·HCI 논문·학제 간 협업을 구분합니다. 논문 그림을 클릭하면 원본 이미지가 새 탭에서 열립니다. Acta Materialia의 `assets/media/acta2026.jpg`는 제공된 그래픽 초록을 수정 없이 복사한 파일입니다.

## Preview

```sh
python -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765 and check desktop and mobile layouts before committing. The CV is available at `Heeyeon_Kim_CV.pdf`, preserving the original URL.

The homepage has a short profile, a publication list, and recent experience. Detailed education, internships, and honors remain in the CV. The separate `projects.html` page covers two research-internship projects and four design/course projects. It has no introductory subtitle or separate Role/Team labels. Descriptions lead with the purpose and interaction concept; implementation tool lists and unfamiliar app names are omitted. The AR pet is already represented by the Walk With Me paper on the homepage. The CHI 2027 demo links to a public Google Drive viewer; private Google Sites editor/preview links are source material only and are not published.

Two project details are generated from the `detail` objects in `data/other_projects.json`: `projects/hand-gesture-communication.html` and `projects/ecg-ar-biofeedback.html`. Their figures are extracted from the owner's original project documents and stored in `assets/media/projects/`; the complete PDFs are stored in `assets/documents/`. These pages and documents are served locally and do not depend on the old Google Sites pages or Google Drive embeds. Keep evaluation plans distinct from completed results when editing the hand-gesture page.

The profile distinguishes completed VR/MR social-touch work from research interests and future expansion into AI agent interaction. Keep this distinction when updating the copy.

## Local style comparison

Run `python scripts/build_style_previews.py` to generate three local design options from the same content. Open `http://127.0.0.1:8765/.site-preview/styles/` to compare the homepage and Other Projects in desktop and mobile previews.

- A: Clean Academic — portrait beside the introduction, white background, blue links.
- B: Modern Sidebar — persistent profile column beside the research content.
- C: Quiet Editorial — warm background, serif headings, two-column publication and project layouts.

These are the older November 29 options. Each option has a working homepage and projects page. The generated comparison is under the ignored `.site-preview/` directory. This comparison command does not change the selected design or deploy anything.

The December 1 design study is at `.site-preview/design-directions-20261201/index.html`: Editorial Research, Swiss Index, and Research Gallery. The owner selected Editorial Research with the Swiss Index publication layout, then requested that research interests and education stay together in About and that keywords return as tags. The selected combination is now built into the main local pages. The earlier candidate previews remain available for comparison.

## Publication states

Keep manuscripts under review clearly separate from accepted or published work. The CHI 2027 author list is Heeyeon Kim and Chaeyong Park, as provided by the owner. The Acta Materialia article is in press and appears under interdisciplinary collaboration with a brief statement of the machine-learning guidance role. No unpublished manuscript PDF or application statement is included in this repository.

## Deployment

Review the local preview with the site owner and obtain explicit approval before pushing or deploying. Commit the generated `index.html`, PDF, and source changes together. Once approved, pushing to `main` triggers the existing GitHub Pages deployment. `.nojekyll` ensures the site is served as static content.

## Assets

Research illustrations and the profile photograph come from Heeyeon Kim's existing website and supplied research material. The 2026 redesign uses original HTML/CSS. Legacy HTML5 UP Miniport assets remain in the repository with their original license notices, but are no longer loaded by the website.
