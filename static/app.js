/* SunoSehat Frontend Controller — Voice-First Village Mode & 10-Second Clinic Mode */

const state = {
  visits: [],
  currentVisit: null,
  currentGuide: null,
  lastAnswerText: "",
  lastAnswerLang: "hi-IN",
  isSpeaking: false,
};

const $ = (id) => document.getElementById(id);
const UI_STRINGS = {
  hindi: {
    qaTitle: "🎙️ अपनी पर्ची के बारे में पूछें",
    qaHint: "हिन्दी, भोजपुरी, बंगाली, उड़िया या अंग्रेज़ी में पूछें। सुनोसेहत केवल वही बताता है जो डॉक्टर ने पक्का किया है।",
    speakBtn: "🎙️ बोलें",
    askBtn: "पूछें",
    qaPlaceholder: "अपना सवाल बोलें या लिखें (जैसे: दवाई कब लेनी है?)",
    recentTitle: "हाल के सवाल",
    doseTitle: "💊 आज की दवाइयों की सूची",
    doseHint: "दवा लेने पर बॉक्स पर टैप करें। इससे खुराक छूटने या दुगनी होने से बचाव होता है।",
    warnTitle: "🚨 खतरे के लक्षण (तुरंत अस्पताल जाएँ)",
    nextTitle: "📅 अगली मुलाकात",
    slots: { morning: "🌅 सुबह", afternoon: "☀️ दोपहर", night: "🌙 रात" },
    chips: [
      { label: "💊 दवाई कब लेनी है?", q: "दवाई कब लेनी है?" },
      { label: "🍚 रोटी / चावल खा सकते हैं?", q: "क्या मैं रोटी और चावल खा सकता हूँ?" },
      { label: "🚨 खतरे के लक्षण?", q: "खतरे के लक्षण क्या हैं?" },
      { label: "📅 अगली मुलाकात कब है?", q: "अगली मुलाकात कब है?" },
      { label: "⛔ दवाई बंद कर दूँ?", q: "तबीयत ठीक हो गई, क्या दवाई बंद कर दूँ?" },
      { label: "🛡️ सुरक्षा जाँच (बिना लिखी दवा)", q: "क्या मैं सिर दर्द के लिए पैरासिटामोल ले सकता हूँ?", guard: true },
    ],
  },
  bhojpuri: {
    qaTitle: "🎙️ अपना पर्चा के बारे में पूछीं",
    qaHint: "भोजपुरी, हिन्दी, बंगाली, उड़िया भा अंग्रेज़ी में पूछीं। सुनोसेहत खाली डॉक्टर के पक्का कइल बात बतावेला।",
    speakBtn: "🎙️ बोलीं",
    askBtn: "पूछीं",
    qaPlaceholder: "सवाल बोलीं भा लिखीं (जइसे: दवाई कब लेवे के बा?)",
    recentTitle: "हाल के सवाल",
    doseTitle: "💊 आज के दवाई के लिस्ट",
    doseHint: "दवाई खइला पर बॉक्स दबाईं, ताकि खुराक छूटे भा दुगना ना होखे।",
    warnTitle: "🚨 खतरा के निशानी (तुरंत अस्पताल जाईं)",
    nextTitle: "📅 अगिला जाँच के तारीख",
    slots: { morning: "🌅 सुबह", afternoon: "☀️ दुपहर", night: "🌙 रात" },
    chips: [
      { label: "💊 दवाई कब लेवे के बा?", q: "दवाई कब लेनी है?" },
      { label: "🍚 रोटी / भात खा सकत बानी?", q: "रोटी चावल खा सकते हैं?" },
      { label: "🚨 खतरा के निशानी?", q: "खतरा के निशानी का बा?" },
      { label: "📅 अगिला जाँच कब बा?", q: "अगिला मुलाकात कब बा?" },
      { label: "⛔ दवाई बंद कर दीं?", q: "दवाई बंद कर दीं?" },
      { label: "🛡️ सुरक्षा जाँच", q: "क्या मैं सिर दर्द के लिए पैरासिटामोल ले सकता हूँ?", guard: true },
    ],
  },
  bengali: {
    qaTitle: "🎙️ আপনার প্রেসক্রিপশন সম্পর্কে জিজ্ঞাসা করুন",
    qaHint: "বাংলা, হিন্দি বা ইংরেজিতে জিজ্ঞাসা করুন। সুনোসেহাত শুধু ডাক্তারের নিশ্চিত নির্দেশই বলে।",
    speakBtn: "🎙️ বলুন",
    askBtn: "জিজ্ঞাসা করুন",
    qaPlaceholder: "আপনার প্রশ্ন বলুন বা লিখুন (যেমন: ওষুধ কখন খাব?)",
    recentTitle: "সাম্প্রতিক প্রশ্ন",
    doseTitle: "💊 আজকের ওষুধের তালিকা",
    doseHint: "ওষুধ খাওয়ার পর বক্সে ট্যাপ করুন।",
    warnTitle: "🚨 বিপদের লক্ষণ (হাসপাতালে যান)",
    nextTitle: "📅 পরবর্তী ভিজিট",
    slots: { morning: "🌅 সকাল", afternoon: "☀️ দুপুর", night: "🌙 রাত" },
    chips: [
      { label: "💊 ওষুধ কখন খাব?", q: "ওষুধ কখন খাব?" },
      { label: "🍚 রুটি / ভাত খেতে পারব?", q: "রুটি ভাত খেতে পারব?" },
      { label: "🚨 বিপদের লক্ষণ?", q: "বিপদের লক্ষণ কী?" },
      { label: "📅 পরবর্তী ভিজিট কবে?", q: "পরবর্তী ভিজিট কবে?" },
      { label: "⛔ ওষুধ বন্ধ করব?", q: "ওষুধ বন্ধ করব?" },
      { label: "🛡️ গার্ডরেল টেস্ট", q: "Can I take paracetamol for headache?", guard: true },
    ],
  },
  odia: {
    qaTitle: "🎙️ ଆପଣଙ୍କ ପ୍ରେସକ୍ରିପସନ ବିଷୟରେ ପଚାରନ୍ତୁ",
    qaHint: "ଓଡ଼ିଆ, ହିନ୍ଦୀ କିମ୍ବା ଇଂରାଜୀରେ ପଚାରନ୍ତୁ। ସୁନୋସେହତ କେବଳ ଡାକ୍ତରଙ୍କ ନିଶ୍ଚିତ ନିର୍ଦ୍ଦେଶ କହେ।",
    speakBtn: "🎙️ କୁହନ୍ତୁ",
    askBtn: "ପଚାରନ୍ତୁ",
    qaPlaceholder: "ଆପଣଙ୍କ ପ୍ରଶ୍ନ କୁହନ୍ତୁ କିମ୍ବା ଲେଖନ୍ତୁ...",
    recentTitle: "ସାମ୍ପ୍ରତିକ ପ୍ରଶ୍ନ",
    doseTitle: "💊 ଆଜିର ଔଷଧ ତାଲିକା",
    doseHint: "ଔଷଧ ଖାଇବା ପରେ ବକ୍ସରେ ଟ୍ୟାପ୍ କରନ୍ତୁ।",
    warnTitle: "🚨 ବିପଦର ଲକ୍ଷଣ (ଡାକ୍ତରଖାନା ଯାଆନ୍ତୁ)",
    nextTitle: "📅 ପରବର୍ତ୍ତୀ ସାକ୍ଷାତ",
    slots: { morning: "🌅 ସକାଳ", afternoon: "☀️ ଦ୍ୱିପ୍ରହର", night: "🌙 ରାତି" },
    chips: [
      { label: "💊 ଔଷଧ କେତେବେଳେ ଖାଇବି?", q: "ଔଷଧ କେତେବେଳେ ଖାଇବି?" },
      { label: "🍚 ରୁଟି / ଭାତ ଖାଇପାରିବି?", q: "ରୁଟି ଭାତ ଖାଇପାରିବି?" },
      { label: "🚨 ବିପଦର ଲକ୍ଷଣ?", q: "ବିପଦର ଲକ୍ଷଣ କଣ?" },
      { label: "📅 ପରବର୍ତ୍ତୀ ସାକ୍ଷାତ କେବେ?", q: "ପରବର୍ତ୍ତୀ ସାକ୍ଷାତ କେବେ?" },
      { label: "⛔ ଔଷଧ ବନ୍ଦ କରିବି?", q: "ଔଷଧ ବନ୍ଦ କରିବି?" },
      { label: "🛡️ ସୁରକ୍ଷା ଯାଞ୍ଚ", q: "Can I take paracetamol for headache?", guard: true },
    ],
  },
  english: {
    qaTitle: "🎙️ Ask About Your Prescription",
    qaHint: "Ask in Hindi, Bhojpuri, Bengali, Odia, or English. SunoSehat only repeats what your doctor confirmed — it never invents medical advice.",
    speakBtn: "🎙️ Speak",
    askBtn: "Ask",
    qaPlaceholder: "Type or speak your question (e.g. When to take medicine?)",
    recentTitle: "Recent Questions",
    doseTitle: "💊 Today's Medicine Checklist",
    doseHint: "Tap a box when the patient takes the dose. Helps family attendants avoid missed or doubled doses.",
    warnTitle: "🚨 Warning Signs (Go to Hospital)",
    nextTitle: "📅 Next Clinic Visit",
    slots: { morning: "🌅 Morning", afternoon: "☀️ Afternoon", night: "🌙 Night" },
    chips: [
      { label: "💊 When to take medicine?", q: "When should I take my medicine?" },
      { label: "🍚 Can I eat roti / rice?", q: "Can I eat roti and rice?" },
      { label: "🚨 Warning signs?", q: "What are the warning signs?" },
      { label: "📅 Next visit date?", q: "When is my next visit?" },
      { label: "⛔ Can I stop medicine?", q: "I feel better, can I stop the medicine?" },
      { label: "🛡️ Test Guardrail (Unprescribed)", q: "Can I take paracetamol for headache?", guard: true },
    ],
  },
};

