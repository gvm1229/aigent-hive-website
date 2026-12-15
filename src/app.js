(() => {
  const root = document.documentElement;
  root.classList.add("js");
  const store = {
    get: (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked */ } },
  };

  /* Theme: saved choice, else the system setting. */
  const themeBtn = document.querySelector("[data-theme-toggle]");
  const isDark = () => root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const syncTheme = () => themeBtn && themeBtn.setAttribute("aria-pressed", String(isDark()));
  if (themeBtn) {
    syncTheme();
    themeBtn.addEventListener("click", () => {
      root.dataset.theme = isDark() ? "light" : "dark";
      store.set("aigent-hive-theme", root.dataset.theme);
      syncTheme();
    });
  }

  /* Language links remember the choice so the root page stops redirecting. */
  document.querySelectorAll("a[data-lang]").forEach((a) => a.addEventListener("click", () => store.set("aigent-hive-lang", a.dataset.lang)));

  /* Close open menus on outside click, Escape or link choice. */
  const menus = [...document.querySelectorAll("details.menu")];
  document.addEventListener("click", (e) => menus.forEach((m) => { if (!m.contains(e.target)) m.open = false; }));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    menus.forEach((m) => { if (m.open) { m.open = false; m.querySelector("summary").focus(); } });
  });
  menus.forEach((m) => m.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => { m.open = false; })));

  /* Tabs: roving tabindex, arrows, Home and End. Hidden tabs are skipped. */
  function setupTabs(box, onChange) {
    const list = box.querySelector("[role=tablist]");
    const tabs = () => [...list.querySelectorAll("[role=tab]")].filter((t) => !t.hidden);
    const select = (tab, focus) => {
      [...list.querySelectorAll("[role=tab]")].forEach((t) => {
        const on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
      });
      if (focus) tab.focus();
      onChange(tab);
    };
    list.addEventListener("click", (e) => { const t = e.target.closest("[role=tab]"); if (t) select(t, false); });
    list.addEventListener("keydown", (e) => {
      const all = tabs();
      const i = all.indexOf(document.activeElement);
      if (i < 0) return;
      let n = null;
      if (e.key === "ArrowRight") n = (i + 1) % all.length;
      else if (e.key === "ArrowLeft") n = (i - 1 + all.length) % all.length;
      else if (e.key === "Home") n = 0;
      else if (e.key === "End") n = all.length - 1;
      if (n === null) return;
      e.preventDefault();
      select(all[n], true);
    });
    return { select, tabs };
  }

  /* Comparison scenes */
  const sceneBoxes = [...document.querySelectorAll("[data-scenes]")].map((box) => {
    const panels = [...box.querySelectorAll("[role=tabpanel]")];
    const api = setupTabs(box, (tab) => {
      panels.forEach((p) => { p.hidden = p.id !== tab.getAttribute("aria-controls"); });
    });
    const first = api.tabs()[0];
    if (first) api.select(first, false);
    return { box, api };
  });

  /* Upgrade picker: show releases newer than the chosen version and update the counts. */
  const picker = document.querySelector("[data-picker]");
  if (picker) {
    const cmp = (a, b) => {
      const x = a.split(".").map(Number), y = b.split(".").map(Number);
      for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i];
      return 0;
    };
    const apply = (btn) => {
      const from = btn.dataset.from;
      picker.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      const [n, imp, fix] = btn.dataset.counts.split(",");
      const set = (k, v) => { const el = document.querySelector(`[data-count="${k}"]`); if (el) el.textContent = v; };
      set("new", n); set("improved", imp); set("fix", fix);
      document.querySelectorAll("[data-big]").forEach((el) => {
        el.classList.toggle("is-zero", ({ new: n, improved: imp, fix })[el.dataset.big] === "0");
      });
      const status = document.querySelector("[data-up-status]");
      if (status) status.textContent = picker.dataset.status.replace("{from}", btn.dataset.label).replace("{new}", n).replace("{improved}", imp).replace("{fix}", fix);
      const zero = document.querySelector("[data-zero]");
      if (zero) zero.hidden = n !== "0";
      document.querySelectorAll("#upgrade [data-version]").forEach((el) => { el.hidden = cmp(el.dataset.version, from) <= 0; });
      const box = sceneBoxes.find((s) => s.box.closest("#upgrade"));
      if (box) {
        const visible = box.api.tabs();
        const current = visible.find((t) => t.getAttribute("aria-selected") === "true");
        box.api.select(current || visible[0], false);
      }
    };
    picker.addEventListener("click", (e) => { const b = e.target.closest("button[data-from]"); if (b) apply(b); });
    apply(picker.querySelector("button[aria-pressed=true]") || picker.querySelector("button[data-from]"));
  }

  /* Install boxes: pick the visitor's OS first, copy with a status message. */
  const os = (() => {
    const ua = navigator.userAgent || "";
    const plat = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
    if (/Android|iPhone|iPad|iPod/i.test(ua)) return "npm";
    if (/win/i.test(plat) || /Windows/i.test(ua)) return "ps";
    if (/mac/i.test(plat) || /Mac OS X/i.test(ua) || /linux/i.test(plat) || /Linux|X11/i.test(ua)) return "curl";
    return "npm";
  })();
  document.querySelectorAll("[data-install-box]").forEach((box) => {
    const pre = box.querySelector("[data-cmdtext]");
    const note = box.querySelector("[data-note]");
    const copyBtn = box.querySelector("[data-copy]");
    const label = box.querySelector("[data-copy-label]");
    const status = box.querySelector("[data-copy-status]");
    const words = { copy: label.textContent };
    const api = setupTabs(box, (tab) => {
      const tpl = box.querySelector(`template[data-cmd="${tab.dataset.install}"]`);
      pre.textContent = tpl.content.textContent || tpl.innerHTML;
      note.textContent = tpl.dataset.note;
    });
    const start = box.querySelector(`[data-install="${os}"]`);
    api.select(start || api.tabs()[0], false);
    const msg = (ok) => (ok ? copyBtn.dataset.copied : copyBtn.dataset.fail);
    copyBtn.addEventListener("click", async () => {
      let ok = true;
      try { await navigator.clipboard.writeText(pre.textContent); } catch (e) { ok = false; }
      label.textContent = msg(ok);
      status.textContent = msg(ok);
      copyBtn.classList.toggle("done", ok);
      setTimeout(() => { label.textContent = words.copy; copyBtn.classList.remove("done"); status.textContent = ""; }, 1800);
    });
  });
  document.querySelectorAll("[data-copy-text]").forEach((btn) => {
    const label = btn.querySelector("[data-copy-label]");
    const words = label.textContent;
    btn.addEventListener("click", async () => {
      let ok = true;
      try { await navigator.clipboard.writeText(btn.dataset.copyText); } catch (e) { ok = false; }
      label.textContent = ok ? btn.dataset.copied : btn.dataset.fail;
      btn.classList.toggle("done", ok);
      setTimeout(() => { label.textContent = words; btn.classList.remove("done"); }, 1800);
    });
  });
})();
