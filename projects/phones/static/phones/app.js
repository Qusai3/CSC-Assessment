// Simple state storage in localStorage to mimic React state transitions
const LS_PREFS = "prefs";
const LS_RECS = "recommendations";
const LS_CHAT = "chat_messages";

// -----------------------------
// Chat persistence DISABLED
// -----------------------------
function loadChat() {
  return []; // do not load from storage
}

function saveChat(messages) {
  // do nothing (no persistence)
}

function $(id) { return document.getElementById(id); }

function setPriceLabel() {
  const min = Number($("price-min").value);
  const max = Number($("price-max").value);
  $("price-label").textContent = `$${min} - $${max}`;
}

function updateLabel(id, labelId, suffix="") {
  const v = $(id).value;
  $(labelId).textContent = `${v}${suffix}`;
}

function initPreferencesPage() {
  const form = $("prefs-form");
  if (!form) return;

  console.log("prefs-form found, handler will attach");

  const selectedBrands = new Set();

  // brand toggle buttons
  document.querySelectorAll(".brand-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const b = btn.dataset.brand;
      if (selectedBrands.has(b)) {
        selectedBrands.delete(b);
        btn.className = "brand-btn px-4 py-2 rounded-lg transition-all bg-white/20 text-purple-100 hover:bg-white/30";
      } else {
        selectedBrands.add(b);
        btn.className = "brand-btn px-4 py-2 rounded-lg transition-all bg-purple-600 text-white";
      }
    });
  });

  // slider labels
  $("price-min").addEventListener("input", setPriceLabel);
  $("price-max").addEventListener("input", setPriceLabel);
  $("camera").addEventListener("input", () => updateLabel("camera", "cam-label", "MP"));
  $("battery").addEventListener("input", () => updateLabel("battery", "bat-label", "mAh"));
  $("display-size").addEventListener("input", () => updateLabel("display-size", "disp-label", '"'));
  $("max-weight").addEventListener("input", () => updateLabel("max-weight", "w-label", "g"));

  setPriceLabel();
  updateLabel("camera", "cam-label", "MP");
  updateLabel("battery", "bat-label", "mAh");
  updateLabel("display-size", "disp-label", '"');
  updateLabel("max-weight", "w-label", "g");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const prefs = {
      priceRange: [Number($("price-min").value), Number($("price-max").value)],
      brands: Array.from(selectedBrands),
      cameraResolution: Number($("camera").value),
      batteryCapacity: Number($("battery").value),
      ram: Number($("ram").value),
      storage: Number($("storage").value),
      chipset: $("chipset").value,
      displaySize: Number($("display-size").value),
      displayType: $("display-type").value,
      maxWeight: Number($("max-weight").value),
      releaseYear: Number($("release-year").value),
    };

    try {
      const res = await fetch("/api/recommend/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(prefs),
      });

      if (!res.ok) {
        const t = await res.text();
        alert(`API error (${res.status}): ${t}`);
        return;
      }

      const data = await res.json();

      if (!data.recommendations || data.recommendations.length === 0) {
        alert("No recommendations returned. Try relaxing filters.");
        return;
      }

      // Save FIRST, then redirect
      localStorage.setItem(LS_PREFS, JSON.stringify(data.preferences || prefs));
      localStorage.setItem(LS_RECS, JSON.stringify(data.recommendations));
      localStorage.removeItem(LS_CHAT); // clear any previous chat

      // sanity check (important)
      const saved = JSON.parse(localStorage.getItem(LS_RECS) || "[]");
      if (!saved.length) {
        alert("Saved recommendations are empty. Check console logs.");
        console.log("data.recommendations:", data.recommendations);
        return;
      }

      window.location.href = "/results/";
    } catch (err) {
      console.error("Submit error:", err);
      alert("Request failed. Open DevTools console for details.");
    }
  });
}

