"""The developer docs page: /docs/ (en), /ko/docs/, /ja/docs/.

Input
  content/docs.json   page text in ko/en/ja and the grouped list of repository documents

The page is an index, not a copy: every entry links to the document in the GitHub repository on
the stable branch, so the repository stays the only place the documents are written.
"""

from __future__ import annotations

import json
from pathlib import Path

import build as site
import doc_shell

DOCS = site.CONTENT / "docs.json"

PAGE_CSS = """
.docs-note { margin-top: 20px; font-size: 15px; color: var(--muted); }
.docs-group { margin-top: 44px; }
.docs-group h2 { font-size: 24px; line-height: 1.4; }
.docs-links { margin-top: 12px; border-top: 1px solid var(--line); }
.docs-links li { border-bottom: 1px solid var(--line); }
.docs-links a { display: grid; grid-template-columns: minmax(0, 15rem) minmax(0, 1fr); gap: 4px 24px; padding: 14px 8px; color: var(--text); text-decoration: none; border-radius: var(--r-btn); }
.docs-links a:hover { background: var(--surface); }
.docs-links b { display: flex; align-items: center; gap: 6px; font-size: 16px; color: var(--head); }
.docs-links b .i { width: 14px; height: 14px; color: var(--muted); flex: none; }
.docs-links span { font-size: 15px; }
.docs-links code { grid-column: 2; justify-self: start; font-size: 13px; color: var(--muted); overflow-wrap: anywhere; }
@media (max-width: 640px) { .docs-links a { grid-template-columns: 1fr; } .docs-links code { grid-column: 1; } }
"""


def load() -> dict:
    docs = json.loads(DOCS.read_text(encoding="utf-8"))
    if docs.get("schema_version") != 1:
        raise site.ContentError("content/docs.json: schema_version must be 1")
    site.need_langs(docs, "content/docs.json")
    for lang in site.LANGS:
        for key in ("htmlTitle", "description", "title", "lead", "langNote", "footer"):
            if key not in docs[lang]:
                raise site.ContentError(f"content/docs.json.{lang}: missing {key}")
    for group in docs["groups"]:
        site.need_langs(group["title"], f"content/docs.json.groups.{group['id']}.title")
        for item in group["items"]:
            site.need_langs(item, f"content/docs.json.groups.{group['id']}.{item['path']}")
    return docs


def render(lang: str, docs: dict, icons: dict, css: str, js: str, version: str) -> str:
    t = docs[lang]
    esc = site.esc
    groups = []
    for g in docs["groups"]:
        links = "".join(
            f'<li><a href="{site.REPO}/blob/{docs["branch"]}/{item["path"]}">'
            f'<b>{esc(item[lang][0])}{icons["external-link"]}</b><span>{esc(item[lang][1])}</span>'
            f'<code>{esc(item["path"])}</code></a></li>'
            for item in g["items"]
        )
        groups.append(
            f'<section class="docs-group" id="{g["id"]}" aria-labelledby="{g["id"]}-h">'
            f'<h2 id="{g["id"]}-h">{esc(g["title"][lang])}</h2>'
            f'<ul class="docs-links">{links}</ul></section>'
        )
    note = f'<p class="docs-note">{esc(t["langNote"])}</p>' if t["langNote"] else ""
    main = f"""    <header class="doc-head" data-doc-head><h1>{esc(t["title"])}</h1>
    <p class="lead">{esc(t["lead"])}</p></header>
    {note}
    {"".join(groups)}"""
    toc = "".join(f'<li><a href="#{g["id"]}">{esc(g["title"][lang])}</a></li>' for g in docs["groups"])
    home = "/" + site.LANG_PATH[lang]
    ui = doc_shell.site_data()["ui"][lang]
    foot = f'<p>{esc(t["footer"])}</p><p><a href="{home}">{esc(ui["navHome"])}</a> · <a href="{site.REPO}">GitHub</a></p>'
    return doc_shell.page(
        lang=lang, current="docs", slug="docs/", icons=icons, css=css, js=js, version=version,
        title=t["htmlTitle"], description=t["description"], main=main, toc=toc,
        sub=f"<ol>{toc}</ol>", extra_css=PAGE_CSS, foot=foot,
    )


def build(icons: dict, css: str, js: str, version: str) -> list[tuple[Path, int]]:
    docs = load()
    written = []
    for lang in site.LANGS:
        page = render(lang, docs, icons, css, js, version)
        out = site.DIST / site.LANG_PATH[lang] / "docs" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        written.append((out, len(page.encode("utf-8"))))
    return written
