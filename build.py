#!/usr/bin/env python3
"""Build the marketing site as static pages, one per language.

Inputs
  content/site.json              version-independent content (ko/en/ja)
  content/releases/<ver>.json    one file per Hive release that the site describes
  src/style.css, src/style-b.css, src/app.js
  assets/icons/<name>.svg        Lucide icons (lucide-static 0.469.0, ISC), inlined
  assets/brands/<name>.svg       provider icons (@lobehub/icons-static-svg 1.106.0, MIT), inlined
  assets/hive-logo-*.png         logo files copied to dist/assets/

Output
  dist/index.html (en), dist/ko/index.html, dist/ja/index.html
  dist/variants/b/...            design direction B with the same content, for comparison
  dist/<lang>/update/, dist/update.md   update help page (update_page.py)

The site's version is the highest version with a release content file, so a new npm version
never appears on the site until its content exists. Standard library only (Vercel runs this).
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SRC = ROOT / "src"
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"
LANGS = ("ko", "en", "ja")
LANG_NAMES = {"ko": "한국어", "en": "English", "ja": "日本語"}
LANG_PATH = {"en": "", "ko": "ko/", "ja": "ja/"}
SITE_URL = "https://aigent-hive-website.vercel.app/"
REPO = "https://github.com/gvm1229/aigent-hive"
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
TYPES = ("new", "improved", "fix")
STATUS_ICON = {"verified": "check-check", "works": "check", "unverified": "circle-dashed", "unsupported": "minus"}


class ContentError(Exception):
    pass


# ---------------------------------------------------------------- content loading

def vkey(v: str) -> tuple[int, int, int]:
    m = VERSION_RE.match(v)
    if not m:
        raise ContentError(f"not a stable version: {v!r}")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def need_langs(obj: object, where: str) -> None:
    if not isinstance(obj, dict) or any(lang not in obj for lang in LANGS):
        raise ContentError(f"{where}: needs {', '.join(LANGS)}")


def check_scenes(scenes: object, where: str) -> None:
    need_langs(scenes, where)
    ids = {lang: [s.get("id") for s in scenes[lang]] for lang in LANGS}  # type: ignore[index]
    if len({tuple(v) for v in ids.values()}) != 1:
        raise ContentError(f"{where}: scene ids differ between languages: {ids}")
    for lang in LANGS:
        for s in scenes[lang]:  # type: ignore[index]
            for key in ("id", "tab", "title", "lead", "before", "after", "notes"):
                if key not in s:
                    raise ContentError(f"{where}.{lang}.{s.get('id')}: missing {key}")


def top_nav(lang: str, ui: dict, icon, current: str | None = None) -> str:
    """Header links to the site's pages: the update guide, the developer docs and GitHub releases."""
    base = "/" + LANG_PATH[lang]
    pages = (("guide", base + "update/", ui["navGuide"]), ("docs", base + "docs/", ui["navDocs"]))
    items = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if key == current else ""}>{esc(label)}</a></li>'
        for key, href, label in pages
    )
    return items + f'<li><a href="{REPO}/releases">{esc(ui["navReleases"])}{icon("external-link")}</a></li>'


def check_reasons(table: dict, where: str) -> None:
    """Every "unsupported" cell says why; a bare red badge tells the reader nothing."""
    for lang in LANGS:
        for row in table[lang]:
            for key in ("c", "cl", "a"):
                if row[key][0] == "unsupported" and len(row[key]) < 2:
                    raise ContentError(f"{where}.{lang}: {row['f']!r} / {key} is unsupported with no reason")


def apps_table(apps: dict, version: str) -> dict:
    """The apps table for a site version: the newest entry in apps["versions"] at or below it.

    A table prepared for an upcoming release waits there and shows once that release's file is
    added; before that the base table is used.
    """
    ready = [k for k in apps.get("versions", {}) if vkey(k) <= vkey(version)]
    return apps["versions"][max(ready, key=vkey)] if ready else apps


