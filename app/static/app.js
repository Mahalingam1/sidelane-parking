(() => {
  const page = document.body.dataset.page;

  // ==================== SHARED UTILITIES ====================
  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function linkify(text) {
    const safe = escapeHtml(text);
    return safe.replace(
      /(https?:\/\/[^\s]+)/g,
      '<a href="$1" target="_blank" rel="noopener noreferrer">Open in Google Maps ↗</a>'
    );
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => el.classList.remove("show"), 2700);
  }

  function formatAgo(minutes) {
    if (minutes <= 0) return "just now";
    if (minutes < 60) return `${minutes} min ago`;
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return m === 0 ? `${h} hr ago` : `${h}h ${m}m ago`;
  }

  // ==================== SHARED ACCESSIBILITY TOGGLES ====================
  function initA11yToggles() {
    const textBtn = document.getElementById("toggle-text-size");
    const contrastBtn = document.getElementById("toggle-contrast");

    const savedLarge = localStorage.getItem("ps_large_text") === "1";
    const savedContrast = localStorage.getItem("ps_high_contrast") === "1";

    if (savedLarge) document.body.classList.add("large-text");
    if (savedContrast) document.body.classList.add("high-contrast");

    if (textBtn) {
      textBtn.setAttribute("aria-pressed", String(savedLarge));
      textBtn.addEventListener("click", () => {
        const next = !document.body.classList.contains("large-text");
        document.body.classList.toggle("large-text", next);
        textBtn.setAttribute("aria-pressed", String(next));
        localStorage.setItem("ps_large_text", next ? "1" : "0");
        showToast(next ? "Larger text enabled" : "Default text size restored");
      });
    }

    if (contrastBtn) {
      contrastBtn.setAttribute("aria-pressed", String(savedContrast));
      contrastBtn.addEventListener("click", () => {
        const next = !document.body.classList.contains("high-contrast");
        document.body.classList.toggle("high-contrast", next);
        contrastBtn.setAttribute("aria-pressed", String(next));
        localStorage.setItem("ps_high_contrast", next ? "1" : "0");
        showToast(next ? "High contrast enabled" : "Standard contrast restored");
      });
    }
  }

  initA11yToggles();

  // ==================== STATUS LABEL HELPERS (TEXT + SYMBOL, NOT COLOR ALONE) ====================
  const STATUS_META = {
    FREE: { label: "✓ Free", cls: "badge-free", color: "#15803d" },
    LIKELY_FREE: { label: "~ Likely Free", cls: "badge-likely", color: "#eab308" },
    FULL: { label: "✕ Full", cls: "badge-full", color: "#b91c1c" },
    UNKNOWN: { label: "? Unknown", cls: "badge-unknown", color: "#475569" },
  };

  // ==================== CHAT SIMULATOR ====================
  if (page === "chat") {
    const UI_STRINGS = {
      en: {
        brandSub: "Side-lane parking • No app install",
        adminLink: "Admin Dashboard →",
        eyebrow: "🚦 Nagpur Pilot • Zero Street Hardware",
        heroTitle: "Find legal side-lane parking in seconds.",
        heroDesc:
          "Skip kerbside congestion in Sitabuldi, Dharampeth, and Sadar. Share your location, type a landmark in English, Hindi, or Marathi, or tap the mic to speak.",
        step1Title: "Share your spot",
        step1Desc: "Use GPS pin, pick a landmark, type an area, or speak with the mic button.",
        step2Title: "Walk 2–4 min to a legal lane",
        step2Desc: "See top 3 nearby spots with walking time, freshness status, and one-tap Maps directions.",
        step3Title: "Tap 1 or 2 to help others",
        step3Desc: "Your quick confirmation keeps lanes fresh and counts one car kept off the main street.",
        quickAreasLabel: "Jump straight to a pilot area",
        chatSubtitle: "WhatsApp simulator • Tap 🔊 to hear replies",
        geoBtn: "📍 My GPS",
        sendPinBtn: "Pin",
        qrParked: "1 • I Parked ✓",
        qrFull: "2 • Lane Full ✕",
        placeholder: "Type area (Sitabuldi, धरमपेठ, सदर) or 1/2…",
        listenLabel: "Listen",
        directionsLabel: "Open Directions in Google Maps ↗",
        updatedPrefix: "Updated",
      },
      hi: {
        brandSub: "साइड-लेन पार्किंग • कोई ऐप नहीं",
        adminLink: "एडमिन डैशबोर्ड →",
        eyebrow: "🚦 नागपुर पायलट • बिना हार्डवेयर के",
        heroTitle: "कुछ सेकंड में वैध साइड-लेन पार्किंग खोजें।",
        heroDesc:
          "सीताबर्डी, धरमपेठ और सदर में मुख्य सड़क की भीड़ से बचें। लोकेशन भेजें, जगह का नाम लिखें, या माइक दबाकर बोलें।",
        step1Title: "अपनी जगह बताएं",
        step1Desc: "GPS पिन भेजें, लैंडमार्क चुनें, या माइक से हिंदी/मराठी में बोलें।",
        step2Title: "2–4 मिनट पैदल दूरी पर पार्क करें",
        step2Desc: "पास की 3 सबसे अच्छी लेन, पैदल समय और सीधा मैप्स लिंक देखें।",
        step3Title: "1 या 2 भेजकर मदद करें",
        step3Desc: "आपकी पुष्टि से डेटा ताज़ा रहता है और मुख्य सड़क से एक गाड़ी कम होती है।",
        quickAreasLabel: "सीधे किसी इलाके पर जाएं",
        chatSubtitle: "व्हाट्सएप सिम्युलेटर • सुनने के लिए 🔊 दबाएं",
        geoBtn: "📍 मेरी GPS",
        sendPinBtn: "पिन",
        qrParked: "1 • पार्क किया ✓",
        qrFull: "2 • लेन फुल ✕",
        placeholder: "इलाका लिखें (सीताबर्डी, धरमपेठ, सदर) या 1/2…",
        listenLabel: "सुनें",
        directionsLabel: "गूगल मैप्स में रास्ता देखें ↗",
        updatedPrefix: "अपडेट",
      },
      mr: {
        brandSub: "साइड-लेन पार्किंग • अ‍ॅपशिवाय",
        adminLink: "अ‍ॅडमिन डॅशबोर्ड →",
        eyebrow: "🚦 नागपूर पायलट • हार्डवेअरशिवाय",
        heroTitle: "काही सेकंदात कायदेशीर साइड-लेन पार्किंग शोधा.",
        heroDesc:
          "सीताबर्डी, धरमपेठ आणि सदरमधील गर्दी टाळा. लोकेशन पाठवा, ठिकाणाचे नाव लिहा, किंवा माईक दाबून बोला.",
        step1Title: "तुमचे ठिकाण सांगा",
        step1Desc: "GPS पिन वापरा, ठिकाण निवडा किंवा मराठी/हिंदीत बोला.",
        step2Title: "2–4 मिनिटे चालत जाण्यासारखी लेन",
        step2Desc: "जवळच्या 3 लेन, चालण्याची वेळ आणि थेट मॅप्स लिंक पहा.",
        step3Title: "1 किंवा 2 दाबून इतरांना मदत करा",
        step3Desc: "तुमच्या प्रतिसादाने माहिती ताजी राहते आणि मुख्य रस्त्यावरील गाडी कमी होते.",
        quickAreasLabel: "थेट परिसराची निवड करा",
        chatSubtitle: "व्हॉट्सअ‍ॅप सिम्युलेटर • ऐकण्यासाठी 🔊 दाबा",
        geoBtn: "📍 माझी GPS",
        sendPinBtn: "पिन",
        qrParked: "1 • पार्क केले ✓",
        qrFull: "2 • लेन भरली ✕",
        placeholder: "परिसर लिहा (सीताबर्डी, धरमपेठ, सदर) किंवा 1/2…",
        listenLabel: "ऐका",
        directionsLabel: "गुगल मॅप्समध्ये मार्ग पहा ↗",
        updatedPrefix: "अपडेट",
      },
    };

    let currentLang = localStorage.getItem("ps_ui_lang") || "en";
    if (!UI_STRINGS[currentLang]) currentLang = "en";

    const messagesEl = document.getElementById("chat-messages");
    const formEl = document.getElementById("chat-form");
    const inputEl = document.getElementById("chat-input");
    const geoBtn = document.getElementById("geo-btn");
    const landmarkSelect = document.getElementById("landmark-select");
    const demoPinBtn = document.getElementById("demo-pin-btn");
    const quickReplies = document.getElementById("quick-replies");
    const qrParked = document.getElementById("qr-parked");
    const qrFull = document.getElementById("qr-full");
    const micBtn = document.getElementById("mic-btn");

    function applyUiLanguage(lang) {
      currentLang = lang;
      localStorage.setItem("ps_ui_lang", lang);
      document.documentElement.lang = lang;
      const dict = UI_STRINGS[lang];
      document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.dataset.i18n;
        if (dict[key]) el.textContent = dict[key];
      });
      inputEl.placeholder = dict.placeholder;
      document.querySelectorAll(".lang-btn").forEach((btn) => {
        btn.setAttribute("aria-pressed", String(btn.dataset.lang === lang));
      });
    }

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        applyUiLanguage(btn.dataset.lang);
      });
    });
    applyUiLanguage(currentLang);

    let sessionId = localStorage.getItem("parksaathi_session_id");
    if (!sessionId) {
      sessionId = "sim-" + Math.random().toString(36).slice(2, 10);
      localStorage.setItem("parksaathi_session_id", sessionId);
    }

    function speakText(text, lang) {
      if (!("speechSynthesis" in window)) {
        showToast("Read-aloud is not supported in this browser.");
        return;
      }
      window.speechSynthesis.cancel();
      // Strip URLs so voice output sounds natural
      const spoken = text.replace(/https?:\/\/[^\s]+/g, "").replace(/[📍✅🟡🔴⚪👋🙏👍🎙️ℹ️🤔😔]/g, "");
      const utter = new SpeechSynthesisUtterance(spoken);
      utter.lang = lang === "mr" ? "mr-IN" : lang === "hi" ? "hi-IN" : "en-IN";
      utter.rate = 0.96;
      window.speechSynthesis.speak(utter);
    }

    function buildSpotCards(suggestions) {
      const wrap = document.createElement("div");
      wrap.className = "spot-cards";
      const dict = UI_STRINGS[currentLang];

      suggestions.forEach((lane, idx) => {
        const meta = STATUS_META[lane.status] || STATUS_META.UNKNOWN;
        const card = document.createElement("div");
        card.className = `spot-card status-${lane.status}`;
        card.innerHTML = `
          <div class="spot-card-top">
            <div class="spot-card-title">${idx + 1}. ${escapeHtml(lane.name)}</div>
            <span class="badge ${meta.cls}">${escapeHtml(meta.label)}</span>
          </div>
          <div class="spot-meta-row">
            <span class="spot-chip">🚶 ${lane.distance_m} m (${lane.walk_min} min)</span>
            <span class="spot-chip">🕒 ${escapeHtml(dict.updatedPrefix)} ${escapeHtml(formatAgo(lane.minutes_ago))}</span>
          </div>
          <a class="spot-maps-link" href="${escapeHtml(lane.maps_url)}" target="_blank" rel="noopener noreferrer">
            ${escapeHtml(dict.directionsLabel)}
          </a>
        `;
        wrap.appendChild(card);
      });
      return wrap;
    }

    function addMessage(text, direction = "in", options = {}) {
      const group = document.createElement("div");
      group.className = `msg-group ${direction}`;

      const bubble = document.createElement("div");
      bubble.className = `bubble ${direction}`;
      const now = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

      const content = document.createElement("div");
      content.innerHTML = linkify(text);
      bubble.appendChild(content);

      const footer = document.createElement("div");
      footer.className = "bubble-footer";

      if (direction === "in" && "speechSynthesis" in window) {
        const speakBtn = document.createElement("button");
        speakBtn.type = "button";
        speakBtn.className = "speak-btn";
        speakBtn.setAttribute("aria-label", "Read message aloud");
        speakBtn.textContent = `🔊 ${UI_STRINGS[currentLang].listenLabel}`;
        speakBtn.addEventListener("click", () => speakText(text, options.language || currentLang));
        footer.appendChild(speakBtn);
      }

      const timeEl = document.createElement("span");
      timeEl.className = "bubble-time";
      timeEl.textContent = now;
      footer.appendChild(timeEl);

      bubble.appendChild(footer);
      group.appendChild(bubble);

      if (direction === "in" && Array.isArray(options.suggestions) && options.suggestions.length > 0) {
        group.appendChild(buildSpotCards(options.suggestions));
      }

      messagesEl.appendChild(group);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    let typingEl = null;
    function showTyping() {
      if (typingEl) return;
      typingEl = document.createElement("div");
      typingEl.className = "typing-bubble";
      typingEl.innerHTML =
        '<span class="typing-dots"><span></span><span></span><span></span></span><span>Checking nearby lanes…</span>';
      messagesEl.appendChild(typingEl);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }
    function hideTyping() {
      if (typingEl) {
        typingEl.remove();
        typingEl = null;
      }
    }

    async function sendChat(payload, displayLabel) {
      if (displayLabel) addMessage(displayLabel, "out");
      showTyping();
      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId, ...payload }),
        });
        const data = await res.json();
        hideTyping();
        addMessage(data.reply || "Sorry, something went wrong.", "in", {
          language: data.language,
          suggestions: data.suggestions,
        });
        if (data.show_quick_replies) {
          quickReplies.classList.remove("hidden");
        } else {
          quickReplies.classList.add("hidden");
        }
      } catch {
        hideTyping();
        addMessage("⚠️ Network error reaching ParkSaathi server.", "in");
      }
    }

    async function loadLandmarks() {
      try {
        const res = await fetch("/api/landmarks");
        const items = await res.json();
        items.forEach((lm) => {
          const opt = document.createElement("option");
          opt.value = `${lm.lat},${lm.lng}`;
          opt.textContent = `${lm.name} (${lm.area})`;
          opt.dataset.name = lm.name;
          landmarkSelect.appendChild(opt);
        });
      } catch {
        // Leave dropdown empty safely
      }
    }

    formEl.addEventListener("submit", (e) => {
      e.preventDefault();
      const text = inputEl.value.trim();
      if (!text) return;
      inputEl.value = "";
      sendChat({ message: text }, text);
    });

    qrParked.addEventListener("click", () => sendChat({ message: "1" }, "1"));
    qrFull.addEventListener("click", () => sendChat({ message: "2" }, "2"));

    demoPinBtn.addEventListener("click", () => {
      const val = landmarkSelect.value;
      if (!val) {
        addMessage("Pick a demo landmark from the dropdown first.", "in");
        return;
      }
      const [latStr, lngStr] = val.split(",");
      const opt = landmarkSelect.selectedOptions[0];
      const name = opt ? opt.dataset.name : "Demo Location";
      sendChat({ lat: parseFloat(latStr), lng: parseFloat(lngStr) }, `📍 Pin: ${name}`);
    });

    geoBtn.addEventListener("click", () => {
      if (!navigator.geolocation) {
        addMessage("Geolocation is not supported in this browser. Pick a demo landmark instead.", "in");
        return;
      }
      geoBtn.disabled = true;
      const oldText = geoBtn.textContent;
      geoBtn.textContent = "Locating…";
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          geoBtn.disabled = false;
          geoBtn.textContent = oldText;
          const lat = pos.coords.latitude;
          const lng = pos.coords.longitude;
          sendChat({ lat, lng }, `📍 My Location (${lat.toFixed(4)}, ${lng.toFixed(4)})`);
        },
        () => {
          geoBtn.disabled = false;
          geoBtn.textContent = oldText;
          addMessage("Could not access GPS. Please pick a demo landmark or type an area name.", "in");
        },
        { enableHighAccuracy: false, timeout: 8000 }
      );
    });

    // Browser Voice Input (Web Speech API, graceful fallback)
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (micBtn) {
      if (!SpeechRec) {
        micBtn.disabled = true;
        micBtn.title = "Voice input not supported in this browser (try Chrome/Edge)";
        micBtn.style.opacity = "0.45";
      } else {
        let recognition = null;
        micBtn.addEventListener("click", () => {
          if (recognition) {
            recognition.stop();
            return;
          }
          recognition = new SpeechRec();
          recognition.lang = currentLang === "mr" ? "mr-IN" : currentLang === "hi" ? "hi-IN" : "en-IN";
          recognition.interimResults = false;
          recognition.maxAlternatives = 1;
          micBtn.classList.add("recording");
          micBtn.setAttribute("aria-label", "Listening… click to stop");
          showToast("Listening… speak a Nagpur area");

          recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            sendChat({ message: transcript }, `🎙️ "${transcript}"`);
          };
          recognition.onerror = () => {
            showToast("Could not hear speech. Please try again or type.");
          };
          recognition.onend = () => {
            micBtn.classList.remove("recording");
            micBtn.setAttribute("aria-label", "Speak your location");
            recognition = null;
          };
          recognition.start();
        });
      }
    }

    document.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const text = chip.dataset.text || "";
        if (text) sendChat({ message: text }, text);
      });
    });

    document.querySelectorAll("[data-area-query]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const query = btn.dataset.areaQuery || "";
        if (query) sendChat({ message: query }, query);
      });
    });

    loadLandmarks();
    sendChat({ message: "hi" }, null);
  }

  // ==================== ADMIN DASHBOARD ====================
  if (page === "admin") {
    const map = L.map("map").setView([21.1475, 79.0735], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 19,
    }).addTo(map);

    const markersLayer = L.layerGroup().addTo(map);
    let allLanes = [];
    let selectedArea = "ALL";
    let selectedStatus = "ALL";
    let searchTerm = "";

    const AREA_CENTERS = {
      ALL: { coords: [21.1475, 79.0735], zoom: 13 },
      Sitabuldi: { coords: [21.1434, 79.0812], zoom: 16 },
      Dharampeth: { coords: [21.1415, 79.0622], zoom: 16 },
      Sadar: { coords: [21.1612, 79.0785], zoom: 16 },
    };

    function renderBars(containerId, dataObj, labelMap = {}) {
      const container = document.getElementById(containerId);
      const entries = Object.entries(dataObj || {});
      if (entries.length === 0) {
        container.innerHTML = '<div style="font-size:0.8rem;color:#64748b;">No requests logged yet.</div>';
        return;
      }
      const total = entries.reduce((sum, [, v]) => sum + v, 0) || 1;
      const maxVal = Math.max(...entries.map(([, v]) => v), 1);
      container.innerHTML = entries
        .map(([k, v]) => {
          const widthPct = Math.max(5, Math.round((v / maxVal) * 100));
          const sharePct = Math.round((v / total) * 100);
          const label = labelMap[k] || k;
          return `
            <div class="bar-row" title="${escapeHtml(label)}: ${v} (${sharePct}%)">
              <span>${escapeHtml(label)}</span>
              <div class="bar-track"><div class="bar-fill" style="width:${widthPct}%"></div></div>
              <span class="bar-count">${v}</span>
            </div>`;
        })
        .join("");
    }

    async function overrideLane(laneId, status) {
      try {
        const res = await fetch(`/api/admin/lanes/${laneId}/override`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status }),
        });
        if (!res.ok) throw new Error("Override failed");
        const updated = await res.json();
        showToast(`${updated.name} → ${updated.status}`);
        await refreshAll();
      } catch {
        showToast("Failed to update lane status.");
      }
    }

    window.__psOverride = overrideLane;

    function applyLaneFilters() {
      const q = searchTerm.trim().toLowerCase();
      const filtered = allLanes.filter((lane) => {
        if (selectedArea !== "ALL" && lane.area !== selectedArea) return false;
        if (selectedStatus !== "ALL" && lane.status !== selectedStatus) return false;
        if (q && !lane.name.toLowerCase().includes(q) && !lane.area.toLowerCase().includes(q)) return false;
        return true;
      });

      const countEl = document.getElementById("visible-count");
      if (countEl) {
        countEl.textContent = `${filtered.length} of ${allLanes.length} lanes shown`;
      }

      markersLayer.clearLayers();
      const tbody = document.getElementById("lanes-tbody");
      tbody.innerHTML = "";

      filtered.forEach((lane) => {
        const meta = STATUS_META[lane.status] || STATUS_META.UNKNOWN;
        const marker = L.circleMarker([lane.lat, lane.lng], {
          radius: 11,
          fillColor: meta.color,
          color: "#ffffff",
          weight: 2.5,
          opacity: 1,
          fillOpacity: 0.94,
        });

        const popupHtml = `
          <div>
            <div class="popup-title">${escapeHtml(lane.name)}</div>
            <div class="popup-meta">
              Area: <strong>${escapeHtml(lane.area)}</strong><br/>
              Status: <strong>${escapeHtml(meta.label)}</strong> (${lane.current_free}/${lane.capacity} est. free)<br/>
              Updated: ${formatAgo(lane.minutes_ago)}<br/>
              Verified: ${lane.verified ? "Yes" : "No (PLACEHOLDER)"}<br/>
              <a href="${escapeHtml(lane.maps_url)}" target="_blank" rel="noopener noreferrer">Open in Google Maps ↗</a>
            </div>
            <div class="popup-actions">
              <button class="btn btn-green btn-sm" onclick="window.__psOverride(${lane.id}, 'FREE')">Mark Free</button>
              <button class="btn btn-red btn-sm" onclick="window.__psOverride(${lane.id}, 'FULL')">Mark Full</button>
            </div>
          </div>`;
        marker.bindPopup(popupHtml);
        marker.addTo(markersLayer);

        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><strong>${escapeHtml(lane.name)}</strong></td>
          <td>${escapeHtml(lane.area)}</td>
          <td><span class="badge ${meta.cls}">${escapeHtml(meta.label)}</span></td>
          <td>${lane.current_free} / ${lane.capacity}</td>
          <td>${formatAgo(lane.minutes_ago)}</td>
          <td>${lane.verified ? "✓ Yes" : "⚠ Placeholder"}</td>
          <td>
            <button class="btn btn-green btn-sm" onclick="window.__psOverride(${lane.id}, 'FREE')">Free</button>
            <button class="btn btn-red btn-sm" onclick="window.__psOverride(${lane.id}, 'FULL')">Full</button>
          </td>`;
        tbody.appendChild(tr);
      });

      if (filtered.length === 0) {
        const emptyRow = document.createElement("tr");
        emptyRow.innerHTML = '<td colspan="7" style="text-align:center;color:#64748b;padding:20px;">No lanes match your current filter.</td>';
        tbody.appendChild(emptyRow);
      }
    }

    async function loadLanes() {
      const res = await fetch("/api/admin/lanes");
      allLanes = await res.json();
      applyLaneFilters();
    }

    async function loadMetrics() {
      const res = await fetch("/api/admin/metrics");
      const m = await res.json();

      document.getElementById("kpi-today").textContent = m.requests_today;
      document.getElementById("kpi-real-sim").textContent = `${m.real_requests} real • ${m.simulated_requests} simulated`;
      document.getElementById("kpi-suggestions").textContent = m.suggestions_made;
      document.getElementById("kpi-parked").textContent = m.parked_confirmations;
      document.getElementById("kpi-full-reports").textContent = `${m.full_reports} full reports`;
      document.getElementById("kpi-avoided").textContent = m.main_street_cars_avoided;
      document.getElementById("kpi-avg-walk").textContent = `${Math.round(m.avg_walking_distance_m)} m`;
      const estMin = m.avg_walking_distance_m > 0 ? Math.ceil(m.avg_walking_distance_m / 80) : 0;
      document.getElementById("kpi-avg-min").textContent = `~${estMin} min walk (~80 m/min)`;

      const simBadge = document.getElementById("sim-badge");
      const srcLabel = document.getElementById("data-source-label");
      if (m.contains_simulated_data) {
        simBadge.style.display = "inline-flex";
        srcLabel.textContent = "Real + Simulated";
        srcLabel.className = "badge badge-sim";
      } else {
        simBadge.style.display = "none";
        srcLabel.textContent = "Live DB (Real)";
        srcLabel.className = "badge badge-free";
      }

      renderBars("area-bars", m.requests_by_area);
      renderBars("lang-bars", m.requests_by_language, { en: "English", hi: "Hindi", mr: "Marathi" });
      renderBars("input-bars", m.requests_by_input, { location: "Location Pin", text: "Text", voice: "Voice Note" });
    }

    async function refreshAll() {
      await Promise.all([loadLanes(), loadMetrics()]);
    }

    // Area filter + smooth map pan/zoom
    document.querySelectorAll(".filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        selectedArea = pill.dataset.area || "ALL";
        document.querySelectorAll(".filter-pill").forEach((p) => {
          p.setAttribute("aria-pressed", String(p === pill));
        });
        const view = AREA_CENTERS[selectedArea] || AREA_CENTERS.ALL;
        map.setView(view.coords, view.zoom, { animate: true });
        applyLaneFilters();
      });
    });

    document.getElementById("lane-search").addEventListener("input", (e) => {
      searchTerm = e.target.value;
      applyLaneFilters();
    });

    document.getElementById("status-filter").addEventListener("change", (e) => {
      selectedStatus = e.target.value;
      applyLaneFilters();
    });

    document.getElementById("refresh-btn").addEventListener("click", () => {
      refreshAll().then(() => showToast("Dashboard refreshed"));
    });

    document.getElementById("simulate-btn").addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      btn.disabled = true;
      try {
        const res = await fetch("/api/admin/simulate", { method: "POST" });
        const data = await res.json();
        showToast(`Added ${data.added.requests_added} simulated requests & ${data.added.reports_added} reports`);
        await refreshAll();
      } catch {
        showToast("Simulation failed");
      } finally {
        btn.disabled = false;
      }
    });

    refreshAll();
  }
})();
