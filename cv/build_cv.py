"""Build the one-page CV from ../data.json: writes cv/cv.html, prints it to assets/CV.pdf.

Usage: python3 cv/build_cv.py [expected_pages]   (Chromium from $CHROME, else chromium/google-chrome)
"""
import json
import os
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_CHROME = "/home/cookies/.cache/ms-playwright/chromium_headless_shell-1148/chrome-linux/headless_shell"

# Glyphs (24x24 path data, same as main.js) for contact rows and publication links.
P_PHONE = "M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"
P_MAIL = "M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z"
P_WEB = "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"
P_USER = "M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"
P_PDF = "M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z"
P_GITHUB = "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222 0 1.606-.014 2.898-.014 3.293 0 .322.216.694.825.576C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"
P_DB = "M12 3C7.58 3 4 4.34 4 6s3.58 3 8 3 8-1.34 8-3-3.58-3-8-3zM4 8v3c0 1.66 3.58 3 8 3s8-1.34 8-3V8c0 1.66-3.58 3-8 3s-8-1.34-8-3zm0 5v3c0 1.66 3.58 3 8 3s8-1.34 8-3v-3c0 1.66-3.58 3-8 3s-8-1.34-8-3z"
LINK_LOOK = {"paper": ("Paper", P_PDF), "code": ("GitHub", P_GITHUB), "dataset": ("Dataset", P_DB)}

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { width: 210mm; padding: 8mm 11mm 5mm;
  font-family: "Noto Sans", "DejaVu Sans", sans-serif; font-size: 8.6pt; line-height: 1.33; color: #111; }
a { color: inherit; }
p { margin: 0; }
header { display: flex; align-items: center; justify-content: space-between; padding: 0 4mm 3mm 3mm;
  border-bottom: 1.3px solid #222; }
h1 { font-size: 33pt; margin: 0; letter-spacing: -0.01em; line-height: 1.1; }
.contact { list-style: none; margin: 0; padding: 0; font-size: 10pt; line-height: 1.55; }
.contact li { display: flex; align-items: center; gap: 2.4mm; }
.dot { width: 4.6mm; height: 4.6mm; flex: none; }
.cols { display: grid; grid-template-columns: 46fr 54fr; margin-top: 3.2mm; }
.left { padding-right: 4.5mm; border-right: 1.3px solid #444; }
.right { padding-left: 4.5mm; }
h2 { font-size: 11pt; letter-spacing: 0.16em; margin: 2.8mm 0 1.2mm; }
section:first-child h2 { margin-top: 0; }
h2 span { color: #f0373a; }
.about { font-size: 9.4pt; }
.skills { columns: 3; margin: 0; padding-left: 5mm; font-size: 9.4pt; }
.item { margin-bottom: 1.7mm; }
.dates { font-size: 9.4pt; }
.line { font-size: 9.4pt; }
.edu .line { font-size: 9.1pt; }
.line, .ptitle { text-wrap: balance; }
.desc { font-size: 8.2pt; margin-top: 0.3mm; }
.awards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.4mm 3.2mm; text-align: center; }
.award { border: 1.2px solid #111; padding: 1.6mm 1.2mm; text-wrap: balance; font-size: 8.3pt; line-height: 1.3; }
.award b { display: block; text-decoration: underline; margin: 0.6mm 0; }
.venue { font-size: 9.6pt; }
.red-bold { color: #f0373a; font-weight: 400; }
.ptitle { font-size: 10pt; font-weight: 700; line-height: 1.3; }
.authors span { white-space: nowrap; }
.authors { font-size: 7.8pt; font-style: italic; margin: 0.8mm 0; }
.links { font-size: 8.6pt; margin-bottom: 0.8mm; }
.links a { display: inline-flex; align-items: center; gap: 1mm; text-decoration: underline; }
.links img, .links svg { width: 3.4mm; height: 3.4mm; }
.links .bar { margin: 0 1.2mm; }
.pub { margin-bottom: 1.8mm; }
.pub .desc + .desc { margin-top: 1mm; }
.proj { margin-bottom: 1.4mm; }
.pname { font-size: 9.6pt; font-weight: 700; }
.pname a { text-decoration: underline; }
.pmeta { font-size: 9.6pt; font-style: italic; }
"""


def svg(path, size_class="", circle=False):
    if circle:  # white glyph in a black disc, as in the contact list
        return ('<svg class="dot" viewBox="0 0 24 24"><circle cx="12" cy="12" r="12"/>'
                f'<path fill="#fff" transform="translate(5.5 5.5) scale(.54)" d="{path}"/></svg>')
    return f'<svg viewBox="0 0 24 24"><path d="{path}"/></svg>'


def heading(title):
    return f"<h2><span>{escape(title[:3])}</span>{escape(title[3:])}</h2>"


def find(items, ref, key):
    hits = [x for x in items if x.get(key, "").startswith(ref)]
    assert len(hits) == 1, f"cv ref {ref!r} matches {len(hits)} entries in {key}"
    return hits[0]


def first_url(links):
    return next((l["url"] for l in links if l.get("url", "").startswith("http")), "")


def authors_html(s, me):
    names = [f"<b>{escape(n)}</b>" if me and n.startswith(me) else escape(n) for n in s.split(", ")]
    return ", ".join(f"<span>{n}</span>" for n in names)


def build(d):
    cv, me = d["cv"], d["me"]
    contact = [
        (P_PHONE, f"Phone: {escape(cv['phone'])}"),
        (P_MAIL, f'Email: <a href="mailto:{escape(d["email"])}">{escape(d["email"])}</a>'),
        (P_WEB, f'Web: <a href="{escape(cv["web"])}">{escape(cv["web"])}</a>'),
        (P_USER, cv["headline"]),
    ]
    head = (f"<header><h1>{escape(me)}</h1><ul class=\"contact\">"
            + "".join(f"<li>{svg(p, circle=True)}<span>{t}</span></li>" for p, t in contact)
            + "</ul></header>")

    left = [f'<section>{heading("ABOUT ME")}<p class="about">{cv["about"]}</p></section>']
    left.append(f'<section>{heading("SKILLS")}<ul class="skills">'
                + "".join(f"<li>{escape(s)}</li>" for s in cv["skills"]) + "</ul></section>")

    edu = []
    for e in cv["education"]:
        score = ", ".join(x for x in [
            f"GPA: {escape(e['gpa'])}" if e.get("gpa") else "",
            f"Ranking: <b>{escape(e['ranking'])}</b>" if e.get("ranking") else ""] if x)
        edu.append(f'<div class="item edu"><div class="dates">[{escape(e["dates"])}]</div>'
                   + (f'<div class="line">{score}</div>' if score else "")
                   + f'<div class="line">{escape(e["school"])}, {escape(e["degree"])}</div></div>')
    left.append(f'<section>{heading("EDUCATION")}{"".join(edu)}</section>')

    exp = []
    for e in cv["experience"]:
        if e.get("ref"):  # a teaching entry from the site's Experience list
            x = find(d["experience"], e["ref"], "name")
            role = x["role"]
            where = "for " + " ".join(filter(None, [x.get("code"), x["name"]]))
        else:
            role, where = e["role"], e["where"]
        exp.append(f'<div class="item"><div class="dates">[{escape(e["dates"])}]</div>'
                   f'<div class="line"><b>{escape(role)}</b> {escape(where)}</div>'
                   + (f'<p class="desc">{escape(e["desc"])}</p>' if e.get("desc") else "") + "</div>")
    left.append(f'<section>{heading("EXPERIENCES")}{"".join(exp)}</section>')

    left.append(f'<section>{heading("AWARDS")}<div class="awards">' + "".join(
        f'<div class="award">[{escape(a["date"])}]<b>{escape(a["title"])}</b>{escape(a["detail"])}</div>'
        for a in cv["awards"]) + "</div></section>")

    pubs = []
    for c in cv["publications"]:
        p = find(d["publications"], c["ref"], "title")
        by_label = {l["label"].lower(): l for l in p["links"]}
        links = []
        for lab in c["links"]:
            l = by_label[lab.lower()]
            name, glyph = LINK_LOOK.get(lab.lower(), (l["label"], None))
            icon = f'<img src="../{escape(l["icon"])}" alt="">' if l.get("icon") else (svg(glyph) if glyph else "")
            links.append(f'<a href="{escape(l["url"])}">{icon}{escape(name)}</a>')
        pubs.append(f'<div class="pub"><div class="venue">{c.get("venue") or p["venue"]}</div>'
                    f'<div class="ptitle">{escape(p["title"])}</div>'
                    f'<div class="authors">{authors_html(p["authors"], me)}</div>'
                    f'<div class="links">{"<span class=bar>|</span>".join(links)}</div>'
                    f'<p class="desc">{escape(c["desc"])}</p><p class="desc">{escape(c["role"])}</p></div>')
    right = [f'<section>{heading("PUBLICATIONS")}{"".join(pubs)}</section>']

    projs = []
    for c in cv["projects"]:
        url = first_url(find(d["projects"], c["ref"], "title")["links"])
        name = f'<a href="{escape(url)}">{escape(c["name"])}</a>' if url else escape(c["name"])
        projs.append(f'<div class="proj"><div class="dates">[{escape(c["dates"])}]</div>'
                     f'<div><span class="pname">{name}</span> <span class="pmeta">- {escape(c["team"])}, {escape(c["tags"])}</span></div>'
                     f'<p class="desc">{escape(c["desc"])}</p></div>')
    right.append(f'<section>{heading("SELECTED PROJECTS")}{"".join(projs)}</section>')

    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{escape(me)} - CV</title>'
            f"<style>{CSS}</style></head><body>{head}"
            f'<div class="cols"><div class="left">{"".join(left)}</div><div class="right">{"".join(right)}</div></div>'
            "</body></html>")


def chrome():
    for c in [os.environ.get("CHROME"), DEFAULT_CHROME, shutil.which("chromium"), shutil.which("google-chrome")]:
        if c and os.path.exists(c):
            return c
    sys.exit("No Chromium found: set CHROME to a Chromium or headless_shell binary.")


def main():
    expected = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    d = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    html_path, pdf_path = HERE / "cv.html", ROOT / "assets" / "CV.pdf"
    html_path.write_text(build(d), encoding="utf-8")
    subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Self-check: the PDF exists and has the expected page count.
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf_path.read_bytes()))
    assert pages == expected, f"{pdf_path} has {pages} pages, expected {expected}"
    print(f"wrote {html_path.relative_to(ROOT)} and {pdf_path.relative_to(ROOT)} ({pages} page)")


if __name__ == "__main__":
    main()
