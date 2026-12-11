# sytwu.github.io

Single-page personal site. All content lives in data.json, which is the only file you edit for
normal updates. index.html is the page skeleton, main.js renders data.json, style.css styles it,
assets/ holds the photo, logos, thumbnails and CV.

## Make it yours

Copy the repo and edit only these. main.js and style.css need no changes. In index.html, update the
static title, description and favicon to match "site" in data.json: link previews in Slack, Line
or X read them without running JavaScript.

- data.json: every word on the page, plus the tab title, description, favicon and footer under "site"
- assets/: photo, logos, thumbnails, favicons and CV.pdf
- cv/private.json: private CV fields such as your phone number. It is gitignored and optional

## site

| Key | Example | What it is |
| --- | --- | --- |
| title | "Li-Zhong Szu-Tu \| 司徒立中" | Browser tab title. Falls back to name |
| description | "Personal website of ..." | Search-result description |
| favicon | "assets/favicons/sad_tako.ico" | Tab icon |
| footer | "Last updated {date}. Design stolen from ..." | Footer text, inline HTML allowed. {date} becomes the current month and year |

## Header

| Key | Example | What it is |
| --- | --- | --- |
| name | "Li-Zhong Szu-Tu \| 司徒立中" | Your name, shown as the page heading and in the nav bar |
| title | "M.S. Student, NYCU" | One-line affiliation under the name |
| photo | "assets/profile.jpg" | Path to the profile photo |
| email | "rain.sytwu@gmail.com" | Your address, used for the mailto link |
| links | [{"label": "Email", "url": "mailto:..."}] | Icon row under the photo. Delete an entry to drop the icon |

## nav

| Key | Example | What it is |
| --- | --- | --- |
| label | "About" | Button text |
| href | "#news" | On-page jump: #about, #news, #publications, #projects, #experience, #other-projects |
| url | "https://github.com/sytwu" | External link instead of href |

Removing an entry only removes the button. The section itself still renders.

## bio and affiliations

| Key | Example | What it is |
| --- | --- | --- |
| bio | ["I am an M.S. student ...", "My research ..."] | About paragraphs, one string each, inline HTML allowed |
| affiliations[].name | "NYCU" | Institution name shown under the logo |
| affiliations[].role | "B.S., M.S. Student" | Your role there |
| affiliations[].dates | "2022 - Present" | Free text |
| affiliations[].logo | "assets/logos/NYCU.svg" | Image path |
| affiliations[].url | "https://www.nycu.edu.tw/" | Where the logo links to |

## news

| Key | Example | What it is |
| --- | --- | --- |
| newsCategories | ["Personal", "Research"] | Filter buttons, in display order. Leave it out and the buttons are derived from the categories actually used |
| news[].date | "Jun 2026" | Parsed for the month and year badge |
| news[].category | "Research" | Must match a category, or the item hides under every filter |
| news[].text | "Our paper was accepted to \<b>ICCV\</b>" | The entry itself, inline HTML allowed |

Newest first.

## publications, projects, otherProjects

Three lists of cards, same shape, newest first.

| Key | Example | What it is |
| --- | --- | --- |
| title | "Beyond Memorization: ..." | Card heading, inline HTML allowed |
| authors | "Li-Zhong Szu-Tu*, Yu-Lun Liu" | Comma-separated names. Optional on projects |
| venue | "ICCV DataCV Workshop, 2025" | Subtitle on publications, inline HTML allowed |
| role | "Data Mining and Deep Learning, 2026" | Subtitle on projects and otherProjects, in place of venue |
| description | "A 55,546-image benchmark ..." | Body text, inline HTML allowed |
| image | "assets/publications/BeyondMemo.jpg" | Thumbnail. Displayed at 150px wide, so a 320px source is plenty |
| video | "assets/projects/Illusion-Latent.mp4" | Thumbnail clip, autoplays muted on scroll. Wins over image when both are set |
| highlight | true | Gives the card a light purple background |
| categories | ["3D"] | Category tabs this card shows under. Needs the section's order list below |
| links[] | [{"label": "code", "url": "https://..."}] | Row of buttons. Each needs label and url, plus an optional icon to override the icons map |

A missing image or video renders a grey box.

Category tabs appear under a heading when its order list is set: projectCategories (e.g.
["Image Generation", "3D", "LLM"]) for Projects and publicationCategories for Publications. The
first tab is always All. otherProjectsNote is an optional line under the Other Projects heading.

## experience

One list of cards, grouped on the page under a heading per type, in order of first appearance.
The cards look like project cards, without the tinted background. Empty fields render nothing.

| Key | Example | What it is |
| --- | --- | --- |
| type | "Teaching Assistant" | Group heading, e.g. Teaching Assistant or Reviewing |
| code | "CSIC30191" | Course code, written before the name in the card title. Optional |
| name | "Image and Video Generation" | Course, venue or journal |
| org | "NYCU" | Institution, shown as "NYCU, Fall 2026" under the title. Optional |
| term | "Fall 2026" | Semester or year, e.g. "Spring 2025" or "2027" |
| instructor | "Yu-Lun Liu" | Shown after the title as "(Instructor: ...)", linked through authorLinks. Optional |
| url | "https://..." | Links the card title. Optional |
| image | "assets/teaching/IVG-Fall2026-Lab3-thumb.jpg" | Thumbnail, 150px wide like card images. A missing image renders a grey box |
| description | "I ran Lab 3 on ..." | One line on what you did, inline HTML allowed |
| links[] | [{"label": "slides", "url": "https://..."}] | Row of buttons, same as card links. Optional |

Newest first.

## Shared settings

| Key | Example | What it is |
| --- | --- | --- |
| me | "Li-Zhong Szu-Tu" | Your name exactly as written in the authors strings, so it gets auto-bolded |
| authorLinks | {"Yu-Lun Liu": "https://yulunalexliu.github.io/"} | Co-author name to homepage, auto-linked in every authors line |
| icons | {"paper": "pdf", "code": "github"} | Link label to icon, so you set it once instead of per link. The value is a built-in glyph name (listed at the top of main.js), an image path, or raw SVG path data. Labels match case-insensitively |

## CV

assets/CV.pdf is generated from the same data.json. The CV-only content (about text, skills,
education, awards, per-project dates) lives under the "cv" key, which the site ignores.
Publications, projects and teaching entries are picked from the site data by title or course name.

```bash
python3 cv/build_cv.py             # public: cv/cv.html and assets/CV.pdf, no phone number
python3 cv/build_cv.py --private   # adds cv/private.json (phone): cv/private/CV_private.pdf
```

Both check that the PDF is exactly one page. cv/private.json and cv/private/ are gitignored, so the
phone number never enters the repo. cv/private.json is just `{"phone": "..."}`.

It uses only the Python standard library and a headless Chromium, taken from $CHROME or else
`chromium` / `google-chrome` on PATH.

## Preview and deploy

```bash
# fetch() needs http, not file://
python3 -m http.server 8000

# auto-publishes to sytwu.github.io
git add -A && git commit -m "Update site" && git push
```
