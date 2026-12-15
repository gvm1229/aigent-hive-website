"""The shared frame of the guide and docs pages: header, sidebar, content column, "On this page".

update_page.py (/update/) and docs_page.py (/docs/) fill the content column; this module owns
everything around it so both pages keep the same header and sidebar.
"""

from __future__ import annotations

import json

import build as site

CSS = """
/* Starlight-style guide layout. On wide screens the sidebar is fixed to the window from the
   header to the bottom edge, so it never scrolls away; the content and the footer sit to its
   right. On phones the sidebar is hidden and the header menu takes over. */
:root { --side-w: 18.75rem; --toc-w: 16rem; --pad-x: clamp(24px, 4vw, 64px); --title-h: 150px; }
html:has(body.has-side) { scroll-padding-top: calc(var(--nav-h) + var(--title-h) + 16px); }
.doc { display: grid; grid-template-columns: minmax(0, 1fr); min-height: calc(100vh - var(--nav-h)); padding-left: var(--side-w); }
.has-toc .doc { padding-right: var(--toc-w); }
.doc.no-toc { grid-template-columns: minmax(0, 1fr); }
.side { position: fixed; top: var(--nav-h); bottom: 0; left: 0; z-index: 10; width: var(--side-w); overflow-y: auto; overscroll-behavior: contain; padding: 24px 16px 40px; background: var(--surface); border-right: 1px solid var(--line); }
.side h2 { font-size: 15px; margin: 8px 8px 6px; color: var(--head); }
.side h2 + ul { margin-bottom: 20px; }
.side a { display: block; padding: 6px 10px; border-radius: var(--r-btn); color: var(--text); font-size: 15px; font-weight: 600; text-decoration: none; }
.side a:hover { color: var(--head); background: var(--well); }
.side a[aria-current="page"] { background: var(--well); color: var(--accent-text); }
.side ol { display: none; margin: 4px 0 4px 18px; padding-left: 8px; border-left: 1px solid var(--line); }
.side ol a { font-size: 14px; font-weight: 500; padding: 5px 10px; color: var(--muted); }
.doc-main { min-width: 0; padding: 24px var(--pad-x) 56px; }
.doc.no-toc .doc-main { max-width: 64rem; }
/* The page title stays pinned under the header while the page scrolls. */
/* The page title and its description stay pinned together under the header. --title-h is set
   from the real height by a small script so jump links land below it. */
.doc-head { position: sticky; top: var(--nav-h); z-index: 5; margin: 0 calc(-1 * var(--pad-x)); padding: 16px var(--pad-x) 18px; background: var(--bg); border-bottom: 1px solid var(--line); }
.doc-head h1 { font-size: 35px; line-height: 1.2; }
.doc-head .lead { margin-top: 10px; font-size: 16px; line-height: 1.65; }
/* Fixed to the window like the sidebar, so its border always runs to the bottom edge. */
.toc { position: fixed; top: var(--nav-h); bottom: 0; right: 0; z-index: 10; width: var(--toc-w); overflow-y: auto; overscroll-behavior: contain; padding: 32px 16px 40px; background: var(--bg); border-left: 1px solid var(--line); }
.toc h2 { font-size: 16px; margin-bottom: 10px; }
.toc a { display: block; padding: 5px 0; font-size: 14px; color: var(--muted); text-decoration: none; line-height: 1.5; }
.toc a:hover { color: var(--head); }
.toc a.is-case { color: var(--accent-text); font-weight: 700; }
.has-side .foot { margin-top: 0; margin-left: var(--side-w); }
.has-toc .foot { margin-right: var(--toc-w); }
@media (max-width: 1150px) {
  :root { --side-w: 16rem; }
  .has-toc .doc { padding-right: 0; }
  .has-toc .foot { margin-right: 0; }
  .toc { display: none; }
  .side ol { display: block; }
}
@media (max-width: 800px) {
  .doc, .doc.no-toc { padding-left: 0; }
  .side { display: none; }
  .has-side .foot { margin-left: 0; }
  :root { --pad-x: 16px; --title-h: 64px; }
  .doc-main { padding: 16px var(--pad-x) 48px; }
  .doc-head { padding: 12px var(--pad-x) 14px; }
  .doc-head h1 { font-size: 24px; }
  .doc-head .lead { margin-top: 6px; font-size: 14px; line-height: 1.6; }
}
"""

BOOT = (
    "(function(){var d=document.documentElement;try{var s=localStorage.getItem('aigent-hive-theme');"
    "if(s==='light'||s==='dark')d.dataset.theme=s;}catch(e){}})();"
)
SECTIONS = (("upgrade", "navUpgrade"), ("compare", "navCompare"), ("apps", "navApps"),
            ("faq", "navFaq"), ("install", "navInstall"))


def site_data() -> dict:
    return json.loads((site.CONTENT / "site.json").read_text(encoding="utf-8"))