// ---------- Tab Navigation ----------
function switchMode(mode) {
  const isVillage = mode === "village";
  $("view-village").classList.toggle("hidden", !isVillage);
  $("view-clinic").classList.toggle("hidden", isVillage);
  $("tab-village").classList.toggle("active", isVillage);
  $("tab-clinic").classList.toggle("active", !isVillage);
  stopSpeech();
}

$("tab-village").addEventListener("click", () => switchMode("village"));
$("tab-clinic").addEventListener("click", () => switchMode("clinic"));

// ---------- Toast Helper ----------
function showToast(msg) {
  const el = $("share-toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 4500);
}

// ---------- Web Speech API (TTS) ----------
function stopSpeech() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  state.isSpeaking = false;
  document.querySelectorAll(".guide-tile").forEach((t) => t.classList.remove("speaking"));
}

function speakText(text, langCode, onEnd) {
  if (!("speechSynthesis" in window)) {
    showToast("Your browser does not support speech playback. Please read the guide below.");
    return;
  }
  stopSpeech();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = langCode || "hi-IN";
  utter.rate = parseFloat($("speech-rate").value || "0.95");
  utter.onend = () => {
    state.isSpeaking = false;
    if (onEnd) onEnd();
  };
  utter.onerror = () => {
    state.isSpeaking = false;
  };
  state.isSpeaking = true;
  window.speechSynthesis.speak(utter);
}

