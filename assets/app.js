// App logic: tab switching, load/save, theme toggle.
// Talks to Python via window.pywebview.api.

(() => {
  const state = {
    raw: "",
    dirty: false,
    mode: "rendered",
    path: "",
  };

  const $ = (sel) => document.querySelector(sel);
  const tabs = document.querySelectorAll(".tab");
  const views = {
    rendered: $("#rendered"),
    raw: $("#raw"),
    edit: $("#edit"),
  };
  const editor = $("#editor");
  const rawCode = $("#raw code");
  const saveBtn = $("#save");
  const titleEl = $("#title");
  const themeBtn = $("#theme");
  const revealBtn = $("#reveal");
  const statusEl = $("#status");

  function status(msg, isError = false, ms = 1600) {
    statusEl.textContent = msg;
    statusEl.classList.toggle("error", isError);
    statusEl.classList.add("show");
    clearTimeout(status._t);
    status._t = setTimeout(() => statusEl.classList.remove("show"), ms);
  }

  function setMode(mode) {
    state.mode = mode;
    tabs.forEach((t) => t.classList.toggle("active", t.dataset.mode === mode));
    Object.entries(views).forEach(([k, v]) => v.classList.toggle("active", k === mode));
    saveBtn.hidden = mode !== "edit";
    if (mode === "edit") {
      editor.value = state.raw;
      requestAnimationFrame(() => editor.focus());
    }
  }

  async function loadFromDisk() {
    if (!window.pywebview?.api) {
      titleEl.textContent = "pywebview API not ready";
      return;
    }
    const res = await window.pywebview.api.read();
    if (!res.ok) {
      titleEl.textContent = "Error";
      views.rendered.innerHTML = `<h1>Couldn't read file</h1><pre>${escapeHtml(res.error || "Unknown error")}</pre>`;
      return;
    }
    state.raw = res.raw;
    state.path = res.path;
    state.dirty = false;
    titleEl.textContent = res.name || res.path;
    document.title = `${res.name} — Markdown Viewer`;
    views.rendered.innerHTML = res.rendered;
    rawCode.textContent = res.raw;
    editor.value = res.raw;
  }

  async function saveToDisk() {
    const content = editor.value;
    saveBtn.disabled = true;
    saveBtn.textContent = "Saving…";
    const res = await window.pywebview.api.save(content);
    saveBtn.disabled = false;
    saveBtn.textContent = "Save";
    if (!res.ok) {
      status(res.error || "Save failed", true, 3500);
      return;
    }
    state.raw = content;
    state.dirty = false;
    views.rendered.innerHTML = res.rendered;
    rawCode.textContent = content;
    status("Saved");
  }

  async function rerenderFromEditor() {
    if (!window.pywebview?.api) return;
    const res = await window.pywebview.api.render(editor.value);
    if (res.ok) views.rendered.innerHTML = res.rendered;
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
    );
  }

  // Wire up UI.
  tabs.forEach((t) => t.addEventListener("click", () => setMode(t.dataset.mode)));

  saveBtn.addEventListener("click", saveToDisk);

  revealBtn.addEventListener("click", async () => {
    if (window.pywebview?.api) await window.pywebview.api.reveal_in_explorer();
  });

  themeBtn.addEventListener("click", () => {
    const root = document.documentElement;
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("md-viewer-theme", next); } catch {}
  });

  editor.addEventListener("input", () => {
    state.dirty = editor.value !== state.raw;
  });

  // Live re-render when leaving edit tab.
  document.querySelectorAll('[data-mode="rendered"], [data-mode="raw"]').forEach((t) =>
    t.addEventListener("click", () => {
      if (state.dirty) rerenderFromEditor();
      if (t.dataset.mode === "raw") rawCode.textContent = editor.value;
    })
  );

  // Keyboard: Ctrl+S to save, Ctrl+1/2/3 to switch tabs.
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      if (state.mode === "edit") saveToDisk();
    } else if ((e.ctrlKey || e.metaKey) && ["1", "2", "3"].includes(e.key)) {
      e.preventDefault();
      setMode({ "1": "rendered", "2": "raw", "3": "edit" }[e.key]);
    }
  });

  // System theme + last-used theme.
  const stored = (() => { try { return localStorage.getItem("md-viewer-theme"); } catch { return null; } })();
  if (stored) {
    document.documentElement.dataset.theme = stored;
  } else if (window.matchMedia?.("(prefers-color-scheme: dark)").matches) {
    document.documentElement.dataset.theme = "dark";
  }

  // pywebview's api becomes ready a tick after load.
  window.addEventListener("pywebviewready", loadFromDisk);
  // Fallback if event already fired.
  if (window.pywebview && window.pywebview.api) loadFromDisk();
})();
