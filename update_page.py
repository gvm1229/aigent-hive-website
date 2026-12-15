"""The update help page: /update/ (en), /ko/update/, /ja/update/ and /update.md.

Inputs
  content/update-help.json        canonical text, ko/en/ja, plus the English AI prompt
  content/update-help-codes.json  copy of the Hive CLI's code-to-section list
                                  (aigent-hive crates/hive-cli/src/update_help/codes.json)

Output
  dist/<lang>/update/index.html, dist/update.md, and content/update.md (the same Markdown,
  tracked so the CLI's GitHub fallback link works when the site is down).

The Hive CLI links failures to /update/?from=&to=&code=&os=#<section>. Every section the code
list names must exist in every language, or the build stops.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import build as site

HELP = site.CONTENT / "update-help.json"
CODES = site.CONTENT / "update-help-codes.json"
OS_ORDER = ("all", "windows", "unix")

PAGE_CSS = """
/* Starlight-style guide layout: sidebar, content, "On this page". */
.doc { display: grid; grid-template-columns: 18.75rem minmax(0, 1fr) 16rem; min-height: calc(100vh - var(--nav-h)); }
.side { position: sticky; top: var(--nav-h); align-self: start; height: calc(100vh - var(--nav-h)); overflow-y: auto; padding: 24px 16px 40px; background: var(--surface); border-right: 1px solid var(--line); }
.side h2 { font-size: 15px; margin: 8px 8px 6px; color: var(--head); }
.side h2 + ul { margin-bottom: 20px; }
.side a { display: block; padding: 6px 10px; border-radius: var(--r-btn); color: var(--text); font-size: 15px; font-weight: 600; text-decoration: none; }
.side a:hover { color: var(--head); background: var(--well); }
.side a[aria-current="page"] { background: var(--well); color: var(--accent-text); }
.side ol { display: none; margin: 4px 0 4px 18px; padding-left: 8px; border-left: 1px solid var(--line); }
.side ol a { font-size: 14px; font-weight: 500; padding: 5px 10px; color: var(--muted); }
.doc-main { min-width: 0; padding: 48px clamp(24px, 4vw, 64px) 80px; }
.doc-main > h1 { font-size: 35px; line-height: 1.2; }
.doc-main > .lead { margin-top: 16px; padding-bottom: 28px; border-bottom: 1px solid var(--line); }
.toc { position: sticky; top: var(--nav-h); align-self: start; max-height: calc(100vh - var(--nav-h)); overflow-y: auto; padding: 32px 16px 40px; border-left: 1px solid var(--line); }
.toc h2 { font-size: 16px; margin-bottom: 10px; }
.toc a { display: block; padding: 5px 0; font-size: 14px; color: var(--muted); text-decoration: none; line-height: 1.5; }
.toc a:hover { color: var(--head); }
.toc a.is-case { color: var(--accent-text); font-weight: 700; }
@media (max-width: 1150px) {
  .doc { grid-template-columns: 16rem minmax(0, 1fr); }
  .toc { display: none; }
  .side ol { display: block; }
}
@media (max-width: 800px) {
  .doc { grid-template-columns: 1fr; }
  .side { display: none; }
  .doc-main { padding: 32px 16px 64px; }
}
.help-case { margin-top: 28px; }
.help-case dl { display: grid; grid-template-columns: max-content 1fr; gap: 2px 16px; margin: 8px 0 0; font-size: 15px; }
.help-case dt { color: var(--muted); }
.help-case dd { margin: 0; font-family: var(--mono); color: var(--head); overflow-wrap: anywhere; }
.help-case [hidden] { display: none; }
.help-case a { display: inline-flex; margin-top: 10px; }
.help-steps { margin-top: 40px; display: grid; }
.help-steps > li { position: relative; padding: 0 0 48px 52px; scroll-margin-top: calc(var(--nav-h) + 16px); }
.help-steps > li::before { content: ""; position: absolute; left: 15px; top: 40px; bottom: 8px; width: 1px; background: var(--line-strong); }
.help-steps > li:last-child::before { display: none; }
.help-steps .n { position: absolute; left: 0; top: 2px; width: 31px; height: 31px; display: inline-flex; align-items: center; justify-content: center; border-radius: 50%; background: var(--well); border: 1px solid var(--line-strong); font-size: 14px; font-weight: 700; color: var(--head); font-variant-numeric: tabular-nums; }
.help-steps > li.is-case .n, .help-steps > li:target .n { background: var(--accent); color: var(--on-accent); border-color: var(--accent-edge); }
.help-steps h2 { font-size: 24px; line-height: 1.4; }
.help-steps p { margin: 10px 0 0; }
.help-cmds { display: grid; gap: 12px; margin-top: 16px; }
.help-cmd .frame-head .btn { min-height: 32px; }
.help-prompt { margin-top: 16px; }
.help-prompt pre { white-space: pre-wrap; word-break: normal; overflow-wrap: anywhere; }
"""

PAGE_JS = """
(() => {
  const safe = (v) => (v && /^[A-Za-z0-9.+_-]{1,64}$/.test(v) ? v : null);
  const q = new URLSearchParams(location.search);
  const box = document.querySelector("[data-case]");
  const codes = JSON.parse(box ? box.dataset.codes : "{}");
  const code = safe(q.get("code"));
  const anchor = location.hash.slice(1) || (code && codes[code]) || "";
  const step = anchor ? document.getElementById(anchor) : null;
  let shown = false;
  ["from", "to", "code", "os"].forEach((k) => {
    const v = safe(q.get(k));
    const row = box && box.querySelector(`[data-case-${k}]`);
    if (!row) return;
    if (v) { row.querySelector("dd").textContent = v; row.hidden = false; shown = true; }
  });
  if (box && shown) {
    box.hidden = false;
    const jump = box.querySelector("[data-case-jump]");
    if (step && step.closest(".help-steps")) { jump.href = "#" + step.id; jump.hidden = false; step.classList.add("is-case"); document.querySelectorAll(`.toc a[href="#${step.id}"]`).forEach((a) => a.classList.add("is-case")); }
  }
  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    const pre = document.getElementById(btn.dataset.copyTarget);
    const label = btn.querySelector("[data-copy-label]");
    const status = (btn.closest(".frame") || btn.parentElement).querySelector("[data-copy-status]");
    const words = label.textContent;
    btn.addEventListener("click", async () => {
      let ok = true;
      try { await navigator.clipboard.writeText(pre.textContent); } catch (e) { ok = false; }
      const msg = ok ? btn.dataset.copied : btn.dataset.fail;
      label.textContent = msg;
      if (status) status.textContent = msg;
      btn.classList.toggle("done", ok);
      setTimeout(() => { label.textContent = words; btn.classList.remove("done"); if (status) status.textContent = ""; }, 1800);
    });
  });
})();
"""


def load() -> dict:
    help_text = json.loads(HELP.read_text(encoding="utf-8"))
    codes = json.loads(CODES.read_text(encoding="utf-8"))
    if help_text.get("schema_version") != 1 or codes.get("schema_version") != 1:
        raise site.ContentError("update help: schema_version must be 1")
    if not help_text.get("prompt", "").startswith("Help me safely update Aigent Hive"):
        raise site.ContentError("update help: the AI prompt is missing")
    if not codes["page"].startswith(site.SITE_URL + "update/"):
        raise site.ContentError(f"update help codes: page must be {site.SITE_URL}update/")
    anchors = set(codes["anchors"])
    used = set(codes["codes"].values()) | set(codes["statuses"].values())
    if not used <= anchors:
        raise site.ContentError(f"update help codes: unknown anchors {sorted(used - anchors)}")
    site.need_langs(help_text, "content/update-help.json")
    ids = None
    for lang in site.LANGS:
        page = help_text[lang]
        for key in ("skip", "htmlTitle", "description", "title", "lead", "yourCase", "caseLabels", "caseJump",
                    "onThisPage", "os", "copy", "copied", "copyFail", "home", "markdown", "footer", "sections",
                    "groupStart", "groupGuides"):
            if key not in page:
                raise site.ContentError(f"content/update-help.json.{lang}: missing {key}")
        these = [s["id"] for s in page["sections"]]
        if ids is None:
            ids = these
        elif these != ids:
            raise site.ContentError(f"content/update-help.json.{lang}: section ids differ from ko")
        missing = anchors - set(these)
        if missing:
            raise site.ContentError(f"content/update-help.json.{lang}: no section for {sorted(missing)}")
        for s in page["sections"]:
            for c in s["cmds"]:
                if c["os"] not in OS_ORDER:
                    raise site.ContentError(f"content/update-help.json.{lang}.{s['id']}: unknown os {c['os']}")
    if ids[-1] != "ai-prompt":
        raise site.ContentError("content/update-help.json: the AI prompt section comes last")
    return help_text


def url(lang: str) -> str:
    return site.SITE_URL + site.LANG_PATH[lang] + "update/"


def path(lang: str) -> str:
    return "/" + site.LANG_PATH[lang] + "update/"


def copy_button(page_text: dict, target: str, icons: dict) -> str:
    return (
        f'<button type="button" class="btn small" data-copy-target="{target}" '
        f'data-copied="{site.esc(page_text["copied"])}" data-fail="{site.esc(page_text["copyFail"])}">'
        f'{icons["copy"]}{icons["check"]}<span data-copy-label>{site.esc(page_text["copy"])}</span></button>'
    )


def render(lang: str, help_text: dict, icons: dict, css: str, js: str, version: str, codes: dict) -> str:
    t = help_text[lang]
    esc = site.esc

    def fmt(text: str) -> str:
        # Let long paths break after a slash instead of inside a word.
        return re.sub(r"<code>(.*?)</code>", lambda m: "<code>" + m.group(1).replace("/", "/<wbr>") + "</code>", site.fmt(text))

    langs = "".join(
        f'<li><a href="{path(code)}" hreflang="{code}" lang="{code}" data-lang="{code}"'
        f'{" aria-current=\"true\"" if code == lang else ""}>{site.LANG_NAMES[code]}</a></li>'
        for code in site.LANGS
    )
    alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="{url(c)}">' for c in site.LANGS)
    toc = "".join(
        f'<li><a href="#{s["id"]}">{fmt(s["title"])}</a></li>' for s in t["sections"]
    )
    case_rows = "".join(
        f'<div data-case-{k} hidden><dt>{esc(t["caseLabels"][k])}</dt><dd></dd></div>'
        for k in ("from", "to", "code", "os")
    )
    steps = []
    counter = 0
    for n, s in enumerate(t["sections"], 1):
        body = "".join(f"<p>{fmt(p)}</p>" for p in s["body"])
        cmds = []
        for c in sorted(s["cmds"], key=lambda c: OS_ORDER.index(c["os"])):
            counter += 1
            cid = f"c{counter}"
            label = t["os"][c["os"]] + (f' · {c["label"]}' if c.get("label") else "")
            cmds.append(
                f'<div class="frame help-cmd" data-os="{c["os"]}"><div class="frame-head"><span>{esc(label)}</span>'
                f'{copy_button(t, cid, icons)}</div><pre id="{cid}">{esc(c["cmd"])}</pre>'
                f'<p class="sr-only" role="status" data-copy-status></p></div>'
            )
        extra = ""
        if s["id"] == "ai-prompt":
            extra = (
                f'<div class="frame help-prompt"><div class="frame-head"><span lang="en">AI prompt · English</span>'
                f'{copy_button(t, "prompt", icons)}</div><pre id="prompt" lang="en">{esc(help_text["prompt"])}</pre>'
                f'<p class="sr-only" role="status" data-copy-status></p></div>'
            )
        cmd_block = f'<div class="help-cmds">{"".join(cmds)}</div>' if cmds else ""
        steps.append(
            f'<li id="{s["id"]}"><span class="n" aria-hidden="true">{n}</span><h2>{fmt(s["title"])}</h2>'
            f"{body}{cmd_block}{extra}</li>"
        )
    jp_font = (
        '<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard-jp/dist/web/variable/pretendardvariable-jp-dynamic-subset.min.css">'
        if lang == "ja" else ""
    )
    boot = (
        "(function(){var d=document.documentElement;try{var s=localStorage.getItem('aigent-hive-theme');"
        "if(s==='light'||s==='dark')d.dataset.theme=s;}catch(e){}})();"
    )
    home = "/" + site.LANG_PATH[lang]
    ui = json.loads((site.CONTENT / "site.json").read_text(encoding="utf-8"))["ui"][lang]
    sections = (("upgrade", "navUpgrade"), ("compare", "navCompare"), ("apps", "navApps"),
                ("faq", "navFaq"), ("install", "navInstall"))
    nav = "".join(f'<li><a href="{home}#{sid}">{esc(ui[key])}</a></li>' for sid, key in sections)
    start = "".join(f'<li><a href="{home}#{sid}">{esc(ui[key])}</a></li>' for sid, key in sections)
    step_links = "".join(f'<li><a href="#{s["id"]}">{fmt(s["title"])}</a></li>' for s in t["sections"])
    install = json.loads((site.CONTENT / "site.json").read_text(encoding="utf-8"))["install"][0]["cmd"].replace("{v}", version)
    chip = site.chip_html(install, t["copy"], t["copied"], t["copyFail"], lambda name: icons[name])
    return f"""<!doctype html>