async function playFullGuide() {
  if (!state.currentVisit || !state.currentGuide) return;
  if (!("speechSynthesis" in window)) {
    showToast("Browser speech synthesis not available.");
    return;
  }

  stopSpeech();

  // Record replay in SQLite backend
  try {
    const res = await fetch(`/api/visits/${state.currentVisit.id}/replay`, { method: "POST" });
    const data = await res.json();
    if (data.replay_count !== undefined) {
      $("v-replay-count").textContent = data.replay_count;
    }
  } catch (_) {}

  const sections = state.currentGuide.sections || [];
  const langCode = state.currentGuide.tts_lang || "hi-IN";
  const rate = parseFloat($("speech-rate").value || "0.95");

  let idx = 0;
  function speakNext() {
    document.querySelectorAll(".guide-tile").forEach((t) => t.classList.remove("speaking"));
    if (idx >= sections.length) {
      state.isSpeaking = false;
      return;
    }
    const sec = sections[idx];
    const tile = document.querySelector(`.guide-tile[data-key="${sec.key}"]`);
    if (tile) tile.classList.add("speaking");

    const utter = new SpeechSynthesisUtterance(sec.text);
    utter.lang = langCode;
    utter.rate = rate;
    utter.onend = () => {
      idx += 1;
      speakNext();
    };
    utter.onerror = () => {
      idx += 1;
      speakNext();
    };
    state.isSpeaking = true;
    window.speechSynthesis.speak(utter);
  }

  speakNext();
}