function renderPhoneCard(phone, rank) {
  const specsHtml = Object.entries(phone.specs || {})
    .map(([k, v]) => `
      <div class="bg-white/5 rounded-lg p-3">
        <div class="text-purple-300 capitalize text-xs mb-1">${k}</div>
        <div class="text-white font-semibold text-sm">${v ?? "-"}</div>
      </div>
    `).join("");

  const prosHtml = (phone.pros || []).map(p => `
    <li class="text-green-100 text-sm flex items-start gap-2">
      <span class="text-green-400 mt-1">•</span><span>${p}</span>
    </li>
  `).join("");

  const consHtml = (phone.cons || []).map(c => `
    <li class="text-red-100 text-sm flex items-start gap-2">
      <span class="text-red-400 mt-1">•</span><span>${c}</span>
    </li>
  `).join("");

  return `
  <div class="bg-white/10 backdrop-blur-lg rounded-2xl overflow-hidden border border-purple-500/20 hover:border-purple-500/40 transition-all">
    <div class="relative bg-gradient-to-br from-purple-600 to-pink-600 p-8 h-64 flex items-center justify-center">
      <div class="absolute top-4 right-4 bg-white/20 backdrop-blur-sm rounded-full w-12 h-12 flex items-center justify-center">
        <span class="text-white font-bold text-xl">#${rank}</span>
      </div>

      <div class="phone3d">
        <div class="phone-shadow bg-gradient-to-br from-slate-800 to-slate-900 shadow-2xl">
          <div class="absolute top-8 left-1/2 -translate-x-1/2 w-20 h-5 bg-black rounded-full opacity-50"></div>
          <div class="absolute bottom-10 left-1/2 -translate-x-1/2 w-16 h-16 bg-gradient-to-br from-blue-400 to-purple-600 rounded-2xl opacity-30"></div>
        </div>

        <div class="phone-main bg-gradient-to-br from-slate-700 to-slate-900 shadow-2xl border-4 border-slate-600">
          <div class="absolute top-3 left-1/2 -translate-x-1/2 w-24 h-6 bg-black rounded-full z-10"></div>
          <div class="absolute top-8 left-2 right-2 bottom-3 bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 rounded-2xl opacity-80"></div>
          <div class="absolute top-12 left-4 right-4 bottom-7 bg-white/10 rounded-xl backdrop-blur-sm flex flex-col items-center justify-center gap-2">
            <div class="w-12 h-12 bg-white/20 rounded-full"></div>
            <div class="w-20 h-2 bg-white/20 rounded-full"></div>
            <div class="w-16 h-2 bg-white/20 rounded-full"></div>
          </div>
          <div class="absolute top-5 left-4 w-8 h-8 bg-slate-900 rounded-full flex items-center justify-center">
            <div class="w-5 h-5 bg-blue-600 rounded-full opacity-70"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="p-6">
      <div class="mb-6">
        <h3 class="text-2xl font-bold text-white mb-3">${phone.name}</h3>
        <div class="flex items-center gap-3">
          <div class="flex-1 bg-white/20 rounded-full h-3">
            <div class="bg-gradient-to-r from-green-400 to-blue-500 h-3 rounded-full" style="width:${phone.matchScore}%"></div>
          </div>
          <span class="text-purple-200 font-bold text-lg">${phone.matchScore}%</span>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-3 mb-6">${specsHtml}</div>

      <div class="bg-purple-900/30 rounded-xl p-4 border border-purple-500/20 mb-4">
        <h4 class="text-purple-200 font-semibold mb-2">📱 Why This Phone?</h4>
        <p class="text-purple-100 text-sm leading-relaxed">${phone.description || ""}</p>
      </div>

      <div class="bg-green-900/20 rounded-xl p-4 border border-green-500/20 mb-4">
        <h4 class="text-green-300 font-semibold mb-3">✓ Pros</h4>
        <ul class="space-y-2">${prosHtml}</ul>
      </div>

      <div class="bg-red-900/20 rounded-xl p-4 border border-red-500/20">
        <h4 class="text-red-300 font-semibold mb-3">✗ Cons</h4>
        <ul class="space-y-2">${consHtml}</ul>
      </div>
    </div>
  </div>
  `;
}