<html lang="{lang}" data-variant="a">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["htmlTitle"])}</title>
<meta name="description" content="{esc(t["description"])}">
<meta name="aigent-hive-version" content="{version}">
<link rel="canonical" href="{url(lang)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{url("en")}">
<link rel="alternate" type="text/markdown" href="/update.md">
<meta name="color-scheme" content="light dark">
<link rel="icon" type="image/png" href="/assets/hive-logo-64.png">
<script>{boot}</script>
<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
{jp_font}
<style>{css}{PAGE_CSS}</style>
</head>
<body>
<a class="skip" href="#main">{esc(t["skip"])}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brandmark" href="{home}"><img src="/assets/hive-logo-64.png" alt="" width="28" height="28"><span>Aigent Hive</span></a>
    <nav class="nav" aria-label="{esc(ui["navLabel"])}"><ul>{nav}</ul></nav>
    <div class="tools">
      {chip}
      <span class="sep" aria-hidden="true"></span>
      <a class="icon-btn" href="https://github.com/gvm1229/aigent-hive" aria-label="GitHub">{icons["github"]}</a>
      <span class="sep" aria-hidden="true"></span>
      <details class="menu lang"><summary>{icons["languages"]}<span class="sr-only">{esc(ui["langLabel"])}: </span><span class="cur">{site.LANG_NAMES[lang]}</span>{icons["chevron-down"]}</summary><ul>{langs}</ul></details>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="{esc(ui["themeLabel"])}">{icons["sun"]}{icons["moon"]}</button>
      <details class="menu mnav"><summary aria-label="{esc(ui["menu"])}">{icons["menu"]}</summary><ul>{start}<li><a href="{path(lang)}" aria-current="true">{fmt(t["title"])}</a></li></ul></details>
    </div>
  </div>