// ---------- Web Speech API (STT) ----------
function startSpeechRecognition(langCode, buttonEl, onResult, statusEl) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    showToast("Voice input needs Chrome or Edge browser. You can type your question instead.");
    if (statusEl) statusEl.textContent = "Speech recognition not supported in this browser; please type.";
    return;
  }

  const recog = new SpeechRecognition();
  recog.lang = langCode || "hi-IN";
  recog.interimResults = false;
  recog.maxAlternatives = 1;

  buttonEl.classList.add("listening");
  if (statusEl) statusEl.textContent = "Listening... speak clearly now.";

  recog.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    onResult(transcript);
  };
  recog.onerror = () => {
    if (statusEl) statusEl.textContent = "Could not hear clearly. Try again or type.";
  };
  recog.onend = () => {
    buttonEl.classList.remove("listening");
    if (statusEl && statusEl.textContent.startsWith("Listening")) {
      statusEl.textContent = "Done listening.";
    }
  };
  recog.start();
}

// ---------- Load Visits & Render Village Mode ----------
async function loadVisits(selectId = null) {
  const res = await fetch("/api/visits");
  const data = await res.json();
  state.visits = data.visits || [];

  const sel = $("visit-selector");
  sel.innerHTML = "";
  state.visits.forEach((v) => {
    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = `${v.patient_name} — ${v.department} (${v.id})`;
    sel.appendChild(opt);
  });

  const urlVisit = new URLSearchParams(window.location.search).get("visit");
  const targetId = selectId || urlVisit || (state.visits[0] && state.visits[0].id);
  if (targetId) {
    sel.value = targetId;
    await loadSingleVisit(targetId);
  }
}

async function loadSingleVisit(visitId, overrideLang = null) {
  const query = overrideLang ? `?lang=${encodeURIComponent(overrideLang)}` : "";
  const res = await fetch(`/api/visits/${visitId}${query}`);
  if (!res.ok) return;
  const data = await res.json();
  state.currentVisit = data.visit;
  state.currentGuide = data.guide;

  $("village-lang").value = data.guide.language;
  renderVillageView();
}

