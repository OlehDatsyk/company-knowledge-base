/**
 * Company Knowledge Base - Dashboard frontend.
 *
 * Vanilla JS, no build step required (kept dependency-free intentionally
 * so the repository stays small and the app runs by opening one URL).
 */
(() => {
  "use strict";

  const API_BASE = "/api/v1";
  let currentSessionId = null;

  // ------------------------------------------------------------------
  // Theme handling
  // ------------------------------------------------------------------
  function initTheme() {
    const saved = localStorage.getItem("kb-theme") || "light";
    document.documentElement.setAttribute("data-theme", saved);
    document.getElementById("theme-toggle").addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("kb-theme", next);
    });
  }

  // ------------------------------------------------------------------
  // Tab navigation
  // ------------------------------------------------------------------
  function initTabs() {
    const navItems = document.querySelectorAll(".nav-item");
    navItems.forEach((item) => {
      item.addEventListener("click", () => {
        navItems.forEach((n) => n.classList.remove("active"));
        item.classList.add("active");
        document
          .querySelectorAll(".tab")
          .forEach((t) => t.classList.remove("active"));
        document
          .getElementById(`tab-${item.dataset.tab}`)
          .classList.add("active");
        if (item.dataset.tab === "library") loadDocuments();
      });
    });
  }

  // ------------------------------------------------------------------
  // Health / status
  // ------------------------------------------------------------------
  async function refreshHealth() {
    const pill = document.getElementById("status-pill");
    const text = document.getElementById("status-text");
    try {
      const res = await fetch(`${API_BASE}/health`);
      const data = await res.json();
      pill.className = "status-pill ok";
      text.textContent = data.openai_configured
        ? "Online"
        : "Online (no API key)";

      document.getElementById("stat-documents").textContent =
        data.documents_indexed;
      document.getElementById("stat-model").textContent = data.version
        ? "Configured"
        : "-";
      document.getElementById("stat-vector").textContent =
        data.vector_store_ready ? "Ready" : "Empty";
    } catch (err) {
      pill.className = "status-pill error";
      text.textContent = "Offline";
    }
  }

  async function refreshStats() {
    try {
      const res = await fetch(`${API_BASE}/documents`);
      const data = await res.json();
      document.getElementById("stat-documents").textContent = data.total;
      document.getElementById("stat-chunks").textContent = data.total_chunks;
    } catch (err) {
      /* non-fatal */
    }
  }

  // ------------------------------------------------------------------
  // Uploads
  // ------------------------------------------------------------------
  function initUpload(dropzoneId, inputId, statusId, onDone) {
    const dropzone = document.getElementById(dropzoneId);
    const input = document.getElementById(inputId);
    const status = document.getElementById(statusId);

    dropzone.addEventListener("click", () => input.click());
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("drag-over");
    });
    dropzone.addEventListener("dragleave", () =>
      dropzone.classList.remove("drag-over"),
    );
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("drag-over");
      if (e.dataTransfer.files.length)
        uploadFile(e.dataTransfer.files[0], status, onDone);
    });
    input.addEventListener("change", () => {
      if (input.files.length) uploadFile(input.files[0], status, onDone);
      input.value = "";
    });
  }

  async function uploadFile(file, statusEl, onDone) {
    statusEl.innerHTML = `<span class="muted">Uploading &amp; indexing "${escapeHtml(file.name)}"...</span>`;
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(`${API_BASE}/documents`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Upload failed");
      statusEl.innerHTML = `<span class="success">✓ ${escapeHtml(data.message)}</span>`;
      refreshStats();
      if (onDone) onDone();
    } catch (err) {
      statusEl.innerHTML = `<span class="error">✗ ${escapeHtml(err.message)}</span>`;
    }
  }

  // ------------------------------------------------------------------
  // Knowledge Library
  // ------------------------------------------------------------------
  async function loadDocuments() {
    const tbody = document.getElementById("doc-table-body");
    tbody.innerHTML = `<tr><td colspan="7" class="muted">Loading...</td></tr>`;
    try {
      const res = await fetch(`${API_BASE}/documents`);
      const data = await res.json();
      if (!data.documents.length) {
        tbody.innerHTML = `<tr><td colspan="7" class="muted">No documents uploaded yet.</td></tr>`;
        return;
      }
      tbody.innerHTML = data.documents
        .map(
          (doc) => `
        <tr>
          <td>${escapeHtml(doc.original_filename)}</td>
          <td>${doc.document_type.toUpperCase()}</td>
          <td><span class="badge ${doc.status}">${doc.status}</span></td>
          <td>${doc.chunk_count}</td>
          <td>${formatBytes(doc.size_bytes)}</td>
          <td>${formatDate(doc.uploaded_at)}</td>
          <td><button class="icon-button" data-delete="${doc.id}">Delete</button></td>
        </tr>`,
        )
        .join("");

      tbody.querySelectorAll("[data-delete]").forEach((btn) => {
        btn.addEventListener("click", () => deleteDocument(btn.dataset.delete));
      });
    } catch (err) {
      tbody.innerHTML = `<tr><td colspan="7" class="error">Failed to load documents.</td></tr>`;
    }
  }

  async function deleteDocument(id) {
    if (!confirm("Delete this document? This cannot be undone.")) return;
    try {
      const res = await fetch(`${API_BASE}/documents/${id}`, {
        method: "DELETE",
      });
      if (!res.ok) throw new Error("Delete failed");
      loadDocuments();
      refreshStats();
    } catch (err) {
      alert(err.message);
    }
  }

  function initReindex() {
    document
      .getElementById("reindex-button")
      .addEventListener("click", async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        btn.textContent = "Reindexing...";
        try {
          const res = await fetch(`${API_BASE}/documents/reindex`, {
            method: "POST",
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || "Reindex failed");
          alert(
            `Reindex complete: ${data.documents_processed} documents, ${data.chunks_indexed} chunks (${data.duration_seconds}s)` +
              (data.failed_documents.length
                ? `\nFailed: ${data.failed_documents.join(", ")}`
                : ""),
          );
          loadDocuments();
          refreshStats();
        } catch (err) {
          alert(err.message);
        } finally {
          btn.disabled = false;
          btn.textContent = "Reindex All Documents";
        }
      });
  }

  // ------------------------------------------------------------------
  // Semantic search
  // ------------------------------------------------------------------
  function initSearch() {
    document
      .getElementById("search-form")
      .addEventListener("submit", async (e) => {
        e.preventDefault();
        const query = document.getElementById("search-input").value.trim();
        if (!query) return;

        const resultsEl = document.getElementById("search-results");
        const metaEl = document.getElementById("search-meta");
        resultsEl.innerHTML = `<p class="muted">Searching...</p>`;

        try {
          const res = await fetch(`${API_BASE}/search`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || "Search failed");

          metaEl.textContent = `${data.total_results} results in ${data.duration_ms}ms`;
          if (!data.results.length) {
            resultsEl.innerHTML = `<p class="muted">No relevant results found.</p>`;
            return;
          }
          resultsEl.innerHTML = data.results
            .map(
              (r) => `
          <div class="search-result-card">
            <div class="meta">
              <span>${escapeHtml(r.document_filename)} · chunk #${r.chunk_index}</span>
              <span class="score">${(r.relevance_score * 100).toFixed(1)}%</span>
            </div>
            <div class="text">${escapeHtml(r.text)}</div>
          </div>`,
            )
            .join("");
        } catch (err) {
          resultsEl.innerHTML = `<p class="error">${escapeHtml(err.message)}</p>`;
        }
      });
  }

  // ------------------------------------------------------------------
  // Chat
  // ------------------------------------------------------------------
  function appendMessage(role, text) {
    const container = document.getElementById("chat-messages");
    const empty = container.querySelector(".chat-empty");
    if (empty) empty.remove();

    const div = document.createElement("div");
    div.className = `msg ${role}`;
    div.textContent = text;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
    return div;
  }

  function renderCitations(container, citations) {
    if (!citations || !citations.length) return;
    const wrap = document.createElement("div");
    wrap.className = "citations";
    citations.forEach((c, i) => {
      const chip = document.createElement("div");
      chip.className = "citation-chip";
      chip.innerHTML = `<b>[Source ${i + 1}]</b> ${escapeHtml(c.document_filename)} - ${escapeHtml(
        c.snippet,
      )}`;
      wrap.appendChild(chip);
    });
    container.appendChild(wrap);
  }

  function initChat() {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    const streamToggle = document.getElementById("chat-stream-toggle");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const message = input.value.trim();
      if (!message) return;
      input.value = "";
      appendMessage("user", message);

      if (streamToggle.checked) {
        await sendChatStreaming(message);
      } else {
        await sendChatOnce(message);
      }
    });

    document
      .getElementById("chat-clear")
      .addEventListener("click", async () => {
        if (currentSessionId) {
          await fetch(`${API_BASE}/chat/${currentSessionId}`, {
            method: "DELETE",
          });
        }
        currentSessionId = null;
        document.getElementById("chat-messages").innerHTML = `
        <div class="chat-empty">
          <p>Conversation cleared. Ask a new question.</p>
        </div>`;
      });
  }

  async function sendChatOnce(message) {
    const bubble = appendMessage("assistant", "Thinking...");
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, session_id: currentSessionId }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Request failed");

      currentSessionId = data.session_id;
      bubble.textContent = data.answer;
      renderCitations(bubble, data.citations);
    } catch (err) {
      bubble.className = "msg error";
      bubble.textContent = err.message;
    }
  }

  async function sendChatStreaming(message) {
    const bubble = appendMessage("assistant", "");
    let buffer = "";

    try {
      const res = await fetch(`${API_BASE}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, session_id: currentSessionId }),
      });
      if (!res.ok || !res.body) throw new Error("Streaming request failed");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let sseBuffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        sseBuffer += decoder.decode(value, { stream: true });

        const events = sseBuffer.split("\n\n");
        sseBuffer = events.pop(); // last (possibly incomplete) chunk stays in buffer

        for (const rawEvent of events) {
          const { event, data } = parseSseEvent(rawEvent);
          if (!event) continue;
          const parsed = data ? JSON.parse(data) : {};

          if (event === "citations") {
            renderCitations(bubble, parsed.citations);
          } else if (event === "token") {
            buffer += parsed.text;
            bubble.firstChild
              ? (bubble.childNodes[0].textContent = buffer)
              : bubble.prepend(document.createTextNode(buffer));
            document.getElementById("chat-messages").scrollTop = 1e9;
          } else if (event === "done") {
            currentSessionId = parsed.session_id;
          } else if (event === "error") {
            bubble.className = "msg error";
            buffer = parsed.error;
            bubble.textContent = buffer;
          }
        }
      }
    } catch (err) {
      bubble.className = "msg error";
      bubble.textContent = err.message;
    }
  }

  function parseSseEvent(raw) {
    const lines = raw.split("\n");
    let event = null;
    let data = "";
    for (const line of lines) {
      if (line.startsWith("event:")) event = line.slice(6).trim();
      if (line.startsWith("data:")) data += line.slice(5).trim();
    }
    return { event, data };
  }

  // ------------------------------------------------------------------
  // Utilities
  // ------------------------------------------------------------------
  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function formatDate(iso) {
    const d = new Date(iso);
    return d.toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  }

  // ------------------------------------------------------------------
  // Init
  // ------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initTabs();
    initUpload(
      "dropzone-dashboard",
      "file-input-dashboard",
      "upload-status-dashboard",
      loadDocuments,
    );
    initUpload(
      "dropzone-library",
      "file-input-library",
      "upload-status-library",
      loadDocuments,
    );
    initReindex();
    initSearch();
    initChat();
    refreshHealth();
    refreshStats();
    setInterval(refreshHealth, 30000);
  });
})();
