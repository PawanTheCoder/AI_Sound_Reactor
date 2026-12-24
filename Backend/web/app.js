(() => {
  const $ = (id) => document.getElementById(id);

  // Clean SVG icons for categories (fallback wave for others)
  const ICONS = {
    ALARM: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/><path d="M2 8c0-2.2.7-4.3 2-6M22 8a10 10 0 0 0-2-6"/>',
    GLASS: '<path d="M4 4h16l-3 16H7L4 4z"/><path d="m10 4 2 6-3 4 4 6"/>',
    BANG: '<path d="m12 2 2.5 5.5L20 5l-2.5 5.5L23 13l-5.5 2.5L20 21l-5.5-2.5L12 23l-2.5-4.5L4 21l2.5-5.5L1 13l5.5-2.5L4 5l5.5 2.5z"/>',
    SCREAM: '<circle cx="9" cy="12" r="6"/><path d="M7 10h.01M11 10h.01M9 14a1.5 1.5 0 0 1 0 1.5"/><path d="M17 8a6 6 0 0 1 0 8M20 5a10 10 0 0 1 0 14"/>',
    HORN: '<path d="M3 10h4l10-5v14L7 14H3z"/><path d="M19 9a5 5 0 0 1 0 6M22 6a9 9 0 0 1 0 12"/>',
    RAIN: '<path d="M20 15a4 4 0 0 0-1-7.9A6 6 0 0 0 7.1 8 4 4 0 0 0 5 15"/><path d="m8 18-1 4M12 18l-1 4M16 18l-1 4"/>',
    THUNDER: '<path d="M19 14a4 4 0 0 0-1-7.9A6 6 0 0 0 6.1 7 4 4 0 0 0 4 14"/><path d="m13 11-4 6h5l-3 6"/>',
    WATER: '<path d="M12 2s7 7.5 7 13a7 7 0 0 1-14 0c0-5.5 7-13 7-13z"/>',
    WIND: '<path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.7 7.7A2.5 2.5 0 1 1 19.5 12H2"/>',
    FIRE: '<path d="M12 2c2 4 6 6 6 11a6 6 0 0 1-12 0c0-2 1-4 2.5-5.5C9 10 10 11 10 11s0-5 2-9z"/>',
    DOOR: '<rect x="6" y="3" width="12" height="18" rx="2"/><circle cx="15" cy="12" r="1"/>',
    KNOCK: '<rect x="7" y="3" width="12" height="18" rx="1"/><circle cx="16" cy="12" r="1"/><path d="M3 10a4 4 0 0 0 0 4"/>',
    PHONE: '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    BEEP: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 10h10v4H7z"/>',
    BELL: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
    CLOCK: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    MUSIC: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    SPEECH: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    CROWD: '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-3 2.5-5 6-5s6 2 6 5M14 15c3.5 0 6 2 6 5"/>',
    BABY: '<circle cx="12" cy="12" r="9"/><path d="M9 10h.01M15 10h.01M9 16c1.5-1.5 4.5-1.5 6 0"/>',
    DOG: '<path d="M10 5 8 2M14 5l2-3"/><circle cx="12" cy="13" r="7"/><path d="M9 12h.01M15 12h.01M10 16h4"/>',
    CAT: '<path d="M5 9 4 3l5 3h6l5-3-1 6a7 7 0 1 1-14 0z"/><path d="M9 13h.01M15 13h.01"/>',
    BIRD: '<path d="M16 7h.01M3 16c4 0 5-5 9-5 3 0 5-4 8-4-1 5-4 9-9 9H3z"/>',
    VEHICLE: '<path d="M3 14l2-6h14l2 6v5h-2v-2H5v2H3v-5z"/><circle cx="7.5" cy="14.5" r="1.5"/><circle cx="16.5" cy="14.5" r="1.5"/>',
    BIKE: '<circle cx="6" cy="17" r="3"/><circle cx="18" cy="17" r="3"/><path d="M6 17l5-8h4l3 8M11 9l-2 4h6"/>',
    TRAIN: '<rect x="6" y="3" width="12" height="14" rx="2"/><path d="M6 11h12M9 17l-2 4M15 17l2 4"/>',
    PLANE: '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/>',
    DEFAULT: '<path d="M3 12h2M7 8v8M11 4v16M15 9v6M19 11v2"/>',
  };

  const state = {
    ws: null,
    reconnectTimer: null,
    mode: "sound",
    categories: [],
    categoryMap: {},
    history: [],
    counts: {},
    filter: "all",
    urgentCount: 0,
    muted: new Set(JSON.parse(localStorage.getItem("sr_muted") || "[]")),
    urgentTimer: null,
    wakeLock: null,
    micStream: null,
    micCtx: null,
    micNode: null,
    micWs: null,
  };

  const iconSvg = (label) => `<svg viewBox="0 0 24 24">${ICONS[label] || ICONS.DEFAULT}</svg>`;
  const rgbCss = (rgb) => (rgb ? `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})` : "#3b82f6");
  const fmtTime = (ts) => new Date(ts).toLocaleTimeString([], { hour12: false });

  function saveMuted() {
    localStorage.setItem("sr_muted", JSON.stringify([...state.muted]));
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    $("themeBtn").textContent = theme === "dark" ? "Light" : "Dark";
    localStorage.setItem("sr_theme", theme);
  }

  function setStatusPill(id, online, text) {
    const el = $(id);
    el.classList.toggle("online", online);
    el.innerHTML = `<span class="dot"></span>${text}`;
  }

  function setModeUI(mode) {
    state.mode = mode;
    $("modeSoundBtn").classList.toggle("active", mode === "sound");
    $("modeSpeechBtn").classList.toggle("active", mode === "speech");
    const badge = $("modeBadge");
    badge.textContent = mode === "speech" ? "SPEECH" : "NATURE";
    badge.className = "tag " + (mode === "speech" ? "tag-speech" : "tag-nature");
  }

  function sendCmd(obj) {
    if (state.ws && state.ws.readyState === WebSocket.OPEN) {
      state.ws.send(JSON.stringify(obj));
    }
  }

  function updateHero(ev) {
    const cat = state.categoryMap[ev.label];
    const color = ev.urgent ? "#ef4444" : rgbCss(cat && cat.rgb);
    $("heroIcon").innerHTML = iconSvg(ev.label);
    $("heroIcon").style.color = color;
    $("iconRing").style.borderColor = color;
    $("iconRing").style.boxShadow = `0 0 24px ${color}44`;
    $("brandDot").style.background = color;
    $("brandDot").style.boxShadow = `0 0 14px ${color}`;

    $("heroLabel").textContent = ev.label;
    $("confFill").style.width = `${Math.min(100, ev.conf || 0)}%`;
    $("confFill").style.background = color;
    $("confText").textContent = `${ev.conf || 0}%`;
    $("sourceTag").textContent = ev.source === "browser_mic" ? "Browser Mic" : ev.source === "test" ? "Test Alert" : "ESP32";
    $("heroTime").textContent = `Updated at ${fmtTime(ev.ts || Date.now())}`;
    renderTop3(ev.top || []);
  }

  function renderTop3(top) {
    const el = $("top3List");
    if (!top.length) {
      el.innerHTML = '<span class="muted small">No audio analyzed yet</span>';
      return;
    }
    el.innerHTML = top
      .map(([name, score]) => `<span class="score-chip">${escapeHtml(name)} <strong>${Math.round(score * 100)}%</strong></span>`)
      .join("");
  }

  function updateMeters(levels) {
    if (!levels) return;
    const rms = Number(levels.rms || 0);
    const peak = Number(levels.peak || 0);
    $("rmsText").textContent = rms.toFixed(3);
    $("peakText").textContent = peak.toFixed(2) + (levels.clipped > 0.01 ? " CLIP!" : "");
    $("rmsFill").style.width = `${Math.min(100, rms * 400)}%`;
    $("peakFill").style.width = `${Math.min(100, peak * 100)}%`;
  }

  function triggerUrgent(ev) {
    if (state.muted.has(ev.label)) return;
    state.urgentCount += 1;
    $("statUrgent").textContent = String(state.urgentCount);

    if ($("vibrateToggle").checked && navigator.vibrate) {
      navigator.vibrate([250, 100, 250, 100, 400]);
    }
    if ($("notifyToggle").checked && "Notification" in window && Notification.permission === "granted") {
      new Notification(`AI Sound Reactor: ${ev.label}`, {
        body: `Urgent sound detected (${ev.conf}% confidence). Look around now!`,
        tag: "sound-reactor-urgent",
      });
    }
    if ($("flashToggle").checked) {
      $("urgentLabel").textContent = ev.label;
      $("urgentMeta").textContent = `LOOK AROUND NOW! (${ev.conf}% · ${fmtTime(ev.ts)})`;
      $("urgentOverlay").hidden = false;
      clearTimeout(state.urgentTimer);
      state.urgentTimer = setTimeout(() => { $("urgentOverlay").hidden = true; }, 4500);
    }
  }

  function addSpeech(ev) {
    $("liveCaption").textContent = ev.text;
    const item = document.createElement("div");
    item.className = "transcript-item";
    item.innerHTML = `<time>${fmtTime(ev.ts)}</time><span>${escapeHtml(ev.text)}</span>`;
    $("transcriptLog").prepend(item);
    while ($("transcriptLog").children.length > 40) {
      $("transcriptLog").lastChild.remove();
    }
  }

  function renderHistory() {
    const q = $("historySearch").value.trim().toLowerCase();
    const list = $("historyList");
    const items = state.history.filter((ev) => {
      if (state.filter === "urgent" && !ev.urgent) return false;
      if (state.filter === "sound" && ev.type !== "sound") return false;
      if (state.filter === "speech" && ev.type !== "speech") return false;
      if (!q) return true;
      return `${ev.label || ""} ${ev.text || ""} ${ev.source || ""}`.toLowerCase().includes(q);
    });

    $("totalEventsTag").textContent = `${state.history.length} events`;
    if (!items.length) {
      list.innerHTML = '<div class="empty">No matching events yet.</div>';
      return;
    }
    list.innerHTML = items.slice(0, 100).map((ev) => {
      if (ev.type === "speech") {
        return `<div class="hist-item">
          <span class="hist-time">${fmtTime(ev.ts)}</span>
          <div class="hist-main">
            <div class="hist-title"><span class="tag tag-speech">SPEECH</span></div>
            <div class="hist-sub">${escapeHtml(ev.text)}</div>
          </div>
          <span class="muted small">${escapeHtml(ev.source)}</span>
        </div>`;
      }
      const badge = ev.urgent ? '<span class="tag tag-urgent">URGENT</span>' : "";
      const topTxt = (ev.top || []).map(([n, s]) => `${n} ${Math.round(s * 100)}%`).join(", ");
      return `<div class="hist-item ${ev.urgent ? "urgent" : ""}">
        <span class="hist-time">${fmtTime(ev.ts)}</span>
        <div class="hist-main">
          <div class="hist-title">${escapeHtml(ev.label)} ${badge}</div>
          <div class="hist-sub">${escapeHtml(topTxt || ev.source)}</div>
        </div>
        <span class="hist-conf">${ev.conf}%</span>
      </div>`;
    }).join("");
  }

  function renderStats() {
    const entries = Object.entries(state.counts).sort((a, b) => b[1] - a[1]).slice(0, 8);
    const chart = $("statsChart");
    if (!entries.length) {
      chart.innerHTML = '<div class="empty">Sound counts will appear here as events are detected.</div>';
      return;
    }
    const max = entries[0][1];
    chart.innerHTML = entries.map(([label, count]) => {
      const cat = state.categoryMap[label];
      const color = cat && cat.urgent ? "#ef4444" : rgbCss(cat && cat.rgb);
      return `<div class="stat-row">
        <strong>${escapeHtml(label)}</strong>
        <div class="stat-bar-bg"><div class="stat-bar-fill" style="width:${(count / max) * 100}%;background:${color}"></div></div>
        <span class="muted" style="text-align:right">${count}</span>
      </div>`;
    }).join("");
  }

  function renderCategories() {
    const q = $("catSearch").value.trim().toLowerCase();
    const grid = $("catGrid");
    const filtered = state.categories.filter((c) => {
      if (!q) return true;
      return c.label.toLowerCase().includes(q) || c.classes.some((n) => n.toLowerCase().includes(q));
    });
    grid.innerHTML = filtered.map((c) => {
      const muted = state.muted.has(c.label);
      const color = rgbCss(c.rgb);
      return `<div class="cat-card ${muted ? "muted-cat" : ""}">
        <div class="cat-top">
          <span class="cat-name"><span class="color-dot" style="background:${color}"></span>${escapeHtml(c.label)}</span>
          ${c.urgent ? '<span class="tag tag-urgent">URGENT</span>' : `<span class="muted small">${c.class_count} cls</span>`}
        </div>
        <div class="cat-classes" title="${escapeHtml(c.classes.join(", "))}">${escapeHtml(c.classes.slice(0, 5).join(", "))}${c.classes.length > 5 ? "…" : ""}</div>
        <div class="cat-foot">
          <span>thr ${c.threshold.toFixed(2)} &bull; ${c.agg}</span>
          <button class="mute-btn" data-mute="${escapeHtml(c.label)}">${muted ? "Unmute" : "Mute"}</button>
        </div>
      </div>`;
    }).join("");
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function handleMessage(ev) {
    const msg = JSON.parse(ev.data);
    if (msg.type === "status") {
      setModeUI(msg.mode);
      setStatusPill("espPill", msg.esp_connected, msg.esp_connected ? "ESP32: Online" : "ESP32: Offline");
      $("modelPill").textContent = `Model: ${(msg.model || "—").toUpperCase()}`;
      $("sensSlider").value = msg.sensitivity_offset || 0;
      $("sensText").textContent = `${Number(msg.sensitivity_offset || 0).toFixed(2)}`;
      state.history = msg.history || [];
      state.counts = msg.counts || {};
      state.urgentCount = state.history.filter((h) => h.urgent).length;
      $("statUrgent").textContent = String(state.urgentCount);
      updateMeters(msg.levels);
      if (msg.last_sound) updateHero(msg.last_sound);
      if (msg.last_speech) $("liveCaption").textContent = msg.last_speech.text;
      renderHistory();
      renderStats();
    } else if (msg.type === "sound") {
      if (state.muted.has(msg.label) && msg.source !== "test") return;
      updateHero(msg);
      if (msg.source !== "test") {
        state.history.unshift(msg);
        state.history = state.history.slice(0, 200);
        state.counts[msg.label] = (state.counts[msg.label] || 0) + 1;
        renderHistory();
        renderStats();
      }
      if (msg.urgent) triggerUrgent(msg);
    } else if (msg.type === "speech") {
      if (msg.final === false) {
        $("liveCaption").textContent = msg.text;
        $("liveCaption").style.opacity = "0.82";
      } else {
        $("liveCaption").style.opacity = "1";
        addSpeech(msg);
        state.history.unshift(msg);
        state.history = state.history.slice(0, 200);
        renderHistory();
      }
    } else if (msg.type === "telemetry") {
      updateMeters(msg.levels);
      renderTop3(msg.top || []);
    } else if (msg.type === "mode") {
      setModeUI(msg.mode);
    } else if (msg.type === "esp_status") {
      setStatusPill("espPill", msg.esp_connected, msg.esp_connected ? "ESP32: Online" : "ESP32: Offline");
    } else if (msg.type === "sensitivity") {
      $("sensSlider").value = msg.sensitivity_offset;
      $("sensText").textContent = `${Number(msg.sensitivity_offset).toFixed(2)}`;
    } else if (msg.type === "cleared") {
      state.history = [];
      state.counts = {};
      state.urgentCount = 0;
      $("statUrgent").textContent = "0";
      renderHistory();
      renderStats();
    }
  }

  function wsUrl(path) {
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    return `${proto}//${location.host}${path}`;
  }

  function connect() {
    clearTimeout(state.reconnectTimer);
    const ws = new WebSocket(wsUrl("/web"));
    state.ws = ws;
    ws.onopen = () => setStatusPill("serverPill", true, "Server: Online");
    ws.onmessage = handleMessage;
    ws.onclose = () => {
      setStatusPill("serverPill", false, "Server: Reconnecting");
      state.reconnectTimer = setTimeout(connect, 2000);
    };
    ws.onerror = () => ws.close();
  }

  // Optional browser microphone test streaming 16 kHz int16 PCM to /mic
  async function toggleBrowserMic() {
    if (state.micStream) {
      stopBrowserMic();
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $("micHint").textContent = "Browser mic requires HTTPS or http://localhost.";
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
      const micWs = new WebSocket(wsUrl("/mic"));
      micWs.binaryType = "arraybuffer";
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const src = ctx.createMediaStreamSource(stream);
      const proc = ctx.createScriptProcessor(4096, 1, 1);
      const targetRate = 16000;

      proc.onaudioprocess = (e) => {
        if (micWs.readyState !== WebSocket.OPEN) return;
        const input = e.inputBuffer.getChannelData(0);
        const ratio = ctx.sampleRate / targetRate;
        const outLen = Math.floor(input.length / ratio);
        const pcm = new Int16Array(outLen);
        for (let i = 0; i < outLen; i++) {
          const sample = input[Math.floor(i * ratio)];
          pcm[i] = Math.max(-32768, Math.min(32767, Math.round(sample * 32767)));
        }
        micWs.send(pcm.buffer);
      };

      src.connect(proc);
      proc.connect(ctx.destination);
      state.micStream = stream;
      state.micCtx = ctx;
      state.micNode = proc;
      state.micWs = micWs;
      $("micBtn").textContent = "Stop Browser Mic";
      $("micBtn").classList.add("recording");
      $("micHint").textContent = "Streaming live 16 kHz audio from this device's mic.";
    } catch (err) {
      $("micHint").textContent = `Mic error: ${err.message}`;
    }
  }

  function stopBrowserMic() {
    if (state.micNode) state.micNode.disconnect();
    if (state.micCtx) state.micCtx.close();
    if (state.micStream) state.micStream.getTracks().forEach((t) => t.stop());
    if (state.micWs) state.micWs.close();
    state.micStream = state.micCtx = state.micNode = state.micWs = null;
    $("micBtn").textContent = "Use Browser Mic";
    $("micBtn").classList.remove("recording");
    $("micHint").textContent = "Works on localhost or HTTPS when testing without the ESP32.";
  }

  function exportCsv() {
    const rows = [["timestamp", "type", "label_or_text", "conf", "urgent", "source"]];
    for (const ev of state.history) {
      const text = ev.type === "speech" ? ev.text : ev.label;
      rows.push([new Date(ev.ts).toISOString(), ev.type, `"${String(text || "").replace(/"/g, '""')}"`, ev.conf || "", !!ev.urgent, ev.source || ""]);
    }
    const blob = new Blob([rows.map((r) => r.join(",")).join("\n")], { type: "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `sound-reactor-history-${Date.now()}.csv`;
    a.click();
  }

  async function loadCategories() {
    const res = await fetch("/api/categories");
    const data = await res.json();
    state.categories = data.categories || [];
    state.categoryMap = Object.fromEntries(state.categories.map((c) => [c.label, c]));
    $("statCategories").textContent = String(data.total_categories);
    $("statMapped").textContent = String(data.total_mapped_classes);
    $("catSummary").textContent = `${data.total_categories} categories covering ${data.total_mapped_classes} mapped + ${data.total_ignored_classes} ignored AudioSet classes`;
    renderCategories();
    renderStats();
  }

  // Event wiring
  $("heroIcon").innerHTML = iconSvg("DEFAULT");
  $("footerUrl").textContent = location.origin;
  applyTheme(localStorage.getItem("sr_theme") || "dark");

  $("themeBtn").onclick = () => applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  $("modeSoundBtn").onclick = () => sendCmd({ type: "set_mode", mode: "sound" });
  $("modeSpeechBtn").onclick = () => sendCmd({ type: "set_mode", mode: "speech" });
  $("micBtn").onclick = toggleBrowserMic;
  $("testAlertBtn").onclick = () => sendCmd({ type: "test_alert", label: "ALARM" });
  $("ackBtn").onclick = () => { clearTimeout(state.urgentTimer); $("urgentOverlay").hidden = true; };
  $("clearHistBtn").onclick = () => sendCmd({ type: "clear_history" });
  $("exportCsvBtn").onclick = exportCsv;

  $("sensSlider").oninput = (e) => {
    const v = Number(e.target.value);
    $("sensText").textContent = `${v.toFixed(2)}${v === 0 ? " (Default)" : v < 0 ? " (More sensitive)" : " (Stricter)"}`;
  };
  $("sensSlider").onchange = (e) => sendCmd({ type: "set_sensitivity", offset: Number(e.target.value) });

  $("notifyToggle").onchange = async (e) => {
    if (e.target.checked && "Notification" in window && Notification.permission === "default") {
      const perm = await Notification.requestPermission();
      if (perm !== "granted") e.target.checked = false;
    }
  };

  $("keepAwakeToggle").onchange = async (e) => {
    if (e.target.checked && "wakeLock" in navigator) {
      try { state.wakeLock = await navigator.wakeLock.request("screen"); } catch { e.target.checked = false; }
    } else if (state.wakeLock) {
      await state.wakeLock.release();
      state.wakeLock = null;
    }
  };

  $("copySpeechBtn").onclick = () => {
    const lines = [...$("transcriptLog").querySelectorAll("span")].map((s) => s.textContent).reverse().join("\n");
    navigator.clipboard?.writeText(lines || $("liveCaption").textContent);
  };
  $("clearSpeechBtn").onclick = () => { $("transcriptLog").innerHTML = ""; $("liveCaption").textContent = "Listening…"; };

  document.querySelectorAll("[data-size]").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll("[data-size]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      $("liveCaption").className = `live-caption size-${btn.dataset.size}`;
    };
  });

  document.querySelectorAll("[data-filter]").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll("[data-filter]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.filter = btn.dataset.filter;
      renderHistory();
    };
  });

  $("historySearch").oninput = renderHistory;
  $("catSearch").oninput = renderCategories;
  $("catGrid").onclick = (e) => {
    const btn = e.target.closest("[data-mute]");
    if (!btn) return;
    const lbl = btn.dataset.mute;
    if (state.muted.has(lbl)) state.muted.delete(lbl);
    else state.muted.add(lbl);
    saveMuted();
    renderCategories();
  };

  loadCategories().catch(console.error);
  connect();
})();