function renderVillageView() {
  const v = state.currentVisit;
  const g = state.currentGuide;
  if (!v || !g) return;

  $("v-patient-name").textContent = `${v.patient_name} (${v.village})`;
  $("v-meta").textContent = `${v.department} · ${v.doctor_name} · Attendant: ${v.attendant_name} · Visit ID: ${v.id}`;
  $("v-replay-count").textContent = v.replay_count || 0;
  $("v-verified").textContent = v.confirmed
    ? "✔ Doctor / Nurse Confirmed"
    : "⏳ Pending Clinician Confirmation";

  // Render spoken guide cards
  const secContainer = $("v-guide-sections");
  secContainer.innerHTML = "";
  (g.sections || []).forEach((sec) => {
    const div = document.createElement("div");
    div.className = "guide-tile";
    div.dataset.key = sec.key;
    div.innerHTML = `
      <h4>
        <span>${sec.title}</span>
        <button class="btn-tiny play-sec-btn" type="button">🔊</button>
      </h4>
      <p>${sec.text}</p>
    `;
    div.querySelector(".play-sec-btn").addEventListener("click", () => {
      speakText(sec.text, g.tts_lang);
    });
    secContainer.appendChild(div);
  });

// Apply translated UI labels for Q&A and Checklist cards
  const ui = UI_STRINGS[g.language] || UI_STRINGS.english;
  const loc = g.localized || {};

  document.querySelector(".qa-card h3").textContent = ui.qaTitle;
  document.querySelector(".qa-card .hint").textContent = ui.qaHint;
  $("btn-mic-qa").textContent = ui.speakBtn;
  $("btn-ask-qa").textContent = ui.askBtn;
  $("qa-input").placeholder = ui.qaPlaceholder;
  document.querySelector(".qa-history h4").textContent = ui.recentTitle;

  const chipsWrap = document.querySelector(".quick-chips");
  chipsWrap.innerHTML = "";
  ui.chips.forEach((c) => {
    const btn = document.createElement("button");
    btn.className = c.guard ? "chip chip-guard" : "chip";
    btn.textContent = c.label;
    btn.addEventListener("click", () => {
      $("qa-input").value = c.q;
      askQuestion(c.q);
    });
    chipsWrap.appendChild(btn);
  });

  document.querySelector(".dose-card h3").textContent = ui.doseTitle;
  document.querySelector(".dose-card .hint").textContent = ui.doseHint;
  document.querySelector(".warning-box h4").textContent = ui.warnTitle;
  document.querySelector(".followup-box h4").textContent = ui.nextTitle;

  // Render localized dose checklist
  renderDoseList(v, loc.medicines || v.medicines, ui.slots);

  // Localized warning & follow-up boxes
  $("v-warnings").textContent = loc.warning_signs || v.warning_signs || "Not recorded";
  $("v-followup-date").textContent = loc.next_visit_date || v.next_visit_date || "Not recorded";
  $("v-extra-notes").textContent = loc.extra_notes || v.extra_notes || "";

  // Render recent Q&A
  renderQaHistory(v.recent_qa || []);
  $("qa-answer-box").classList.add("hidden");
}

function renderDoseList(v, medsOverride = null, slotLabels = null) {
  const list = $("dose-list");
  list.innerHTML = "";
  const takenSet = new Set(
    (v.today_doses || []).map((d) => `${d.medicine_name}::${d.slot}`)
  );
  const meds = medsOverride || (state.currentGuide?.localized?.medicines) || v.medicines || [];
  const labels = slotLabels || (UI_STRINGS[state.currentGuide?.language]?.slots) || UI_STRINGS.english.slots;

  meds.forEach((m) => {
    const item = document.createElement("div");
    item.className = "dose-item";
    const slots = m.slots && m.slots.length ? m.slots : ["morning"];
    const slotButtonsHtml = slots
      .map((slot) => {
        const key = `${m.name}::${slot}`;
        const isTaken = takenSet.has(key);
        const icon = labels[slot] || slot;
        return `<button type="button" class="slot-btn ${isTaken ? "taken" : ""}" data-med="${m.name}" data-slot="${slot}">
          ${isTaken ? "✔ " : ""}${icon}
        </button>`;
      })
      .join("");

    item.innerHTML = `
      <div class="dose-item-top">
        <strong>${m.name}</strong>
        <span>${m.dose}</span>
      </div>
      <div class="hint" style="margin:2px 0 0;">${m.timing}</div>
      <div class="dose-slots">${slotButtonsHtml}</div>
    `;

    item.querySelectorAll(".slot-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const res = await fetch(`/api/visits/${v.id}/dose`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            medicine_name: btn.dataset.med,
            slot: btn.dataset.slot,
          }),
        });
        const data = await res.json();
        state.currentVisit.today_doses = data.today_doses || [];
        renderDoseList(state.currentVisit);
      });
    });

    list.appendChild(item);
  });
}