</header>
<div class="doc">
  <nav class="side" aria-label="{esc(ui["navLabel"])}">
    <h2>{esc(t["groupStart"])}</h2><ul>{start}</ul>
    <h2>{esc(t["groupGuides"])}</h2>
    <ul><li><a href="{path(lang)}" aria-current="page">{fmt(t["title"])}</a><ol>{step_links}</ol></li></ul>
  </nav>
  <main id="main" class="doc-main" tabindex="-1">
    <h1>{fmt(t["title"])}</h1>
    <p class="lead">{fmt(t["lead"])}</p>
    <div class="callout help-case" data-case data-codes="{esc(json.dumps(codes["codes"]))}" hidden><span class="bar" aria-hidden="true"></span>{icons["circle-help"]}<div><b>{esc(t["yourCase"])}</b><dl>{case_rows}</dl><a class="btn small primary" href="#" data-case-jump hidden>{esc(t["caseJump"])}{icons["arrow-down"]}</a></div></div>
    <ol class="help-steps">{"".join(steps)}</ol>
  </main>
  <aside class="toc" aria-labelledby="toc-h"><h2 id="toc-h">{esc(t["onThisPage"])}</h2><ol>{toc}</ol></aside>
</div>
<footer class="foot">
  <div class="wrap foot-in">
    <p>{esc(t["footer"])}</p>
    <p class="help-foot-links"><a href="{home}">{esc(t["home"])}</a> · <a href="/update.md">{esc(t["markdown"])}</a> · <a href="https://github.com/gvm1229/aigent-hive">GitHub</a></p>
  </div>