def side(lang: str, ui: dict, current: str, sub: str = "") -> str:
    """Sidebar groups: the home page's sections, the guides, and the developer docs.

    `sub` is an <ol> of the current page's own sections, shown under its link on narrow screens.
    """
    esc = site.esc
    base = "/" + site.LANG_PATH[lang]
    start = "".join(f'<li><a href="{base}#{sid}">{esc(ui[key])}</a></li>' for sid, key in SECTIONS)

    def page(key: str, href: str, label: str) -> str:
        cur = ' aria-current="page"' if key == current else ""
        return f'<li><a href="{href}"{cur}>{esc(label)}</a>{sub if key == current else ""}</li>'

    return (
        f'<nav class="side" aria-label="{esc(ui["sideLabel"])}">'
        f'<h2>{esc(ui["sideStart"])}</h2><ul>{start}</ul>'
        f'<h2>{esc(ui["sideGuides"])}</h2><ul>{page("guide", base + "update/", ui["navGuide"])}</ul>'
        f'<h2>{esc(ui["sideDevs"])}</h2><ul>{page("docs", base + "docs/", ui["navDocs"])}</ul>'
        f"</nav>"
    )


def page(*, lang: str, current: str, slug: str, icons: dict, css: str, js: str, version: str,
         title: str, description: str, main: str, toc: str = "", toc_title: str = "", sub: str = "", extra_css: str = "",
         extra_js: str = "", head_extra: str = "", foot: str = "") -> str:
    """A whole guide-style page. `slug` is the page's folder, such as "update/"."""
    esc = site.esc
    data = site_data()
    ui = data["ui"][lang]
    icon = lambda name: icons[name]  # noqa: E731
    url = lambda code: site.SITE_URL + site.LANG_PATH[code] + slug  # noqa: E731
    href = lambda code: "/" + site.LANG_PATH[code] + slug  # noqa: E731
    langs = "".join(
        f'<li><a href="{href(code)}" hreflang="{code}" lang="{code}" data-lang="{code}"'
        f'{" aria-current=\"true\"" if code == lang else ""}>{site.LANG_NAMES[code]}</a></li>'
        for code in site.LANGS
    )
    alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="{url(c)}">' for c in site.LANGS)
    jp_font = (
        '<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard-jp/dist/web/variable/pretendardvariable-jp-dynamic-subset.min.css">'
        if lang == "ja" else ""
    )
    install = data["install"][0]["cmd"].replace("{v}", version)
    chip = site.chip_html(install, ui["copy"], ui["copied"], ui["copyFail"], icon)
    nav = site.top_nav(lang, ui, icon, current)
    toc_html = (
        f'<aside class="toc" aria-labelledby="toc-h"><h2 id="toc-h">{esc(toc_title or ui["onThisPage"])}</h2><ol>{toc}</ol></aside>'
        if toc else ""
    )
    home = "/" + site.LANG_PATH[lang]
    return f"""<!doctype html>
<html lang="{lang}" data-variant="a">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="aigent-hive-version" content="{version}">
<link rel="canonical" href="{url(lang)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{url("en")}">
{head_extra}<meta name="color-scheme" content="light dark">
<link rel="icon" type="image/png" href="/assets/hive-logo-64.png">
<script>{BOOT}</script>
<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
{jp_font}
<style>{css}{CSS}{extra_css}</style>
</head>
<body class="has-side{" has-toc" if toc else ""}">
<a class="skip" href="#main">{esc(ui["skip"])}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brandmark" href="{home}"><img src="/assets/hive-logo-64.png" alt="" width="28" height="28"><span>Aigent Hive</span></a>
    <nav class="nav" aria-label="{esc(ui["navLabel"])}"><ul>{nav}</ul></nav>
    <div class="tools">
      {chip}
      <span class="sep" aria-hidden="true"></span>
      <a class="icon-btn" href="{site.REPO}" aria-label="GitHub">{icon("github")}</a>
      <span class="sep" aria-hidden="true"></span>
      <details class="menu lang"><summary>{icon("languages")}<span class="sr-only">{esc(ui["langLabel"])}: </span><span class="cur">{site.LANG_NAMES[lang]}</span>{icon("chevron-down")}</summary><ul>{langs}</ul></details>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="{esc(ui["themeLabel"])}">{icon("sun")}{icon("moon")}</button>
      <details class="menu mnav"><summary aria-label="{esc(ui["menu"])}">{icon("menu")}</summary><ul><li><a href="{home}">{esc(ui["navHome"])}</a></li>{nav}</ul></details>
    </div>
  </div>
</header>
<div class="doc{"" if toc else " no-toc"}">
  {side(lang, ui, current, sub)}
  <main id="main" class="doc-main" tabindex="-1">
{main}
  </main>
  {toc_html}
</div>
<footer class="foot">
  <div class="wrap foot-in">
    {foot}
  </div>
</footer>
<script>{js}</script>
<script>(function(){{var h=document.querySelector("[data-doc-head]");if(!h)return;var r=document.documentElement;function s(){{r.style.setProperty("--title-h",h.offsetHeight+"px");}}s();if(window.ResizeObserver)new ResizeObserver(s).observe(h);}})();</script>
{f"<script>{extra_js}</script>" if extra_js else ""}
</body>
</html>
"""