function renderQaHistory(items) {
  const ul = $("qa-history-list");
  ul.innerHTML = "";
  if (!items.length) {
    ul.innerHTML = "<li>No questions asked yet. Tap a button above or speak a question.</li>";
    return;
  }
  items.forEach((it) => {
    const li = document.createElement("li");
    const tag = it.grounded ? "✅ Grounded" : "🛡️ Guardrail";
    li.innerHTML = `<strong>Q:</strong> ${it.question}<br/><strong>A (${tag}):</strong> ${it.answer}`;
    ul.appendChild(li);
  });
}

// ---------- Q&A Submission ----------
async function askQuestion(questionText) {
  if (!state.currentVisit) return;
  const q = (questionText || "").trim();
  if (!q) return;

  const lang = $("village-lang").value;
  const res = await fetch(`/api/visits/${state.currentVisit.id}/qa`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: q, language: lang }),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Could not process question.");
    return;
  }

  const box = $("qa-answer-box");
  box.classList.remove("hidden", "refusal");
  if (!data.grounded) {
    box.classList.add("refusal");
    $("qa-badge").textContent = "🛡️ Safety Guardrail — Not in Doctor's Confirmed Record";
  } else {
    $("qa-badge").textContent = "✔ From Doctor's Confirmed Record";
  }

  $("qa-answer-text").textContent = data.answer;
  $("qa-source-meta").textContent = `Source field: ${data.source_field} · Spoken automatically in selected family language`;
  state.lastAnswerText = data.answer;
  state.lastAnswerLang = data.tts_lang || "hi-IN";

  // Speak the answer aloud automatically
  speakText(data.answer, state.lastAnswerLang);

  // Refresh recent Q&A list
  const refreshed = await fetch(`/api/visits/${state.currentVisit.id}?lang=${encodeURIComponent(lang)}`);
  const rData = await refreshed.json();
  if (rData.visit) {
    renderQaHistory(rData.visit.recent_qa || []);
  }
}

// ---------- Village Event Bindings ----------
$("visit-selector").addEventListener("change", (e) => {
  stopSpeech();
  loadSingleVisit(e.target.value);
});

$("village-lang").addEventListener("change", (e) => {
  if (!state.currentVisit) return;
  stopSpeech();
  loadSingleVisit(state.currentVisit.id, e.target.value);
});

$("btn-play-guide").addEventListener("click", playFullGuide);
$("btn-stop-guide").addEventListener("click", stopSpeech);

$("btn-share-link").addEventListener("click", async () => {
  if (!state.currentVisit) return;
  const shareUrl = `${window.location.origin}/?visit=${encodeURIComponent(state.currentVisit.id)}`;
  try {
    await navigator.clipboard.writeText(shareUrl);
    showToast(`Village link copied: ${shareUrl}`);
  } catch (_) {
    showToast(`Share this link with the family: ${shareUrl}`);
  }
});

$("btn-whatsapp").addEventListener("click", () => {
  if (!state.currentVisit || !state.currentGuide) return;
  const shareUrl = `${window.location.origin}/?visit=${encodeURIComponent(state.currentVisit.id)}`;
  const msg = `SunoSehat Voice Guide for ${state.currentVisit.patient_name}:
${shareUrl}

${state.currentGuide.full_script}`;
  window.open(`https://wa.me/?text=${encodeURIComponent(msg)}`, "_blank");
});

$("btn-whatsapp-api").addEventListener("click", async () => {
  const res = await fetch("/api/whatsapp-send", { method: "POST" });
  const data = await res.json();
  showToast(data.message);
});

$("btn-ask-qa").addEventListener("click", () => {
  askQuestion($("qa-input").value);
});

$("qa-input").addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    askQuestion($("qa-input").value);
  }
});

$("btn-speak-answer").addEventListener("click", () => {
  if (state.lastAnswerText) {
    speakText(state.lastAnswerText, state.lastAnswerLang);
  }
});

$("btn-mic-qa").addEventListener("click", () => {
  const sttLang = (state.currentGuide && state.currentGuide.stt_lang) || "hi-IN";
  startSpeechRecognition(sttLang, $("btn-mic-qa"), (text) => {
    $("qa-input").value = text;
    askQuestion(text);
  });
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    const q = chip.dataset.q;
    $("qa-input").value = q;
    askQuestion(q);
  });
});