</footer>
<script>{js}</script>
<script>{PAGE_JS}</script>
</body>
</html>
"""


def markdown(help_text: dict) -> str:
    t = help_text["en"]
    label = t["os"]
    lines = [
        f"# {t['title']}",
        "",
        "<!-- Generated from content/update-help.json by build.py; edit that file instead. -->",
        "",
        t["lead"],
        "",
        f"Web page (English, 한국어, 日本語): {url('en')}",
        "",
        "Every step keeps the user's settings, knowledge and projects. Reinstalling comes last.",
        "Run only the commands that match the actual installation (step 1 and step 2).",
        "",
    ]
    for n, s in enumerate(t["sections"], 1):
        lines += [f'<a id="{s["id"]}"></a>', "", f"## {n}. {s['title']}", ""]
        for p in s["body"]:
            lines += [p, ""]
        for c in sorted(s["cmds"], key=lambda c: OS_ORDER.index(c["os"])):
            name = label[c["os"]] + (f" · {c['label']}" if c.get("label") else "")
            lines += [f"{name}:", "", "```sh", c["cmd"], "```", ""]
        if s["id"] == "ai-prompt":
            lines += ["```text", help_text["prompt"], "```", ""]
    return "\n".join(lines).rstrip() + "\n"


def build(icons: dict, css: str, js: str, version: str) -> list[tuple[Path, int]]:
    help_text = load()
    codes = json.loads(CODES.read_text(encoding="utf-8"))
    written = []
    for lang in site.LANGS:
        page = render(lang, help_text, icons, css, js, version, codes)
        out = site.DIST / site.LANG_PATH[lang] / "update" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        written.append((out, len(page.encode("utf-8"))))
    text = markdown(help_text)
    for out in (site.DIST / "update.md", site.CONTENT / "update.md"):
        out.write_bytes(text.encode("utf-8"))
        written.append((out, len(text.encode("utf-8"))))
    return written
