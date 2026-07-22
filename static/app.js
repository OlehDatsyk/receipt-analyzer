/**
 * Receipt Analyzer — frontend logic.
 * No build step, no frameworks: plain modern JavaScript talking to the
 * FastAPI JSON API defined in routes.py.
 */

(() => {
  "use strict";

  const API_BASE = "/api";

  const fileInput = document.getElementById("file-input");
  const dropZone = document.getElementById("drop-zone");
  const dropZoneText = document.getElementById("drop-zone-text");
  const preview = document.getElementById("preview");
  const analyzeBtn = document.getElementById("analyze-btn");
  const statusEl = document.getElementById("status");

  const resultEmpty = document.getElementById("result-empty");
  const resultContent = document.getElementById("result-content");
  const summaryGrid = document.getElementById("summary-grid");
  const itemsBody = document.getElementById("items-body");
  const confidenceNotes = document.getElementById("confidence-notes");
  const exportJsonBtn = document.getElementById("export-json-btn");
  const exportCsvBtn = document.getElementById("export-csv-btn");

  const historyList = document.getElementById("history-list");
  const refreshHistoryBtn = document.getElementById("refresh-history-btn");

  const themeToggle = document.getElementById("theme-toggle");

  let selectedFile = null;
  let currentReceiptId = null;

  // ---------------------------------------------------------------------
  // Theme
  // ---------------------------------------------------------------------

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("receipt-analyzer-theme", theme);
  }

  function initTheme() {
    const saved = localStorage.getItem("receipt-analyzer-theme");
    if (saved) {
      applyTheme(saved);
      return;
    }
    const prefersLight = window.matchMedia("(prefers-color-scheme: light)").matches;
    applyTheme(prefersLight ? "light" : "dark");
  }

  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "dark" ? "light" : "dark");
  });

  // ---------------------------------------------------------------------
  // File selection
  // ---------------------------------------------------------------------

  function handleFile(file) {
    if (!file) return;
    selectedFile = file;
    const url = URL.createObjectURL(file);
    preview.src = url;
    preview.hidden = false;
    dropZoneText.textContent = file.name;
    analyzeBtn.disabled = false;
    setStatus("", "");
  }

  fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));

  ["dragenter", "dragover"].forEach((evt) => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.add("drag-over");
    });
  });

  ["dragleave", "drop"].forEach((evt) => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.remove("drag-over");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  });

  // ---------------------------------------------------------------------
  // Status helper
  // ---------------------------------------------------------------------

  function setStatus(message, kind) {
    statusEl.textContent = message;
    statusEl.className = "status" + (kind ? ` ${kind}` : "");
  }

  // ---------------------------------------------------------------------
  // Analyze
  // ---------------------------------------------------------------------

  analyzeBtn.addEventListener("click", async () => {
    if (!selectedFile) return;

    analyzeBtn.disabled = true;
    setStatus("Analyzing receipt with AI vision… this can take a few seconds.", "");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const res = await fetch(`${API_BASE}/receipts`, { method: "POST", body: formData });
      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Analysis failed.");
      }

      currentReceiptId = data.id;
      renderResult(data);
      setStatus("Receipt analyzed successfully.", "success");
      loadHistory();
    } catch (err) {
      setStatus(err.message || "Something went wrong.", "error");
    } finally {
      analyzeBtn.disabled = false;
    }
  });

  // ---------------------------------------------------------------------
  // Result rendering
  // ---------------------------------------------------------------------

  function fmtMoney(value, currency) {
    if (value === null || value === undefined) return "—";
    const symbol = currency ? `${currency} ` : "";
    return `${symbol}${Number(value).toFixed(2)}`;
  }

  function renderResult(record) {
    const e = record.extraction;

    resultEmpty.hidden = true;
    resultContent.hidden = false;

    const fields = [
      ["Merchant", e.merchant_name || "—"],
      ["Category", e.category || "—"],
      ["Date", e.receipt_date || "—"],
      ["Time", e.receipt_time || "—"],
      ["Currency", e.currency || "—"],
      ["Payment Method", e.payment_method || "—"],
      ["Subtotal", fmtMoney(e.subtotal, e.currency)],
      ["Tax", fmtMoney(e.tax_amount, e.currency)],
      ["Tip", fmtMoney(e.tip_amount, e.currency)],
      ["Total", fmtMoney(e.total_amount, e.currency), true],
    ];

    summaryGrid.innerHTML = fields
      .map(
        ([label, value, isTotal]) => `
        <div class="summary-item${isTotal ? " total" : ""}">
          <span class="label">${escapeHtml(label)}</span>
          <span class="value">${escapeHtml(String(value))}</span>
        </div>`
      )
      .join("");

    if (e.line_items && e.line_items.length > 0) {
      itemsBody.innerHTML = e.line_items
        .map(
          (item) => `
          <tr>
            <td>${escapeHtml(item.description)}</td>
            <td>${item.quantity ?? "—"}</td>
            <td>${item.unit_price !== null && item.unit_price !== undefined ? item.unit_price.toFixed(2) : "—"}</td>
            <td>${item.total_price !== null && item.total_price !== undefined ? item.total_price.toFixed(2) : "—"}</td>
          </tr>`
        )
        .join("");
    } else {
      itemsBody.innerHTML = `<tr><td colspan="4">No line items detected.</td></tr>`;
    }

    if (e.confidence_notes) {
      confidenceNotes.hidden = false;
      confidenceNotes.textContent = `Note: ${e.confidence_notes}`;
    } else {
      confidenceNotes.hidden = true;
      confidenceNotes.textContent = "";
    }
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  // ---------------------------------------------------------------------
  // Export
  // ---------------------------------------------------------------------

  function downloadExport(format) {
    if (!currentReceiptId) return;
    window.location.href = `${API_BASE}/receipts/${currentReceiptId}/export/${format}`;
  }

  exportJsonBtn.addEventListener("click", () => downloadExport("json"));
  exportCsvBtn.addEventListener("click", () => downloadExport("csv"));

  // ---------------------------------------------------------------------
  // History
  // ---------------------------------------------------------------------

  async function loadHistory() {
    try {
      const res = await fetch(`${API_BASE}/receipts?limit=50`);
      const items = await res.json();

      if (!items.length) {
        historyList.innerHTML = `<div class="history-empty">No receipts analyzed yet.</div>`;
        return;
      }

      historyList.innerHTML = items
        .map((item) => {
          const date = new Date(item.created_at);
          const dateLabel = date.toLocaleDateString() + " " + date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
          const amount = item.total_amount !== null && item.total_amount !== undefined
            ? `${item.currency ? item.currency + " " : ""}${Number(item.total_amount).toFixed(2)}`
            : "—";
          return `
            <div class="history-item" data-id="${item.id}">
              <div class="hi-main">
                <div class="hi-merchant">${escapeHtml(item.merchant_name || item.filename)}</div>
                <div class="hi-meta">${escapeHtml(item.receipt_date || dateLabel)}</div>
              </div>
              <div class="hi-amount">${escapeHtml(amount)}</div>
              <button class="hi-delete" data-id="${item.id}" title="Delete" aria-label="Delete receipt">✕</button>
            </div>`;
        })
        .join("");

      historyList.querySelectorAll(".history-item").forEach((el) => {
        el.addEventListener("click", (e) => {
          if (e.target.closest(".hi-delete")) return;
          const id = el.getAttribute("data-id");
          openReceipt(id);
        });
      });

      historyList.querySelectorAll(".hi-delete").forEach((btn) => {
        btn.addEventListener("click", async (e) => {
          e.stopPropagation();
          const id = btn.getAttribute("data-id");
          await fetch(`${API_BASE}/receipts/${id}`, { method: "DELETE" });
          loadHistory();
        });
      });
    } catch (err) {
      historyList.innerHTML = `<div class="history-empty">Failed to load history.</div>`;
    }
  }

  async function openReceipt(id) {
    try {
      const res = await fetch(`${API_BASE}/receipts/${id}`);
      if (!res.ok) return;
      const data = await res.json();
      currentReceiptId = data.id;
      renderResult(data);
      setStatus(`Loaded receipt #${data.id} from history.`, "success");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setStatus("Failed to load receipt.", "error");
    }
  }

  refreshHistoryBtn.addEventListener("click", loadHistory);

  // ---------------------------------------------------------------------
  // Init
  // ---------------------------------------------------------------------

  initTheme();
  loadHistory();
})();