def load_releases() -> list[dict]:
    releases = []
    for path in sorted((CONTENT / "releases").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        where = path.relative_to(ROOT).as_posix()
        if data.get("version") != path.stem:
            raise ContentError(f"{where}: version field must equal the file name")
        vkey(data["version"])
        vkey(data["previous"])
        for key in ("summary", "headline", "notes"):
            need_langs(data.get(key), f"{where}.{key}")
        for i, ch in enumerate(data.get("changes", [])):
            if ch.get("type") not in TYPES:
                raise ContentError(f"{where}.changes[{i}]: type must be one of {TYPES}")
            need_langs(ch, f"{where}.changes[{i}]")
        if not data.get("changes"):
            raise ContentError(f"{where}: changes is empty")
        check_scenes(data.get("scenes"), f"{where}.scenes")
        releases.append(data)
    if not releases:
        raise ContentError("content/releases has no release file")
    releases.sort(key=lambda r: vkey(r["version"]), reverse=True)
    for newer, older in zip(releases, releases[1:]):
        if newer["previous"] != older["version"]:
            raise ContentError(
                f"release {newer['version']} says previous {newer['previous']}, "
                f"but the next file is {older['version']}; add the missing release file"
            )
    return releases


def svg_clean(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return re.sub(r"\s+", " ", text).strip()


def root_attrs_drop(svg: str, names: str) -> str:
    """Drop attributes from the root <svg> tag only (child shapes keep their own width/height)."""
    end = svg.index(">")
    head = re.sub(r'\s(' + names + r')="[^"]*"', "", svg[:end])
    return head + svg[end:]


def load_icons() -> dict[str, str]:
    icons = {}
    for path in sorted((ASSETS / "icons").glob("*.svg")):
        svg = root_attrs_drop(svg_clean(path), "width|height")
        svg = re.sub(r'\sclass="([^"]*)"', lambda m: f' class="i {m.group(1)}"', svg, count=1)
        icons[path.stem] = svg.replace("<svg", '<svg aria-hidden="true" focusable="false"', 1)
    for path in sorted((ASSETS / "brands").glob("*.svg")):
        svg = root_attrs_drop(svg_clean(path), "width|height|style")
        svg = re.sub(r"<title>.*?</title>", "", svg)
        icons["brand-" + path.stem] = svg.replace(
            "<svg", '<svg class="brand" aria-hidden="true" focusable="false"', 1
        )
    return icons


# ---------------------------------------------------------------- rendering helpers

def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def fmt(s: str) -> str:
    """Escape text; `code` spans are the only inline markup allowed in content."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def chip_html(cmd: str, copy: str, copied: str, fail: str, icon) -> str:
    """Header command chip in the place of Tauri's search box: copies the npm install command."""
    return (
        f'<button type="button" class="chip" data-copy-text="{esc(cmd)}" data-copied="{esc(copied)}" '
        f'data-fail="{esc(fail)}" aria-label="{esc(copy)}: {esc(cmd)}">{icon("terminal")}<code>{esc(cmd)}</code>'
        f'<kbd>{icon("copy")}{icon("check")}<span data-copy-label>{esc(copy)}</span></kbd></button>'
    )


class Page:
    def __init__(self, lang: str, site: dict, releases: list[dict], icons: dict[str, str], base: str):
        self.lang = lang
        self.site = site
        self.releases = releases
        self.icons = icons
        self.base = base  # "/" or "/variants/b/"
        self.t = site["ui"][lang]
        self.v = releases[0]["version"]
        self.brand_ids = 0

    def i(self, name: str) -> str:
        if name not in self.icons:
            raise ContentError(f"unknown icon {name!r}")
        return self.icons[name]

    def brand(self, host_id: str) -> str:
        host = next(h for h in self.site["apps"]["hosts"] if h["id"] == host_id)
        svg = self.i(host["brand"])
        # Brand SVGs reuse mask/gradient ids; make each copy unique so the page stays valid.
        self.brand_ids += 1
        n = self.brand_ids
        svg = re.sub(r'id="([^"]+)"', lambda m: f'id="b{n}-{m.group(1)}"', svg)
        return re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#b{n}-{m.group(1)})", svg)

    def host_for_name(self, who: str) -> str | None:
        for h in self.site["apps"]["hosts"]:
            if h["name"] == who:
                return h["id"]
        return None

    def href(self, lang: str) -> str:
        return self.base + LANG_PATH[lang]

    def tt(self, key: str, **kw: str) -> str:
        s = self.t[key]
        for k, val in kw.items():
            s = s.replace("{" + k + "}", val)
        return s

    # ------------------------------------------------------------ scene pieces

    def term(self, lines: list[str]) -> str:
        out = []
        for line in lines:
            if line.startswith("$ "):
                out.append(f'<span class="p">$</span> {esc(line[2:])}')
            elif line.startswith("#"):
                out.append(f'<span class="hl">{esc(line[1:])}</span>')
            elif line.startswith("!"):
                out.append(f'<span class="dim">{esc(line[1:])}</span>')
            elif line.startswith("+ "):
                out.append(f'<span class="hl">+</span> {esc(line[2:])}')
            else:
                out.append(esc(line))
        return "\n".join(out)

    def item(self, it: dict) -> str:
        """One chat message. The person is on the right, the app and Hive on the left."""
        t = self.t
        kind = it["t"]
        if kind == "user":
            who = it.get("label") or t["me"]
            return f'<li class="msg me"><span class="sr-only">{esc(who)}: </span><div class="bubble">{fmt(it["s"])}</div></li>'
        if kind == "agent":
            who = it.get("label") or t["agent"]
            return f'<li class="msg bot"><span class="name">{esc(who)}</span><div class="bubble">{fmt(it["s"])}</div></li>'
        if kind == "term":
            return f'<li class="msg bot tool"><div class="bubble"><pre>{self.term(it["lines"])}</pre></div></li>'
        if kind == "hive":
            items = "".join(f"<li>{fmt(x)}</li>" for x in it["list"])
            return (
                f'<li class="msg bot hive"><span class="name"><img src="/assets/hive-logo-64.png" alt="" width="16" height="16">Hive</span>'
                f'<div class="bubble"><b>{esc(it["title"])}</b><ul>{items}</ul></div></li>'
            )
        if kind == "warn":
            body = "".join(f"<span>{fmt(x)}</span>" for x in it["lines"])
            return (
                f'<li class="msg bot warn"><span class="name">{self.i("triangle-alert")}{esc(it["title"])}</span>'
                f'<div class="bubble">{body}</div></li>'
            )
        if kind == "aside":
            return f'<li class="msg note"><span>{fmt(it["s"])}</span></li>'
        if kind == "list":
            rows = "".join(f"<tr><td><code>{esc(n)}</code></td><td>{esc(d)}</td></tr>" for n, d in it["rows"])
            return f'<li class="msg bot"><div class="bubble"><table class="palette"><caption>{esc(it["head"])}</caption>{rows}</table></div></li>'
        raise ContentError(f"unknown scene item type {kind!r}")

    def pane(self, side: str, data: dict, tag: str, plus_hive: bool) -> str:
        host = data.get("app") or self.host_for_name(data["who"])
        icon = self.brand(host) if host else ""
        hive = (
            f'<span class="plus">{esc(self.t["withHive"])}</span>' if plus_hive else ""
        )
        items = "".join(self.item(x) for x in data["items"])
        return (
            f'<article class="pane {side}">'
            f'<header class="pane-head"><span class="tag">{esc(tag)}</span>'
            f'<span class="who">{icon}{esc(data["who"])}{hive}</span></header>'
            f'<ol class="chat">{items}</ol>'
            f'<p class="outcome"><span class="lbl">{esc(self.t["result"])}</span><span>{esc(data["outcome"])}</span></p>'
            f"</article>"
        )

    def scene_panel(self, sc: dict, uid: str, before_tag: str, after_tag: str, intro: bool, attrs: str = "") -> str:
        t = self.t
        memory = ""
        if sc.get("memory"):
            chips = "".join(f"<code>{esc(m)}</code>" for m in sc["memory"])
            memory = f'<p class="memory"><span>{esc(t["memoryHead"])}</span>{chips}</p>'
        notes = "".join(f"<li>{fmt(n)}</li>" for n in sc["notes"])
        return (
            f'<div class="panel" role="tabpanel" id="p-{uid}" aria-labelledby="t-{uid}" tabindex="0"{attrs}>'
            f'<div class="panel-top"><h3>{esc(sc["title"])}</h3><p>{esc(sc["lead"])}</p></div>'
            f"{memory}"
            f'<div class="compare">{self.pane("before", sc["before"], before_tag, False)}'
            f'{self.pane("after", sc["after"], after_tag, intro)}</div>'
            f'<div class="callout notes"><span class="bar" aria-hidden="true"></span>{self.i("circle-help")}<div><b>{esc(t["limits"])}</b><ul>{notes}</ul></div></div>'
            f"</div>"
        )

    def tabs(self, uid: str, entries: list[tuple[str, str, str, str]]) -> str:
        """entries: (key, label, icon, extra attrs)."""
        buttons = "".join(
            f'<button type="button" role="tab" id="t-{uid}-{key}" aria-controls="p-{uid}-{key}"{attrs}>'
            f"{self.i(icon) if icon else ''}<span>{esc(label)}</span></button>"
            for key, label, icon, attrs in entries
        )
        return f'<div class="tabs" role="tablist" aria-label="{esc(self.t["scenesLabel"])}">{buttons}</div>'

    # ------------------------------------------------------------ sections

    def header(self) -> str:
        t = self.t
        nav = top_nav(self.lang, t, self.i)
        langs = "".join(
            f'<li><a href="{self.href(code)}" hreflang="{code}" lang="{code}" data-lang="{code}"'
            f'{" aria-current=\"true\"" if code == self.lang else ""}>{LANG_NAMES[code]}</a></li>'
            for code in LANGS
        )
        return f"""
<a class="skip" href="#main">{esc(t["skip"])}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brandmark" href="{self.href(self.lang)}"><img src="/assets/hive-logo-64.png" alt="" width="28" height="28"><span>Aigent Hive</span></a>
    <nav class="nav" aria-label="{esc(t["navLabel"])}"><ul>{nav}</ul></nav>
    <div class="tools">
      {self.chip()}
      <span class="sep" aria-hidden="true"></span>
      <a class="icon-btn" href="{esc(self.site["repo"])}" aria-label="GitHub">{self.i("github")}</a>
      <span class="sep" aria-hidden="true"></span>
      <details class="menu lang"><summary>{self.i("languages")}<span class="sr-only">{esc(t["langLabel"])}: </span><span class="cur">{LANG_NAMES[self.lang]}</span>{self.i("chevron-down")}</summary><ul>{langs}</ul></details>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="{esc(t["themeLabel"])}">{self.i("sun")}{self.i("moon")}</button>
      <details class="menu mnav"><summary aria-label="{esc(t["menu"])}">{self.i("menu")}</summary><ul>{nav}</ul></details>
    </div>
  </div>
</header>"""

    def chip(self) -> str:
        t = self.t
        cmd = self.site["install"][0]["cmd"].replace("{v}", self.v)
        return chip_html(cmd, t["copy"], t["copied"], t["copyFail"], self.i)

    def install_box(self, compact: bool) -> str:
        t = self.t
        methods = self.site["install"]
        tabs = "".join(
            f'<button type="button" role="tab" id="i-{compact}-{m["id"]}" data-install="{m["id"]}" '
            f'aria-selected="{"true" if m["id"] == "npm" else "false"}" aria-controls="ip-{compact}">{esc(t["installMethods"][m["id"]][0])}</button>'
            for m in methods
        )
        cmds = "".join(
            f'<template data-cmd="{m["id"]}" data-note="{esc(t["installMethods"][m["id"]][1])}">{esc(m["cmd"].replace("{v}", self.v))}</template>'
            for m in methods
        )
        npm = methods[0]["cmd"].replace("{v}", self.v)
        return f"""
<div class="install{' compact' if compact else ''}" data-install-box>
  <div class="install-tabs" role="tablist" aria-label="{esc(t["otherMethods"])}">{tabs}</div>
  <div class="install-panel" role="tabpanel" id="ip-{compact}">
    <p class="install-note" data-note>{esc(t["installMethods"]["npm"][1])}</p>
    <div class="cmdline"><pre data-cmdtext>{esc(npm)}</pre>
      <button type="button" class="btn small" data-copy data-copied="{esc(t["copied"])}" data-fail="{esc(t["copyFail"])}">{self.i("copy")}{self.i("check")}<span data-copy-label>{esc(t["copy"])}</span></button></div>
    <p class="sr-only" role="status" data-copy-status></p>
  </div>
  {cmds}
</div>"""

    def hero(self) -> str:
        t = self.t
        latest = self.releases[0]
        counts = {k: sum(1 for c in latest["changes"] if c["type"] == k) for k in TYPES}
        hosts = "".join(
            f'<li>{self.brand(h["id"])}<span>{esc(h["name"])}</span></li>' for h in self.site["apps"]["hosts"]
        )
        summary_key = "latestNoNew" if counts["new"] == 0 else "latestCounts"
        summary = self.tt(summary_key, new=str(counts["new"]), improved=str(counts["improved"]), fix=str(counts["fix"]))
        return f"""
<section class="hero">
  <div class="wrap">
    <h1 class="hero-name"><img src="/assets/hive-logo-192.png" alt="" width="88" height="88"><span>Aigent Hive</span></h1>
    <p class="tagline">{t["heroTitle"]}</p>
    <p class="lead">{esc(t["heroLead"])}</p>
    <div class="ctas">
      <a class="btn primary pill" href="#compare"><span>{esc(t["ctaNew"])}</span>{self.i("arrow-right")}</a>
      <a class="link" href="#upgrade">{self.i("refresh-cw")}<span>{esc(t["ctaUpdate"])}</span></a>
    </div>
    <div class="card install-card" id="get">
      <div class="card-head"><span class="tile">{self.i("terminal")}</span><h2>{esc(t["navInstall"])}</h2>
        <div class="end"><span class="fine">{esc(t["latestLabel"])}</span><a class="badge gold" href="#upgrade" title="{esc(latest["headline"][self.lang])} · {esc(summary)}">{esc(latest["version"])}</a></div></div>
      {self.install_box(True)}
      <div class="hosts"><span>{esc(t["worksWith"])}</span><ul>{hosts}</ul></div>
    </div>
  </div>
</section>"""

    def upgrade(self) -> str:
        t = self.t
        lang = self.lang
        rels = self.releases
        # "From" options: every release file except the newest, then "<oldest.previous> or earlier".
        options = [(r["version"], r["version"]) for r in rels[1:]]
        options.append((rels[-1]["previous"], self.tt("orEarlier", v=rels[-1]["previous"])))

        def counts_from(from_v: str) -> dict[str, int]:
            c = {k: 0 for k in TYPES}
            for r in rels:
                if vkey(r["version"]) > vkey(from_v):
                    for ch in r["changes"]:
                        c[ch["type"]] += 1
            return c

        default = len(options) - 1
        picker = "".join(
            f'<button type="button" data-from="{v}" data-label="{esc(label)}" aria-pressed="{"true" if n == default else "false"}" '
            f'data-counts="{",".join(str(x) for x in counts_from(v).values())}">{esc(label)}</button>'
            for n, (v, label) in enumerate(options)
        )
        first = counts_from(options[default][0])
        status = self.tt("upStatus", **{"from": options[default][1], "v": self.v, "new": str(first["new"]),
                                        "improved": str(first["improved"]), "fix": str(first["fix"])})
        big = "".join(
            f'<div class="big{" is-zero" if first[k] == 0 else ""}" data-big="{k}"><dd data-count="{k}">{first[k]}</dd><dt>{esc(t[label])}</dt></div>'
            for k, label in (("new", "countNew"), ("improved", "countImproved"), ("fix", "countFix"))
        )
        zero = f'<p class="zero" data-zero{"" if first["new"] == 0 else " hidden"}>{esc(t["zeroNewNote"])}</p>'

        groups = []
        for r in rels:
            rows = "".join(
                f'<li><span class="type {c["type"]}">{esc(t["type" + c["type"].capitalize()])}</span>'
                f"<span>{fmt(c[lang])}</span></li>"
                for c in sorted(r["changes"], key=lambda c: TYPES.index(c["type"]))
            )
            groups.append(
                f'<section class="rel" data-version="{r["version"]}">'
                f'<header><h3>{esc(r["version"])}</h3><time datetime="{r["date"]}">{r["date"]}</time>'
                f'<p>{esc(r["headline"][lang])}</p>'
                f'<a class="link" href="{esc(r["notes"][lang])}">{esc(t["releaseNotes"])}{self.i("external-link")}</a></header>'
                f'<ul class="changes">{rows}</ul></section>'
            )

        scene_entries = []
        panels = []
        for r in rels:
            for sc in r["scenes"][lang]:
                uid = f"u-{sc['id']}"
                attr = f' data-version="{r["version"]}"'
                scene_entries.append((sc["id"], sc["tab"], "", attr))
                panels.append(
                    self.scene_panel(
                        sc, uid, f'{t["before"]} · {r["previous"]}', f'{t["now"]} · {r["version"]}', False, attr
                    )
                )
        scenes = ""
        if panels:
            scenes = (
                f'<div class="scenes" data-scenes data-uid="u"><h3 class="sub">{esc(t["scenesHead"])}</h3>'
                f'{self.tabs("u", scene_entries)}{"".join(panels)}</div>'
            )

        history = "".join(
            f'<li><a href="{esc(r["notes"][lang])}"><b>{esc(r["version"])}</b><time datetime="{r["date"]}">{r["date"]}</time>'
            f"<span>{esc(r['summary'][lang])}</span></a></li>"
            for r in rels
        )
        return f"""
<section class="block" id="upgrade" aria-labelledby="up-h">
  <div class="wrap">
    <h2 id="up-h">{esc(self.tt("upTitle", v=self.v))}</h2>
    <div class="picker-row">
      <div class="picker" role="group" aria-label="{esc(t["pickLabel"])}" data-picker data-status="{esc(t["upStatus"]).replace("{v}", self.v)}"><span class="picker-k">{esc(t["pickLabel"])}</span>{picker}</div>
      <p class="fine">{esc(t["checkVersion"])} <code>hive --version</code></p>
    </div>
    <dl class="bignums">{big}</dl>
    <p class="sr-only" role="status" data-up-status>{esc(status)}</p>
    {zero}
    <h3 class="sub">{esc(t["changesHead"])}</h3>
    <div class="rels">{"".join(groups)}</div>
    {scenes}
    <details class="history"><summary>{self.i("history")}<span>{esc(t["historyHead"])}</span>{self.i("chevron-down")}</summary>
      <ul>{history}</ul>
      <a class="link" href="{esc(self.site["releasesUrl"])}">{esc(t["historyAll"])}{self.i("external-link")}</a>
    </details>
  </div>
</section>"""

    def compare(self) -> str:
        t = self.t
        scenes = self.site["intro"][self.lang]
        entries = [(sc["id"], sc["tab"], "", "") for sc in scenes]
        panels = "".join(
            self.scene_panel(sc, f"c-{sc['id']}", t["plain"], t["withHive"], False)
            for sc in scenes
        )
        return f"""
<section class="block" id="compare" aria-labelledby="cmp-h">
  <div class="wrap">
    <h2 id="cmp-h">{esc(t["cmpTitle"])}</h2>
    <p class="lead">{esc(t["cmpLead"])}</p>
    <p class="fine">{esc(t["illustrative"])}</p>
    <div class="scenes" data-scenes data-uid="c">{self.tabs("c", entries)}{panels}</div>
  </div>
</section>"""

    def apps(self) -> str:
        t = self.t
        hosts = self.site["apps"]["hosts"]
        head = "".join(f'<th scope="col"><span class="hcell">{self.brand(h["id"])}{esc(h["name"])}</span></th>' for h in hosts)
        table = apps_table(self.site["apps"], self.v)
        rows = []
        for row in table[self.lang]:
            cells = []
            for key in ("c", "cl", "a"):
                status, *note = row[key]
                note_html = f'<span class="cell-note">{fmt(note[0])}</span>' if note else ""
                host_name = next(h["name"] for h in hosts if h["id"] == {"c": "codex", "cl": "claude", "a": "antigravity"}[key])
                cells.append(
                    f'<td data-host="{esc(host_name)}"><span class="st {status}" title="{esc(t["statusHelp"][status])}">{self.i(STATUS_ICON[status])}{esc(t["status"][status])}</span>{note_html}</td>'
                )
            rows.append(f'<tr><th scope="row">{esc(row["f"])}</th>{"".join(cells)}</tr>')
        legend = "".join(
            f'<li><span class="st {k}">{self.i(STATUS_ICON[k])}{esc(t["status"][k])}</span>{esc(t["statusHelp"][k])}</li>'
            for k in ("verified", "works", "unverified", "unsupported")
        )
        return f"""
<section class="block" id="apps" aria-labelledby="apps-h">
  <div class="wrap">
    <h2 id="apps-h">{esc(t["appsTitle"])}</h2>
    <p class="lead">{esc(t["appsLead"])}</p>
    <div class="table-wrap card"><table class="support">
      <thead><tr><th scope="col">{esc(t["appsFeature"])}</th>{head}</tr></thead>
      <tbody>{"".join(rows)}</tbody></table></div>
    <ul class="legend">{legend}</ul>
    <div class="callout"><span class="bar" aria-hidden="true"></span>{self.i("triangle-alert")}<div><b>{esc(t["appsNoteTitle"])}</b><p>{esc(table["note"][self.lang])}</p></div></div>
  </div>
</section>"""

    def faq(self) -> str:
        t = self.t
        items = "".join(
            f'<details class="qa"><summary><span class="tile plain">{self.i(f["icon"])}</span>'
            f'<span class="qa-q"><b>{esc(f["q"])}</b><span>{fmt(f["a"])}</span></span>{self.i("chevron-down")}</summary>'
            f'<p>{fmt(f["more"])}</p></details>'
            for f in self.site["faq"][self.lang]
        )
        return f"""
<section class="block" id="faq" aria-labelledby="faq-h">
  <div class="wrap">
    <h2 id="faq-h">{esc(t["faqTitle"])}</h2>
    <p class="lead">{esc(t["faqLead"])}</p>
    <div class="faq">{items}</div>
  </div>
</section>"""

    def install(self) -> str:
        t = self.t
        steps = "".join(
            f'<li><span class="n" aria-hidden="true">{n}</span><div><h3>{esc(title)}</h3><p>{body}</p></div></li>'
            for n, (title, body) in enumerate(t["steps"], 1)
        )
        return f"""
<section class="block" id="install" aria-labelledby="ins-h">
  <div class="wrap">
    <h2 id="ins-h">{esc(t["installTitle"])}</h2>
    <p class="lead">{t["installLead"]}</p>
    <ol class="steps">{steps}</ol>
  </div>
</section>"""

    def footer(self) -> str:
        t = self.t
        langs = " · ".join(
            f'<a href="{self.href(c)}" hreflang="{c}" lang="{c}" data-lang="{c}">{LANG_NAMES[c]}</a>' for c in LANGS
        )
        return f"""
<footer class="foot">
  <div class="wrap foot-in">
    <p>{esc(self.tt("footer", v=self.v))}</p>
    <p><a href="{esc(self.site["repo"])}">GitHub</a> · <a href="{esc(self.site["releasesUrl"])}">Releases</a> · {esc(t["license"])}</p>
    <p class="langs">{langs}</p>
    <p class="fine">{esc(t["brandNote"])}</p>
  </div>
</footer>"""

    def document(self, css: str, js: str, variant: str) -> str:
        t = self.t
        canonical = SITE_URL + LANG_PATH[self.lang]
        alternates = "".join(
            f'<link rel="alternate" hreflang="{c}" href="{SITE_URL}{LANG_PATH[c]}">' for c in LANGS
        ) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}">'
        robots = '<meta name="robots" content="noindex">' if variant != "a" else ""
        jp_font = (
            '<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard-jp/dist/web/variable/pretendardvariable-jp-dynamic-subset.min.css">'
            if self.lang == "ja" else ""
        )
        boot = (
            "(function(){var d=document.documentElement;try{var s=localStorage.getItem('aigent-hive-theme');"
            "if(s==='light'||s==='dark')d.dataset.theme=s;}catch(e){}"
            + (
                "if(location.pathname===BASE){var q=new URLSearchParams(location.search).get('lang'),l=null;"
                "try{l=localStorage.getItem('aigent-hive-lang');}catch(e){}"
                "if(!l){var n=(navigator.languages&&navigator.languages[0])||navigator.language||'';n=n.toLowerCase().slice(0,2);"
                "if(n==='ko'||n==='ja')l=n;}if(q)l=q.toLowerCase();"
                "if(l==='ko'||l==='ja')location.replace(BASE+l+'/'+location.hash);}"
                if self.lang == "en" else ""
            )
            + "})();"
        ).replace("BASE", json.dumps(self.base))
        return f"""<!doctype html>
<html lang="{self.lang}" data-variant="{variant}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["htmlTitle"])}</title>
<meta name="description" content="{esc(t["description"])}">
<meta name="aigent-hive-version" content="{self.v}">
{robots}
<link rel="canonical" href="{canonical}">
{alternates}
<meta property="og:title" content="{esc(t["htmlTitle"])}">
<meta property="og:description" content="{esc(t["description"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}assets/hive-logo-192.png">
<meta name="color-scheme" content="light dark">
<link rel="icon" type="image/png" href="/assets/hive-logo-64.png">
<script>{boot}</script>
<link rel="stylesheet" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
{jp_font}
<style>{css}</style>
</head>
<body>
{self.header()}
<main id="main" tabindex="-1">
{self.hero()}
{self.upgrade()}
{self.compare()}
{self.apps()}
{self.faq()}
{self.install()}
</main>
{self.footer()}
<script>{js}</script>
</body>
</html>
"""


def main() -> int:
    try:
        releases = load_releases()
        site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
        for key in ("ui", "faq", "intro"):
            need_langs(site.get(key), f"content/site.json.{key}")
        need_langs(site["apps"], "content/site.json.apps")
        check_reasons(site["apps"], "content/site.json.apps")
        for ver, table in site["apps"].get("versions", {}).items():
            check_reasons(table, f"content/site.json.apps.versions.{ver}")
            need_langs(table, f"content/site.json.apps.versions.{ver}")
            need_langs(table["note"], f"content/site.json.apps.versions.{ver}.note")
            for lang in LANGS:
                if len(table[lang]) != len(site["apps"][lang]):
                    raise ContentError(f"apps.versions.{ver}.{lang}: row count differs from the base table")
                for row in table[lang]:
                    for key in ("c", "cl", "a"):
                        if row[key][0] not in STATUS_ICON:
                            raise ContentError(f"apps.versions.{ver}.{lang}: unknown status {row[key][0]!r}")
        check_scenes(site["intro"], "content/site.json.intro")
        icons = load_icons()
        css_a = (SRC / "style.css").read_text(encoding="utf-8")
        css_b = css_a + "\n" + (SRC / "style-b.css").read_text(encoding="utf-8")
        js = (SRC / "app.js").read_text(encoding="utf-8")
        if DIST.exists():
            shutil.rmtree(DIST)
        written = []
        for variant, base, css in (("a", "/", css_a), ("b", "/variants/b/", css_b)):
            for lang in LANGS:
                page = Page(lang, site, releases, icons, base).document(css, js, variant)
                out = DIST / base.strip("/") / LANG_PATH[lang] / "index.html"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(page, encoding="utf-8")
                written.append((out, len(page.encode("utf-8"))))
        import update_page  # the update help page (OV170-103 in aigent-hive)

        written += update_page.build(icons, css_a, js, releases[0]["version"])
        import docs_page  # the developer docs index

        written += docs_page.build(icons, css_a, js, releases[0]["version"])
        (DIST / "assets").mkdir(parents=True, exist_ok=True)
        for name in ("hive-logo-64.png", "hive-logo-192.png"):
            shutil.copyfile(ASSETS / name, DIST / "assets" / name)
    except (ContentError, KeyError, StopIteration, json.JSONDecodeError) as exc:
        print(f"error: {exc!r}", file=sys.stderr)
        return 1
    for out, size in written:
        print(f"wrote {out.relative_to(ROOT).as_posix()} ({size:,} bytes)")
    print(f"site version {releases[0]['version']} (release files: {', '.join(r['version'] for r in releases)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
