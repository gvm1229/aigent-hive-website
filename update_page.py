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
import doc_shell

HELP = site.CONTENT / "update-help.json"
CODES = site.CONTENT / "update-help-codes.json"
OS_ORDER = ("all", "windows", "unix")

PAGE_CSS = """
.help-case { margin-top: 28px; }
.help-case dl { display: grid; grid-template-columns: max-content 1fr; gap: 2px 16px; margin: 8px 0 0; font-size: 15px; }
.help-case dt { color: var(--muted); }
.help-case dd { margin: 0; font-family: var(--mono); color: var(--head); overflow-wrap: anywhere; }
.help-case [hidden] { display: none; }
.help-case a { display: inline-flex; margin-top: 10px; }
.help-steps { margin-top: 40px; display: grid; }
.help-steps > li { position: relative; padding: 0 0 48px 52px; }
.help-steps > li::before { content: ""; position: absolute; left: 15px; top: 40px; bottom: 8px; width: 1px; background: var(--line-strong); }
.help-steps > li:last-child::before { display: none; }
.help-steps > li:last-child { padding-bottom: 0; }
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
                    "onThisPage", "os", "copy", "copied", "copyFail", "home", "markdown", "footer", "sections"):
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
    step_links = "".join(f'<li><a href="#{s["id"]}">{fmt(s["title"])}</a></li>' for s in t["sections"])
    main = f"""    <header class="doc-head" data-doc-head><h1>{fmt(t["title"])}</h1>
    <p class="lead">{fmt(t["lead"])}</p></header>
    <div class="callout help-case" data-case data-codes="{esc(json.dumps(codes["codes"]))}" hidden><span class="bar" aria-hidden="true"></span>{icons["circle-help"]}<div><b>{esc(t["yourCase"])}</b><dl>{case_rows}</dl><a class="btn small primary" href="#" data-case-jump hidden>{esc(t["caseJump"])}{icons["arrow-down"]}</a></div></div>
    <ol class="help-steps">{"".join(steps)}</ol>"""
    home = "/" + site.LANG_PATH[lang]
    foot = (
        f'<p>{esc(t["footer"])}</p><p class="help-foot-links"><a href="{home}">{esc(t["home"])}</a> · '
        f'<a href="/update.md">{esc(t["markdown"])}</a> · <a href="{site.REPO}">GitHub</a></p>'
    )
    return doc_shell.page(
        lang=lang, current="guide", slug="update/", icons=icons, css=css, js=js, version=version,
        title=t["htmlTitle"], description=t["description"], main=main, toc=toc, toc_title=t["onThisPage"], sub=f"<ol>{step_links}</ol>",
        extra_css=PAGE_CSS, extra_js=PAGE_JS, foot=foot,
        head_extra='<link rel="alternate" type="text/markdown" href="/update.md">\n',
    )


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