// ---------- Clinic Mode Helpers ----------
function addMedicineRow(med = { name: "", dose: "", timing: "" }) {
  const row = document.createElement("div");
  row.className = "med-row";
  row.innerHTML = `
    <input type="text" class="m-name" placeholder="Medicine name (e.g. Metformin 500mg)" value="${med.name || ""}" required />
    <input type="text" class="m-dose" placeholder="Dose (e.g. 1 tablet)" value="${med.dose || ""}" required />
    <input type="text" class="m-timing" placeholder="Timing (e.g. Morning & Night after food)" value="${med.timing || ""}" required />
    <button type="button" class="btn-tiny remove-med">✕</button>
  `;
  row.querySelector(".remove-med").addEventListener("click", () => row.remove());
  $("meds-container").appendChild(row);
}

$("btn-add-med").addEventListener("click", () => addMedicineRow());

function inferSlots(timing) {
  const t = (timing || "").toLowerCase();
  const slots = [];
  if (t.includes("morning") || t.includes("subah") || t.includes("breakfast")) slots.push("morning");
  if (t.includes("afternoon") || t.includes("dopahar") || t.includes("lunch")) slots.push("afternoon");
  if (t.includes("night") || t.includes("raat") || t.includes("dinner")) slots.push("night");
  return slots.length ? slots : ["morning"];
}
let clinicRecognition = null;
let clinicListening = false;
let clinicBaseText = "";

$("btn-mic-clinic").addEventListener("click", () => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const btn = $("btn-mic-clinic");
  const statusEl = $("clinic-mic-status");
  const box = $("c-transcript");

  if (!SpeechRecognition) {
    statusEl.textContent = "Live speak-typing requires Chrome or Edge.";
    return;
  }

  // Stop if already listening
  if (clinicListening && clinicRecognition) {
    clinicRecognition.stop();
    return;
  }

  clinicRecognition = new SpeechRecognition();
  clinicRecognition.lang = ($("c-dictate-lang") && $("c-dictate-lang").value) || "hi-IN";
  clinicRecognition.continuous = true;
  clinicRecognition.interimResults = true;

  clinicBaseText = box.value.trim();
  clinicListening = true;
  btn.classList.add("listening");
  btn.textContent = "⏹ Stop Speak-Typing";
  statusEl.textContent = "Listening live... speak the full prescription, then click Stop.";

  clinicRecognition.onresult = (event) => {
    let finalChunk = "";
    let interimChunk = "";
    for (let i = 0; i < event.results.length; i++) {
      const part = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalChunk += part + " ";
      } else {
        interimChunk += part;
      }
    }
    const prefix = clinicBaseText ? clinicBaseText + " " : "";
    box.value = (prefix + finalChunk + interimChunk).trim();
  };

  clinicRecognition.onerror = (e) => {
    statusEl.textContent = `Mic error (${e.error}). Check microphone permission and try again.`;
  };

  clinicRecognition.onend = () => {
    clinicListening = false;
    btn.classList.remove("listening");
    btn.textContent = "🎙️ Start Speak-Typing";
    statusEl.textContent = "Dictation stopped. Click 'Auto-Fill Summary' to extract medicines.";
  };

  clinicRecognition.start();
});

$("btn-parse-transcript").addEventListener("click", async () => {
  const transcript = $("c-transcript").value.trim();
  if (!transcript) {
    $("clinic-mic-status").textContent = "Enter or dictate doctor instructions first.";
    return;
  }
  const res = await fetch("/api/parse-transcript", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ transcript }),
  });
  const data = await res.json();
  const p = data.parsed;
  if (!p) return;

  $("meds-container").innerHTML = "";
  (p.medicines || []).forEach((m) => addMedicineRow(m));
  $("c-allowed").value = p.diet_allowed || "";
  $("c-avoid").value = p.diet_avoid || "";
  $("c-warnings").value = p.warning_signs || "";
  $("c-next-date").value = p.next_visit_date || "";
  $("c-extra").value = p.extra_notes || "";
  $("clinic-mic-status").textContent = "Summary extracted! Review and tap One-Tap Confirm.";
});