function initResultsPage() {
  const grid = $("results-grid");
  if (!grid) return;

  const recs = JSON.parse(localStorage.getItem(LS_RECS) || "[]");

  if (!recs.length) {
    grid.innerHTML = `
      <div class="text-center text-purple-200 col-span-2">
        No recommendations in browser storage.<br/>
        Go back and click “Get Recommendations” again.
      </div>
    `;
    return;
  }

  grid.innerHTML = recs.map((p, i) => renderPhoneCard(p, i + 1)).join("");
}

function appendMessage(role, content, opts = {}) {
  const { persist = true, renderOnly = false } = opts;

  const wrap = $("chat-messages");
  const align = role === "user" ? "justify-end" : "justify-start";
  const bubble = role === "user"
    ? "bg-gradient-to-r from-purple-600 to-pink-600 text-white"
    : "bg-white/10 backdrop-blur-lg text-purple-100 border border-purple-500/20";

  const el = document.createElement("div");
  el.className = `flex ${align}`;
  el.innerHTML = `
    <div class="max-w-[80%] rounded-2xl p-4 ${bubble}">
      <p class="whitespace-pre-wrap"></p>
    </div>
  `;

  el.querySelector("p").textContent = content;

  wrap.appendChild(el);
  wrap.scrollTop = wrap.scrollHeight;

  // Persist is disabled globally (saveChat is a no-op, loadChat returns [])
  if (!renderOnly && persist) {
    const messages = loadChat();
    messages.push({ role, content, ts: Date.now() });
    saveChat(messages);
  }

  return el;
}

function initChatPage() {
  const input = $("chat-input");
  const send = $("chat-send");
  const recWrap = $("chat-recs");
  const msgWrap = $("chat-messages");

  if (!input || !send || !recWrap || !msgWrap) return;

  // Step 3: always clear any previous stored chat (if it exists from older versions)
  localStorage.removeItem(LS_CHAT);

  msgWrap.innerHTML = "";
  const recs = JSON.parse(localStorage.getItem(LS_RECS) || "[]");

  recWrap.innerHTML = recs.map(r => `
    <div class="bg-white/10 rounded-lg px-4 py-2 text-white text-sm">
      ${r.name} (${r.matchScore}% match)
    </div>
  `).join("");

  // Step 2: always start fresh (do not render saved messages)
  const names = recs.map(r => r.name).join(" and ");
  appendMessage(
    "assistant",
    `Hello! I'm here to help you with your phone selection.\nI have full context about: ${names}.\nAsk me anything: comparisons, details, budget adjustments, etc.`,
    { persist: false }
  );

  async function doSend() {
    const text = input.value.trim();
    if (!text) return;

    appendMessage("user", text);
    input.value = "";

    try {
      const res = await fetch("/api/chat/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          recommendations: recs,
          preferences: JSON.parse(localStorage.getItem(LS_PREFS) || "{}"),
        })
      });

      if (!res.ok) {
        appendMessage("assistant", "Error: failed to get response.");
        return;
      }

      const data = await res.json();
      appendMessage(data.role || "assistant", data.content || "");
    } catch (e) {
      console.error("chat error:", e);
      appendMessage("assistant", "Error: request failed.");
    }
  }

  send.addEventListener("click", doSend);
  input.addEventListener("keypress", (e) => { if (e.key === "Enter") doSend(); });
}

document.addEventListener("DOMContentLoaded", () => {
  initPreferencesPage();
  initResultsPage();
  initChatPage();
});

window.addEventListener("pageshow", (e) => {
  if (e.persisted) window.location.reload();
});
