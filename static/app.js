/* PrismPDF Interactive Frontend Application */

(function () {
  "use strict";

  const TOOLS = [
    {
      id: "merge",
      name: "Merge PDFs",
      category: "organize",
      formatTag: "PDF + PDF",
      accent: "coral",
      accept: [".pdf"],
      multiple: true,
      keywords: "merge combine join bundle pdfs",
      desc: "Combine lecture slides, readings, and notes into one PDF.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/></svg>`,
    },
    {
      id: "edit",
      name: "Edit PDFs",
      category: "organize",
      formatTag: "ANNOTATE",
      accent: "lime",
      accept: [".pdf"],
      multiple: false,
      keywords: "edit annotate highlight rotate reorder delete pages pdf",
      desc: "Reorder, rotate, delete pages, and add study highlights or notes.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>`,
    },
    {
      id: "compress",
      name: "Compress PDFs",
      category: "organize",
      formatTag: "SHRINK SIZE",
      accent: "cyan",
      accept: [".pdf"],
      multiple: false,
      keywords: "compress shrink reduce size optimize pdf",
      desc: "Shrink oversized PDFs for fast portal and email uploads.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>`,
    },
    {
      id: "word-to-pdf",
      name: "Word to PDF",
      category: "to-pdf",
      formatTag: ".DOCX → .PDF",
      accent: "amber",
      accept: [".doc", ".docx"],
      multiple: false,
      keywords: "word docx doc to pdf essay report",
      desc: "Turn .doc or .docx essays and lab reports into clean PDFs.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>`,
    },
    {
      id: "images-to-pdf",
      name: "Images to PDF",
      category: "to-pdf",
      formatTag: ".IMG → .PDF",
      accent: "violet",
      accept: [".png", ".jpg", ".jpeg", ".webp"],
      multiple: true,
      keywords: "images photos scans jpg png webp to pdf",
      desc: "Bundle whiteboard photos and scanned notes into one PDF.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>`,
    },
    {
      id: "slides-to-pdf",
      name: "Slides to PDF",
      category: "to-pdf",
      formatTag: ".PPTX → .PDF",
      accent: "coral",
      accept: [".ppt", ".pptx"],
      multiple: false,
      keywords: "slides pptx ppt powerpoint deck to pdf",
      desc: "Export presentation decks into crisp, printable handouts.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>`,
    },
    {
      id: "pdf-to-word",
      name: "PDF to Word",
      category: "from-pdf",
      formatTag: ".PDF → .DOCX",
      accent: "cyan",
      accept: [".pdf"],
      multiple: false,
      keywords: "pdf to word docx editable extract text",
      desc: "Convert PDF handouts into editable Word documents or plain text.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22h14a2 2 0 0 0 2-2V7.5L14.5 2H6a2 2 0 0 0-2 2v4"/><polyline points="14 2 14 8 20 8"/><path d="M2 15h10"/><path d="m9 18 3-3-3-3"/></svg>`,
    },
    {
      id: "pdf-to-images",
      name: "PDF to images",
      category: "from-pdf",
      formatTag: ".PDF → .PNG",
      accent: "lime",
      accept: [".pdf"],
      multiple: false,
      keywords: "pdf to images png jpg export pages",
      desc: "Save individual PDF pages as sharp PNG or JPG images.",
      icon: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 14l3-3 4 4"/><path d="M14 13l2-2 3 3"/></svg>`,
    },
  ];

  const state = {
    backendOnline: false,
    capabilities: {},
    files: [],
    fileBlobs: new Map(),
    currentCategory: "all",
    searchQuery: "",
    activeToolId: null,
    selectedToolFileIds: [],
    editPages: [],
    editInspectFileId: null,
    lastFocusedElement: null,
  };

  // DOM helpers
  const $ = (id) => document.getElementById(id);

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
    const units = ["B", "KB", "MB", "GB"];
    let idx = 0;
    let val = bytes;
    while (val >= 1024 && idx < units.length - 1) {
      val /= 1024;
      idx += 1;
    }
    return `${val < 10 && idx > 0 ? val.toFixed(1) : Math.round(val)} ${units[idx]}`;
  }

  function fileMetaSummary(f) {
    const parts = [formatBytes(f.size)];
    if (f.pages) parts.push(`${f.pages} ${f.pages === 1 ? "page" : "pages"}`);
    if (f.width && f.height) parts.push(`${f.width}×${f.height}px`);
    if (f.source_tool && f.source_tool !== "upload") {
      parts.push(f.source_tool);
    }
    return parts.join(" • ");
  }

  function getToolById(id) {
    return TOOLS.find((t) => t.id === id);
  }

  function isToolReady(toolId) {
    if (!state.backendOnline) return false;
    const cap = state.capabilities[toolId];
    return Boolean(cap && cap.ready);
  }

  async function apiJson(url, options) {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => ({}));
    return { status: res.status, ok: res.ok, data };
  }

  async function refreshHealthAndFiles() {
    try {
      const [healthRes, filesRes] = await Promise.all([
        apiJson("/api/health"),
        apiJson("/api/files"),
      ]);
      if (healthRes.ok && healthRes.data.ok) {
        state.backendOnline = true;
        state.capabilities = healthRes.data.capabilities || {};
      } else {
        setOfflineState();
      }
      if (filesRes.ok && Array.isArray(filesRes.data.files)) {
        state.files = filesRes.data.files;
      }
    } catch {
      setOfflineState();
    }
    renderToolsGrid();
    renderHeroQueue();
    updateFilesBadge();
  }

  function setOfflineState() {
    state.backendOnline = false;
    state.capabilities = {};
  }

  function updateFilesBadge() {
    $("my-files-count").textContent = String(state.files.length);
  }

  // Upload & sample loading
  function showHeroStatus(label, pct, isError) {
    const box = $("hero-upload-status");
    const fill = $("hero-progress-fill");
    box.hidden = false;
    $("hero-status-label").textContent = label;
    $("hero-status-pct").textContent = isError ? "Error" : `${pct}%`;
    fill.style.width = `${pct}%`;
    fill.style.background = isError ? "var(--coral)" : "var(--lime)";
  }

  async function uploadFileList(fileList) {
    const files = Array.from(fileList || []);
    if (!files.length) return [];

    if (!state.backendOnline) {
      // Keep client-side metadata honestly without pretending server processing ran
      showHeroStatus("Stored in browser memory (start server.py to process)", 100, false);
      const localItems = files.map((f, idx) => {
        const dot = f.name.lastIndexOf(".");
        const ext = dot !== -1 ? f.name.slice(dot).toLowerCase() : "";
        return {
          id: `local_${Date.now()}_${idx}`,
          name: f.name,
          ext,
          size: f.size,
          pages: null,
          width: null,
          height: null,
          source_tool: "browser-only",
          localOnly: true,
        };
      });
      localItems.forEach((item, idx) => state.fileBlobs.set(item.id, files[idx]));
      state.files = [...localItems, ...state.files];
      renderHeroQueue();
      updateFilesBadge();
      return localItems;
    }

    showHeroStatus(`Uploading ${files.length} file${files.length > 1 ? "s" : ""}…`, 45, false);
    const form = new FormData();
    files.forEach((f) => form.append("files", f, f.name));

    try {
      const res = await apiJson("/api/files/upload", { method: "POST", body: form });
      if (!res.ok || !res.data.ok) {
        showHeroStatus(res.data.error || "Upload failed.", 100, true);
        return [];
      }
      const added = res.data.files || [];
      added.forEach((item, idx) => state.fileBlobs.set(item.id, files[idx]));
      state.files = [...added, ...state.files];
      showHeroStatus(`Uploaded ${added.length} file${added.length > 1 ? "s" : ""} ready`, 100, false);
      renderHeroQueue();
      updateFilesBadge();
      setTimeout(() => {
        $("hero-upload-status").hidden = true;
      }, 2200);
      return added;
    } catch {
      showHeroStatus("Could not reach local PrismPDF server.", 100, true);
      return [];
    }
  }

  async function removeFile(fileId) {
    state.fileBlobs.delete(fileId);
    if (state.backendOnline && !String(fileId).startsWith("local_")) {
      await fetch(`/api/files/${encodeURIComponent(fileId)}`, { method: "DELETE" }).catch(() => {});
    }
    state.files = state.files.filter((f) => f.id !== fileId);
    state.selectedToolFileIds = state.selectedToolFileIds.filter((id) => id !== fileId);
    renderHeroQueue();
    updateFilesBadge();
  }

  function renderHeroQueue() {
    const queuePanel = $("hero-queue");
    const listEl = $("hero-queue-list");
    const stepsEl = $("hero-next-steps");

    if (!state.files.length) {
      queuePanel.hidden = true;
      return;
    }

    queuePanel.hidden = false;
    $("hero-queue-title").textContent = `Workspace files (${state.files.length})`;

    listEl.innerHTML = state.files
      .map(
        (f) => `
      <div class="queue-item">
        <div class="queue-item-meta">
          <span class="queue-item-name" title="${escapeHtml(f.name)}">${escapeHtml(f.name)}</span>
          <span class="queue-item-sub">${escapeHtml(fileMetaSummary(f))}</span>
        </div>
        <div class="queue-actions">
          ${
            f.downloadUrl
              ? `<a href="${escapeHtml(f.downloadUrl)}" class="icon-btn" title="Download ${escapeHtml(f.name)}" aria-label="Download ${escapeHtml(f.name)}">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                </a>`
              : ""
          }
          <button type="button" class="icon-btn" data-remove-file="${escapeHtml(f.id)}" title="Remove ${escapeHtml(f.name)}" aria-label="Remove ${escapeHtml(f.name)}">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
      </div>`
      )
      .join("");

    // Suggest tools based on file extensions
    const pdfCount = state.files.filter((f) => f.ext === ".pdf").length;
    const imgCount = state.files.filter((f) => [".png", ".jpg", ".jpeg", ".webp"].includes(f.ext)).length;
    const docCount = state.files.filter((f) => [".doc", ".docx"].includes(f.ext)).length;
    const pptCount = state.files.filter((f) => [".ppt", ".pptx"].includes(f.ext)).length;

    const suggestions = [];
    if (pdfCount >= 2) suggestions.push({ id: "merge", label: `Merge PDFs (${pdfCount})` });
    if (pdfCount >= 1) {
      suggestions.push({ id: "edit", label: "Edit PDFs" });
      suggestions.push({ id: "compress", label: "Compress PDFs" });
      suggestions.push({ id: "pdf-to-images", label: "PDF to images" });
      suggestions.push({ id: "pdf-to-word", label: "PDF to Word" });
    }
    if (imgCount >= 1) suggestions.push({ id: "images-to-pdf", label: `Images to PDF (${imgCount})` });
    if (docCount >= 1) suggestions.push({ id: "word-to-pdf", label: "Word to PDF" });
    if (pptCount >= 1) suggestions.push({ id: "slides-to-pdf", label: "Slides to PDF" });

    stepsEl.innerHTML = suggestions.length
      ? `<span class="next-steps-label">Next step:</span>` +
        suggestions
          .map(
            (s) =>
              `<button type="button" class="btn-comic btn-lime btn-sm" data-launch-tool="${escapeHtml(s.id)}">${escapeHtml(s.label)}</button>`
          )
          .join("")
      : `<span class="next-steps-label">Select a tool below to work with these files.</span>`;
  }

  // Tool gallery rendering & filtering
  function renderToolsGrid() {
    const grid = $("tools-grid");
    const q = state.searchQuery.toLowerCase().trim();

    const filtered = TOOLS.filter((tool) => {
      const catOk = state.currentCategory === "all" || tool.category === state.currentCategory;
      const hay = `${tool.name} ${tool.desc} ${tool.formatTag} ${tool.keywords}`.toLowerCase();
      const qOk = !q || hay.includes(q);
      return catOk && qOk;
    });

    $("no-tools-msg").hidden = filtered.length > 0;

    grid.innerHTML = filtered
      .map((tool) => {
        const ready = isToolReady(tool.id);
        const capLabel = !state.backendOnline
          ? "Server needed"
          : ready
          ? "Ready"
          : "Integration";
        const capClass = ready ? "is-ready" : "is-connector";

        return `
        <button type="button" class="tool-card shadow-${tool.accent}" data-tool-id="${tool.id}">
          <div class="tool-card-main">
            <div class="tool-card-top">
              <div class="tool-icon-box bg-${tool.accent}">${tool.icon}</div>
              <span class="format-tag">${escapeHtml(tool.formatTag)}</span>
            </div>
            <div class="tool-card-copy">
              <h3 class="tool-card-title">${escapeHtml(tool.name)}</h3>
              <p class="tool-card-desc">${escapeHtml(tool.desc)}</p>
            </div>
          </div>
          <div class="tool-card-footer">
            <span class="tool-action-label">
              <span class="tool-action-text">Open tool</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>
              </svg>
            </span>
            <span class="cap-pill ${capClass}">${escapeHtml(capLabel)}</span>
          </div>
        </button>`;
      })
      .join("");
  }

  // Modal helpers
  function openModal(badgeText, title, desc, bodyHtml) {
    state.lastFocusedElement = document.activeElement;
    const badge = $("modal-badge");
    if (badgeText) {
      badge.textContent = badgeText;
      badge.hidden = false;
    } else {
      badge.hidden = true;
    }
    $("modal-title").textContent = title;
    $("modal-desc").textContent = desc;
    $("modal-body").innerHTML = bodyHtml;
    $("modal-backdrop").hidden = false;
    $("modal-close-btn").focus();
  }

  function closeModal() {
    $("modal-backdrop").hidden = true;
    state.activeToolId = null;
    if (state.lastFocusedElement && typeof state.lastFocusedElement.focus === "function") {
      state.lastFocusedElement.focus();
    }
  }

  // My Files Modal
  function openMyFilesModal() {
    const body = state.files.length
      ? `<div style="display:flex; flex-direction:column; gap:10px;">
          ${state.files
            .map(
              (f) => `
            <div class="file-row">
              <div class="queue-item-meta">
                <span class="queue-item-name">${escapeHtml(f.name)}</span>
                <span class="queue-item-sub">${escapeHtml(fileMetaSummary(f))}</span>
              </div>
              <div class="queue-actions">
                ${
                  f.downloadUrl
                    ? `<a href="${escapeHtml(f.downloadUrl)}" class="btn-comic btn-lime btn-sm">Download</a>`
                    : `<span class="format-tag">Local only</span>`
                }
                <button type="button" class="icon-btn" data-modal-delete="${escapeHtml(f.id)}" aria-label="Delete ${escapeHtml(f.name)}">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
                </button>
              </div>
            </div>`
            )
            .join("")}
        </div>`
      : `<div class="empty-search">
          No study files in your workspace yet. Upload files in the dropzone to get started.
        </div>`;

    openModal("WORKSPACE", "My files", "Files auto-expire after 1 hour or can be deleted immediately.", body);

    $("modal-body")
      .querySelectorAll("[data-modal-delete]")
      .forEach((btn) => {
        btn.addEventListener("click", async () => {
          await removeFile(btn.dataset.modalDelete);
          openMyFilesModal();
        });
      });
  }

  // Info Modals (Help / Privacy / Contact)
  function openInfoModal(kind) {
    if (kind === "help") {
      openModal(
        "HELP",
        "How PrismPDF works",
        "Quick guide for managing and converting coursework.",
        `<div class="workbench-box">
          <p style="margin:0;"><strong>1. Add files:</strong> Drop files into the hero upload box or click <em>Choose files</em> inside any tool.</p>
          <p style="margin:0;"><strong>2. Ready tools:</strong> PDF merge, edit, compression, image conversion, and rendering use Python PDF libraries and Pillow.</p>
          <p style="margin:0;"><strong>3. Office conversion:</strong> DOCX and PPTX conversions work with the serverless Python dependencies. Legacy DOC/PPT files need LibreOffice.</p>
        </div>`
      );
    } else if (kind === "privacy") {
      openModal(
        "PRIVACY",
        "How your study files are handled",
        "Accurate details on local storage and cleanup.",
        `<div class="workbench-box">
          <p style="margin:0;">• Uploaded documents and generated outputs are stored only in your local PrismPDF temporary workspace (<code>/tmp/prismpdf_workspace</code>) and automatically expire after 1 hour.</p>
          <p style="margin:0;">• You can delete any file immediately from the file queue or <em>My files</em>.</p>
          <p style="margin:0;">• Files are never sent to external third-party servers, advertisers, or AI training pipelines.</p>
        </div>`
      );
    } else {
      openModal(
        "CONTACT",
        "Support & project credits",
        "Built for students by the PrismPDF team.",
        `<div class="workbench-box">
          <p style="margin:0;"><strong>Frontend:</strong> Sanjay M</p>
          <p style="margin:0;"><strong>Backend &amp; Planning:</strong> Shafika Fathima S</p>
          <p style="margin:0;">DOCX and PPTX conversion is supported on Vercel. Legacy DOC/PPT conversion needs LibreOffice headless on a non-serverless host.</p>
        </div>`
      );
    }
  }

  // Tool Workbench Modal
  function openToolWorkbench(toolId) {
    const tool = getToolById(toolId);
    if (!tool) return;
    state.activeToolId = toolId;

    // Pre-select matching workspace files
    const matching = state.files.filter((f) => tool.accept.includes(f.ext));
    if (tool.multiple) {
      state.selectedToolFileIds = matching.map((f) => f.id);
    } else {
      state.selectedToolFileIds = matching.length ? [matching[0].id] : [];
    }
    state.editPages = [];
    state.editInspectFileId = null;

    openModal(tool.formatTag, tool.name, tool.desc, buildToolWorkbenchShell(tool));
    bindToolWorkbenchEvents(tool);
  }

  function buildToolWorkbenchShell(tool) {
    const acceptAttr = tool.accept.join(",");
    const cap = state.capabilities[tool.id];
    const integrationBanner =
      state.backendOnline && cap && !cap.ready
        ? `<div class="feedback-card is-warning">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <strong>Connector Not Configured on This Server</strong>
              <span class="format-tag">Requires ${escapeHtml(cap.missingDependency || "external library")}</span>
            </div>
            <p style="margin:0; font-size:13.5px;">You can upload, validate, and configure your file below. Running this tool will display the exact backend integration point instead of faking a conversion.</p>
          </div>`
        : !state.backendOnline
        ? `<div class="feedback-card is-warning">
            <strong>Local Processing Server Offline</strong>
            <p style="margin:0; font-size:13.5px;">Start <code>python3 server.py</code> in the project folder and reload to run real document processing.</p>
          </div>`
        : "";

    return `
      <div style="display:flex; flex-direction:column; gap:16px;">
        ${integrationBanner}

        <!-- Step 1: Select or Upload Files -->
        <div class="workbench-box">
          <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;">
            <div>
              <strong style="font-family:var(--font-display); font-size:16px;">1. Select ${escapeHtml(tool.accept.join(", "))} file${tool.multiple ? "s" : ""}</strong>
              <p style="margin:2px 0 0; font-size:13px; color:var(--ink-muted);">Upload from your device or pick from files already in your workspace.</p>
            </div>
            <div>
              <input id="tool-file-input" type="file" ${tool.multiple ? "multiple" : ""} accept="${escapeHtml(acceptAttr)}" hidden>
              <button type="button" id="tool-upload-btn" class="btn-comic btn-lime btn-sm">Upload ${tool.multiple ? "files" : "file"}</button>
            </div>
          </div>

          <div id="tool-file-picker"></div>
        </div>

        <!-- Step 2: Tool Options -->
        <div class="workbench-box" id="tool-options-box">
          <strong style="font-family:var(--font-display); font-size:16px;">2. Options</strong>
          <div id="tool-options-inner"></div>
        </div>

        <!-- Action & Feedback -->
        <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;">
          <button type="button" id="tool-run-btn" class="btn-comic btn-coral">Run ${escapeHtml(tool.name)}</button>
          <span id="tool-progress-text" class="font-mono" style="font-size:12.5px; color:var(--ink-muted);"></span>
        </div>

        <div id="tool-feedback" hidden></div>
      </div>
    `;
  }

  function renderToolFilePicker(tool) {
    const picker = $("tool-file-picker");
    if (!picker) return;

    const compatible = state.files.filter((f) => tool.accept.includes(f.ext));
    if (!compatible.length) {
      picker.innerHTML = `<div class="empty-search" style="padding:14px;">
        No compatible <code>${escapeHtml(tool.accept.join(", "))}</code> files loaded yet. Click <strong>Upload</strong> above to add files.
      </div>`;
      renderToolOptions(tool);
      return;
    }

    if (tool.multiple) {
      // Ordered selection with Up/Down controls
      const selected = state.selectedToolFileIds
        .map((id) => compatible.find((f) => f.id === id))
        .filter(Boolean);
      const unselected = compatible.filter((f) => !state.selectedToolFileIds.includes(f.id));

      picker.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:8px;">
          ${selected
            .map(
              (f, idx) => `
            <div class="file-row">
              <div class="queue-item-meta">
                <span class="queue-item-name">${idx + 1}. ${escapeHtml(f.name)}</span>
                <span class="queue-item-sub">${escapeHtml(fileMetaSummary(f))}</span>
              </div>
              <div class="queue-actions">
                <button type="button" class="icon-btn" data-move-up="${idx}" ${idx === 0 ? "disabled" : ""} title="Move up" aria-label="Move ${escapeHtml(f.name)} up">↑</button>
                <button type="button" class="icon-btn" data-move-down="${idx}" ${idx === selected.length - 1 ? "disabled" : ""} title="Move down" aria-label="Move ${escapeHtml(f.name)} down">↓</button>
                <button type="button" class="icon-btn" data-toggle-multi="${escapeHtml(f.id)}" title="Exclude" aria-label="Exclude ${escapeHtml(f.name)}">✕</button>
              </div>
            </div>`
            )
            .join("")}
          ${unselected
            .map(
              (f) => `
            <div class="file-row" style="opacity:0.7;">
              <div class="queue-item-meta">
                <span class="queue-item-name">${escapeHtml(f.name)}</span>
                <span class="queue-item-sub">${escapeHtml(fileMetaSummary(f))}</span>
              </div>
              <button type="button" class="btn-comic btn-sm" data-toggle-multi="${escapeHtml(f.id)}">Include</button>
            </div>`
            )
            .join("")}
        </div>`;

      picker.querySelectorAll("[data-move-up]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.dataset.moveUp);
          const arr = [...state.selectedToolFileIds];
          [arr[idx - 1], arr[idx]] = [arr[idx], arr[idx - 1]];
          state.selectedToolFileIds = arr;
          renderToolFilePicker(tool);
        });
      });
      picker.querySelectorAll("[data-move-down]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.dataset.moveDown);
          const arr = [...state.selectedToolFileIds];
          [arr[idx + 1], arr[idx]] = [arr[idx], arr[idx + 1]];
          state.selectedToolFileIds = arr;
          renderToolFilePicker(tool);
        });
      });
      picker.querySelectorAll("[data-toggle-multi]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.toggleMulti;
          if (state.selectedToolFileIds.includes(id)) {
            state.selectedToolFileIds = state.selectedToolFileIds.filter((x) => x !== id);
          } else {
            state.selectedToolFileIds = [...state.selectedToolFileIds, id];
          }
          renderToolFilePicker(tool);
        });
      });
    } else {
      const selectedId = state.selectedToolFileIds[0] || compatible[0].id;
      state.selectedToolFileIds = [selectedId];
      picker.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:8px;">
          ${compatible
            .map(
              (f) => `
            <label class="file-row" style="cursor:pointer;">
              <span style="display:flex; align-items:center; gap:10px; min-width:0;">
                <input type="radio" name="single-tool-file" value="${escapeHtml(f.id)}" ${f.id === selectedId ? "checked" : ""}>
                <span class="queue-item-meta">
                  <span class="queue-item-name">${escapeHtml(f.name)}</span>
                  <span class="queue-item-sub">${escapeHtml(fileMetaSummary(f))}</span>
                </span>
              </span>
            </label>`
            )
            .join("")}
        </div>`;

      picker.querySelectorAll('input[name="single-tool-file"]').forEach((radio) => {
        radio.addEventListener("change", () => {
          state.selectedToolFileIds = [radio.value];
          state.editPages = [];
          state.editInspectFileId = null;
          renderToolOptions(tool);
        });
      });
    }

    renderToolOptions(tool);
  }

  function renderToolOptions(tool) {
    const container = $("tool-options-inner");
    if (!container) return;

    if (tool.id === "merge") {
      container.innerHTML = `
        <div class="field-group">
          <label class="field-label" for="opt-merge-name">Output filename</label>
          <input id="opt-merge-name" class="field-input" type="text" value="Merged_Study_Pack.pdf">
        </div>`;
      return;
    }

    if (tool.id === "compress") {
      container.innerHTML = `
        <div class="field-group">
          <label class="field-label" for="opt-compress-preset">Compression level</label>
          <select id="opt-compress-preset" class="field-select">
            <option value="ebook">Balanced (Recommended — crisp reading &amp; smaller upload)</option>
            <option value="screen">Maximum Compression (72 DPI — smallest file size)</option>
            <option value="printer">High Quality (300 DPI — best for campus printing)</option>
          </select>
        </div>`;
      return;
    }

    if (tool.id === "images-to-pdf") {
      container.innerHTML = `
        <div class="control-grid">
          <div class="field-group">
            <label class="field-label" for="opt-img-size">Page size</label>
            <select id="opt-img-size" class="field-select">
              <option value="a4">A4 (Standard)</option>
              <option value="letter">US Letter</option>
              <option value="fit">Fit to image dimensions</option>
            </select>
          </div>
          <div class="field-group">
            <label class="field-label" for="opt-img-orient">Orientation</label>
            <select id="opt-img-orient" class="field-select">
              <option value="auto">Auto-detect per image</option>
              <option value="portrait">Portrait</option>
              <option value="landscape">Landscape</option>
            </select>
          </div>
        </div>
        <div class="field-group" style="margin-top:10px;">
          <label class="field-label" for="opt-img-name">Output filename</label>
          <input id="opt-img-name" class="field-input" type="text" value="Study_Images.pdf">
        </div>`;
      return;
    }

    if (tool.id === "pdf-to-images") {
      container.innerHTML = `
        <div class="control-grid">
          <div class="field-group">
            <label class="field-label" for="opt-p2i-fmt">Image format</label>
            <select id="opt-p2i-fmt" class="field-select">
              <option value="png">PNG (Sharp text &amp; diagrams)</option>
              <option value="jpg">JPG (Smaller file size)</option>
            </select>
          </div>
          <div class="field-group">
            <label class="field-label" for="opt-p2i-dpi">Resolution</label>
            <select id="opt-p2i-dpi" class="field-select">
              <option value="150">150 DPI (Balanced)</option>
              <option value="200">200 DPI (High clarity)</option>
              <option value="100">100 DPI (Fast preview)</option>
            </select>
          </div>
        </div>
        <div class="field-group" style="margin-top:10px;">
          <label class="field-label" for="opt-p2i-pages">Page range (e.g. all, 1-2, 3)</label>
          <input id="opt-p2i-pages" class="field-input" type="text" value="all">
        </div>`;
      return;
    }

    if (tool.id === "edit") {
      const fid = state.selectedToolFileIds[0];
      if (!fid || !state.backendOnline) {
        container.innerHTML = `<p style="margin:0; font-size:13.5px; color:var(--ink-muted);">Select a PDF file above to load interactive page thumbnails for reordering, rotation, deletion, and study notes.</p>`;
        return;
      }
      if (state.editInspectFileId !== fid) {
        container.innerHTML = `<p style="margin:0; font-size:13.5px;">Rendering page previews…</p>`;
        loadEditPreviews(fid);
        return;
      }
      renderEditPageCards(container);
      return;
    }

    if (tool.id === "word-to-pdf" || tool.id === "slides-to-pdf") {
      container.innerHTML = `
        <div class="control-grid">
          <div class="field-group">
            <label class="field-label" for="opt-office-paper">Target paper size</label>
            <select id="opt-office-paper" class="field-select">
              <option value="letter">US Letter</option>
              <option value="a4">A4</option>
            </select>
          </div>
          <div class="field-group">
            <label class="field-label" for="opt-office-notes">${tool.id === "slides-to-pdf" ? "Slide layout" : "Margins"}</label>
            <select id="opt-office-notes" class="field-select">
              ${
                tool.id === "slides-to-pdf"
                  ? `<option value="1">1 slide per page</option><option value="notes">Include speaker notes</option>`
                  : `<option value="preserve">Preserve original margins</option><option value="compact">Compact print margins</option>`
              }
            </select>
          </div>
        </div>`;
      return;
    }

    if (tool.id === "pdf-to-word") {
      const canText = Boolean(state.capabilities["pdf-to-word"] && state.capabilities["pdf-to-word"].textFallbackReady);
      container.innerHTML = `
        <div class="field-group">
          <label class="field-label" for="opt-p2w-mode">Output format</label>
          <select id="opt-p2w-mode" class="field-select">
            <option value="docx">Word Document (.docx)</option>
            ${canText ? `<option value="txt">Extract Editable Plain Text (.txt — runs immediately via pdftotext)</option>` : ""}
          </select>
        </div>`;
    }
  }

  async function loadEditPreviews(fileId) {
    const sourceFile = state.fileBlobs.get(fileId);
    let request;
    if (sourceFile) {
      const form = new FormData();
      form.append("file", sourceFile, sourceFile.name);
      form.append("payload", JSON.stringify({}));
      request = { method: "POST", body: form };
    } else {
      request = { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ fileId }) };
    }
    const res = await apiJson("/api/tools/edit/inspect", request);
    if (state.activeToolId !== "edit" || state.selectedToolFileIds[0] !== fileId) return;

    const container = $("tool-options-inner");
    if (!res.ok || !res.data.ok) {
      container.innerHTML = `<p style="margin:0; color:var(--error);">${escapeHtml(res.data.error || "Could not load page previews.")}</p>`;
      return;
    }

    state.editInspectFileId = fileId;
    state.editPages = (res.data.pages || []).map((p) => ({
      sourcePage: p.pageNumber,
      previewUrl: p.previewData ? `data:${p.previewMime || "image/jpeg"};base64,${p.previewData}` : p.previewUrl,
      rotateDeg: 0,
      highlightText: "",
      noteText: "",
    }));
    renderEditPageCards(container);
  }

  function renderEditPageCards(container) {
    if (!state.editPages.length) {
      container.innerHTML = `<p style="margin:0; color:var(--error);">All pages were removed. Re-select the PDF to reset.</p>`;
      return;
    }

    container.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px; flex-wrap:wrap;">
        <span style="font-size:13px; color:var(--ink-muted);">Reorder, rotate, delete, or stamp study highlights onto pages (${state.editPages.length} kept).</span>
        <input id="opt-edit-name" class="field-input" style="min-height:34px; padding:4px 10px; width:100%; max-width:240px;" type="text" value="Edited_Study_Pack.pdf" aria-label="Edited output filename">
      </div>
      <div class="edit-pages-grid">
        ${state.editPages
          .map(
            (p, idx) => `
          <div class="edit-page-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <span class="font-mono" style="font-size:12px; font-weight:600;">Page ${p.sourcePage}</span>
              <div style="display:flex; gap:4px;">
                <button type="button" class="icon-btn" style="width:26px;height:26px;" data-ep-left="${idx}" ${idx === 0 ? "disabled" : ""} title="Move earlier" aria-label="Move page ${p.sourcePage} earlier">←</button>
                <button type="button" class="icon-btn" style="width:26px;height:26px;" data-ep-right="${idx}" ${idx === state.editPages.length - 1 ? "disabled" : ""} title="Move later" aria-label="Move page ${p.sourcePage} later">→</button>
                <button type="button" class="icon-btn" style="width:26px;height:26px;" data-ep-rot="${idx}" title="Rotate 90°" aria-label="Rotate page ${p.sourcePage}">↻</button>
                <button type="button" class="icon-btn" style="width:26px;height:26px;" data-ep-del="${idx}" title="Delete page" aria-label="Delete page ${p.sourcePage}">✕</button>
              </div>
            </div>
            <div class="edit-thumb-wrap">
              <img src="${escapeHtml(p.previewUrl)}" alt="Preview of page ${p.sourcePage}" style="transform: rotate(${p.rotateDeg}deg);">
            </div>
            <input type="text" class="field-input" style="min-height:32px; font-size:12px; padding:4px 8px;" placeholder="Highlight banner…" value="${escapeHtml(p.highlightText)}" data-ep-hl="${idx}" aria-label="Highlight banner for page ${p.sourcePage}">
            <input type="text" class="field-input" style="min-height:32px; font-size:12px; padding:4px 8px;" placeholder="Margin study note…" value="${escapeHtml(p.noteText)}" data-ep-note="${idx}" aria-label="Study note for page ${p.sourcePage}">
          </div>`
          )
          .join("")}
      </div>`;

    container.querySelectorAll("[data-ep-left]").forEach((b) =>
      b.addEventListener("click", () => {
        const i = Number(b.dataset.epLeft);
        [state.editPages[i - 1], state.editPages[i]] = [state.editPages[i], state.editPages[i - 1]];
        renderEditPageCards(container);
      })
    );
    container.querySelectorAll("[data-ep-right]").forEach((b) =>
      b.addEventListener("click", () => {
        const i = Number(b.dataset.epRight);
        [state.editPages[i + 1], state.editPages[i]] = [state.editPages[i], state.editPages[i + 1]];
        renderEditPageCards(container);
      })
    );
    container.querySelectorAll("[data-ep-rot]").forEach((b) =>
      b.addEventListener("click", () => {
        const i = Number(b.dataset.epRot);
        state.editPages[i].rotateDeg = (state.editPages[i].rotateDeg + 90) % 360;
        renderEditPageCards(container);
      })
    );
    container.querySelectorAll("[data-ep-del]").forEach((b) =>
      b.addEventListener("click", () => {
        const i = Number(b.dataset.epDel);
        state.editPages.splice(i, 1);
        renderEditPageCards(container);
      })
    );
    container.querySelectorAll("[data-ep-hl]").forEach((inp) =>
      inp.addEventListener("input", () => {
        state.editPages[Number(inp.dataset.epHl)].highlightText = inp.value;
      })
    );
    container.querySelectorAll("[data-ep-note]").forEach((inp) =>
      inp.addEventListener("input", () => {
        state.editPages[Number(inp.dataset.epNote)].noteText = inp.value;
      })
    );
  }

  function bindToolWorkbenchEvents(tool) {
    renderToolFilePicker(tool);

    $("tool-upload-btn").addEventListener("click", () => $("tool-file-input").click());
    $("tool-file-input").addEventListener("change", async (e) => {
      const added = await uploadFileList(e.target.files);
      if (added.length) {
        if (tool.multiple) {
          state.selectedToolFileIds = [...added.map((f) => f.id), ...state.selectedToolFileIds];
        } else {
          state.selectedToolFileIds = [added[0].id];
          state.editInspectFileId = null;
        }
        renderToolFilePicker(tool);
      }
      e.target.value = "";
    });

    $("tool-run-btn").addEventListener("click", () => runActiveTool(tool));
  }

  function showToolFeedback(kind, html) {
    const box = $("tool-feedback");
    if (!box) return;
    box.hidden = false;
    box.className = `feedback-card is-${kind}`;
    box.innerHTML = html;
  }

  async function runActiveTool(tool) {
    const prog = $("tool-progress-text");
    const runBtn = $("tool-run-btn");

    if (!state.selectedToolFileIds.length) {
      showToolFeedback("error", `<strong>No file selected.</strong><p style="margin:0;">Upload or select a compatible ${escapeHtml(tool.accept.join(", "))} file first.</p>`);
      return;
    }

    if (!state.backendOnline) {
      showToolFeedback(
        "warning",
        `<strong>Backend server is not running</strong>
         <p style="margin:0;">This static frontend cannot execute document conversions on its own. Run <code>python3 server.py</code> to connect the processing endpoints at <code>/api/tools/${escapeHtml(tool.id)}</code>.</p>`
      );
      return;
    }

    runBtn.disabled = true;
    prog.textContent = "Processing…";

    try {
      let endpoint = `/api/tools/${tool.id}`;
      let body = {};

      if (tool.id === "merge") {
        if (state.selectedToolFileIds.length < 2) {
          throw new Error("Select at least 2 PDF files to merge.");
        }
        body = {
          fileIds: state.selectedToolFileIds,
          outputName: ($("opt-merge-name")?.value || "Merged_Study_Pack.pdf").trim(),
        };
      } else if (tool.id === "compress") {
        body = {
          fileId: state.selectedToolFileIds[0],
          preset: $("opt-compress-preset")?.value || "ebook",
        };
      } else if (tool.id === "images-to-pdf") {
        body = {
          fileIds: state.selectedToolFileIds,
          pageSize: $("opt-img-size")?.value || "a4",
          orientation: $("opt-img-orient")?.value || "auto",
          outputName: ($("opt-img-name")?.value || "Study_Images.pdf").trim(),
        };
      } else if (tool.id === "pdf-to-images") {
        body = {
          fileId: state.selectedToolFileIds[0],
          format: $("opt-p2i-fmt")?.value || "png",
          dpi: Number($("opt-p2i-dpi")?.value || 150),
          pages: ($("opt-p2i-pages")?.value || "all").trim(),
        };
      } else if (tool.id === "edit") {
        endpoint = "/api/tools/edit/apply";
        body = {
          fileId: state.selectedToolFileIds[0],
          outputName: ($("opt-edit-name")?.value || "Edited_Study_Pack.pdf").trim(),
          operations: state.editPages.map((p) => ({
            sourcePage: p.sourcePage,
            rotateDeg: p.rotateDeg,
            highlightText: p.highlightText,
            noteText: p.noteText,
          })),
        };
      } else if (tool.id === "word-to-pdf" || tool.id === "slides-to-pdf") {
        body = { fileId: state.selectedToolFileIds[0] };
      } else if (tool.id === "pdf-to-word") {
        body = {
          fileId: state.selectedToolFileIds[0],
          mode: $("opt-p2w-mode")?.value || "docx",
        };
      }

      let request = {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      };
      if (tool.id === "edit") {
        const sourceFile = state.fileBlobs.get(state.selectedToolFileIds[0]);
        if (sourceFile) {
          const form = new FormData();
          form.append("file", sourceFile, sourceFile.name);
          form.append("payload", JSON.stringify(body));
          request = { method: "POST", body: form };
        }
      }
      const res = await apiJson(endpoint, request);

      if (res.status === 501 || res.data.status === "integration_required") {
        prog.textContent = "Integration required";
        showToolFeedback(
          "warning",
          `<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
             <strong>Processing Integration Point Reached</strong>
             <span class="format-tag">HTTP 501 • Not Configured</span>
           </div>
           <p style="margin:0;">${escapeHtml(res.data.error)}</p>
           <div style="font-family:var(--font-mono); font-size:12px; background:var(--surface); border:1.5px solid var(--ink); border-radius:8px; padding:10px;">
             <div><strong>Integration Point:</strong> ${escapeHtml(res.data.integrationPoint || endpoint)}</div>
             <div><strong>Missing Dependency:</strong> ${escapeHtml(res.data.missingDependency || "Converter package")}</div>
             <div><strong>Setup Hint:</strong> ${escapeHtml(res.data.installHint || "")}</div>
           </div>`
        );
        return;
      }

      if (!res.ok || !res.data.ok) {
        throw new Error(res.data.error || "Processing failed.");
      }

      prog.textContent = "Done!";
      await refreshHealthAndFiles();

      let outputDownloadUrl = res.data.file?.downloadUrl;
      let outputPreviewUrl = res.data.file?.previewUrl;
      if (tool.id === "edit" && res.data.fileData) {
        const binary = atob(res.data.fileData);
        const bytes = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
        const outputUrl = URL.createObjectURL(new Blob([bytes], { type: "application/pdf" }));
        outputDownloadUrl = outputUrl;
        outputPreviewUrl = outputUrl;
      }

      // Render tailored success output
      if (tool.id === "pdf-to-images") {
        const imgs = res.data.images || [];
        const zip = res.data.zipFile;
        showToolFeedback(
          "success",
          `<div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
             <strong>Exported ${imgs.length} ${escapeHtml(res.data.format)} page${imgs.length === 1 ? "" : "s"} (${res.data.dpi} DPI)</strong>
             ${zip ? `<a href="${escapeHtml(zip.downloadUrl)}" class="btn-comic btn-lime btn-sm">Download All (.zip)</a>` : ""}
           </div>
           <div class="thumbs-out-grid">
             ${imgs
               .map(
                 (img) => `
               <div class="thumb-out-item">
                 <img src="${escapeHtml(img.previewUrl)}" alt="${escapeHtml(img.name)}">
                 <a href="${escapeHtml(img.downloadUrl)}" class="btn-comic btn-sm" style="width:100%; font-size:12px;">Download</a>
               </div>`
               )
               .join("")}
           </div>`
        );
        return;
      }

      if (tool.id === "compress") {
        const out = res.data.file;
        const orig = formatBytes(res.data.originalSize);
        const comp = formatBytes(res.data.compressedSize);
        const pct = res.data.savedPercent;
        const deltaNote =
          pct > 0
            ? `Reduced by <strong>${pct}%</strong> (${orig} → ${comp}).`
            : `Original (${orig}) was already compact; exported at ${comp}.`;
        showToolFeedback(
          "success",
          `<strong>Compression complete</strong>
           <p style="margin:0;">${deltaNote}</p>
           <div style="display:flex; gap:10px; flex-wrap:wrap;">
             <a href="${escapeHtml(out.downloadUrl)}" class="btn-comic btn-lime btn-sm">Download ${escapeHtml(out.name)}</a>
             <a href="${escapeHtml(out.previewUrl)}" target="_blank" rel="noopener" class="btn-comic btn-sm">Preview PDF</a>
           </div>`
        );
        return;
      }

      const out = res.data.file;
      const previewTxt = res.data.previewText
        ? `<pre style="margin:0; padding:10px; background:var(--surface); border:1.5px solid var(--ink); border-radius:8px; max-height:150px; overflow:auto; font-family:var(--font-mono); font-size:12px; white-space:pre-wrap;">${escapeHtml(res.data.previewText)}</pre>`
        : "";
      showToolFeedback(
        "success",
        `<strong>Ready to download: ${escapeHtml(out.name)}</strong>
         <p style="margin:0;">${escapeHtml(fileMetaSummary(out))}</p>
         ${previewTxt}
         <div style="display:flex; gap:10px; flex-wrap:wrap;">
           <a href="${escapeHtml(outputDownloadUrl || out.downloadUrl)}" ${tool.id === "edit" ? `download="${escapeHtml(out.name)}"` : ""} class="btn-comic btn-lime btn-sm">Download ${escapeHtml(out.name)}</a>
           ${out.ext === ".pdf" ? `<a href="${escapeHtml(outputPreviewUrl || out.previewUrl)}" target="_blank" rel="noopener" class="btn-comic btn-sm">Open Preview</a>` : ""}
         </div>`
      );
    } catch (err) {
      prog.textContent = "Error";
      showToolFeedback("error", `<strong>Could not complete operation</strong><p style="margin:0;">${escapeHtml(err.message)}</p>`);
    } finally {
      runBtn.disabled = false;
    }
  }

  // Event wiring
  function init() {
    renderToolsGrid();
    refreshHealthAndFiles();

    const dropzone = $("dropzone");
    const fileInput = $("file-input");

    $("choose-files-btn").addEventListener("click", () => fileInput.click());
    $("nav-get-started").addEventListener("click", () => {
      document.getElementById("dropzone").scrollIntoView({ behavior: "smooth", block: "center" });
      setTimeout(() => fileInput.click(), 200);
    });

    fileInput.addEventListener("change", (e) => {
      uploadFileList(e.target.files);
      e.target.value = "";
    });

    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("is-dragover");
    });
    dropzone.addEventListener("dragleave", (e) => {
      e.preventDefault();
      dropzone.classList.remove("is-dragover");
    });
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("is-dragover");
      if (e.dataTransfer && e.dataTransfer.files) {
        uploadFileList(e.dataTransfer.files);
      }
    });
    dropzone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        fileInput.click();
      }
    });

    // Queue actions & suggested next-step buttons
    $("hero-queue").addEventListener("click", (e) => {
      const rem = e.target.closest("[data-remove-file]");
      if (rem) {
        removeFile(rem.dataset.removeFile);
        return;
      }
      const launch = e.target.closest("[data-launch-tool]");
      if (launch) {
        openToolWorkbench(launch.dataset.launchTool);
      }
    });

    $("clear-queue-btn").addEventListener("click", async () => {
      const ids = state.files.map((f) => f.id);
      for (const id of ids) {
        await removeFile(id);
      }
    });

    // Search & category filter
    $("tool-search").addEventListener("input", (e) => {
      state.searchQuery = e.target.value || "";
      renderToolsGrid();
    });

    document.querySelectorAll(".cat-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        state.currentCategory = tab.dataset.cat;
        document.querySelectorAll(".cat-tab").forEach((el) => {
          el.classList.remove("is-active");
          el.setAttribute("aria-selected", "false");
        });
        tab.classList.add("is-active");
        tab.setAttribute("aria-selected", "true");
        renderToolsGrid();
      });
    });

    // Tool cards & Popular cards
    $("tools-grid").addEventListener("click", (e) => {
      const card = e.target.closest("[data-tool-id]");
      if (card) openToolWorkbench(card.dataset.toolId);
    });

    document.querySelectorAll("[data-open-tool]").forEach((btn) => {
      btn.addEventListener("click", () => openToolWorkbench(btn.dataset.openTool));
    });

    // Nav & Footer modals
    $("nav-my-files").addEventListener("click", openMyFilesModal);
    document.querySelectorAll("[data-info-modal]").forEach((btn) => {
      btn.addEventListener("click", () => openInfoModal(btn.dataset.infoModal));
    });

    // Modal close behavior
    $("modal-close-btn").addEventListener("click", closeModal);
    $("modal-backdrop").addEventListener("click", (e) => {
      if (e.target === $("modal-backdrop")) closeModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !$("modal-backdrop").hidden) {
        closeModal();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