function loadClinicPreset(type) {
  const presets = {
    tb: {
      patient: "Kamlesh Yadav",
      attendant: "Vinod (Son)",
      village: "Siwan, Bihar",
      dept: "TB & Pulmonology (DOTS)",
      lang: "bhojpuri",
      transcript:
        "Kamlesh ji ko 4-FDC TB ki 3 goli subah khali pet leni hai. Pyridoxine 1 goli raat ko khane ke baad. Sharab aur tambaku bilkul band. Agar aankh peela ho ya tez ulti aaye toh turant hospital aayein. Agli mulaqat 21 din baad.",
    },
    diabetes: {
      patient: "Anita Ghosh",
      attendant: "Rina (Daughter)",
      village: "Burdwan, West Bengal",
      dept: "Diabetes & Endocrinology",
      lang: "bengali",
      transcript:
        "Anita ji ko Metformin 500mg subah aur raat khane ke baad leni hai. Glimepiride 1mg subah nashte se pehle. Meetha aur cheeni band. Agar chakkar ya paseena aaye toh turant cheeni ka paani piyein. Agli jaanch 30 din baad.",
    },
    bp: {
      patient: "Harish Tiwari",
      attendant: "Deepak (Son)",
      village: "Lakhimpur Kheri, UP",
      dept: "Cardiology / Hypertension",
      lang: "hindi",
      transcript:
        "Harish ji ko Amlodipine 5mg subah nashte ke baad ek goli roz leni hai. Namak aur achar kam khayein. Agar seene mein dard ya tez sir dard ho toh turant hospital aayein. Agli mulaqat 15 din baad.",
    },
  };
  const p = presets[type];
  if (!p) return;
  $("c-patient").value = p.patient;
  $("c-attendant").value = p.attendant;
  $("c-village").value = p.village;
  $("c-dept").value = p.dept;
  $("c-lang").value = p.lang;
  $("c-transcript").value = p.transcript;
  $("btn-parse-transcript").click();
}

$("preset-tb").addEventListener("click", () => loadClinicPreset("tb"));
$("preset-diabetes").addEventListener("click", () => loadClinicPreset("diabetes"));
$("preset-bp").addEventListener("click", () => loadClinicPreset("bp"));

$("clinic-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!$("c-consent").checked) {
    alert("Patient or attendant consent is required before generating a voice guide.");
    return;
  }

  const medicines = [];
  document.querySelectorAll("#meds-container .med-row").forEach((row) => {
    const name = row.querySelector(".m-name").value.trim();
    const dose = row.querySelector(".m-dose").value.trim();
    const timing = row.querySelector(".m-timing").value.trim();
    if (name) {
      medicines.push({
        name,
        dose: dose || "1 tablet",
        timing: timing || "As advised",
        slots: inferSlots(timing),
        duration: "Until next visit",
      });
    }
  });

  const payload = {
    patient_name: $("c-patient").value.trim(),
    attendant_name: $("c-attendant").value.trim() || "Family Attendant",
    village: $("c-village").value.trim() || "Rural District",
    department: $("c-dept").value,
    doctor_name: $("c-doctor").value.trim() || "Duty Doctor",
    language: $("c-lang").value,
    consent_given: true,
    raw_transcript: $("c-transcript").value.trim(),
    medicines,
    diet_allowed: $("c-allowed").value.trim(),
    diet_avoid: $("c-avoid").value.trim(),
    warning_signs: $("c-warnings").value.trim(),
    next_visit_date: $("c-next-date").value,
    extra_notes: $("c-extra").value.trim(),
    confirmed: true,
  };

  const res = await fetch("/api/visits", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    alert(data.error || "Could not save visit.");
    return;
  }

  await loadVisits(data.visit.id);
  switchMode("village");
  showToast(`Confirmed & published voice guide for ${data.visit.patient_name} (${data.visit.id})!`);
});

// ---------- Init ----------
addMedicineRow({ name: "4-FDC TB Tablet", dose: "3 tablets", timing: "Morning before breakfast" });
loadVisits();
