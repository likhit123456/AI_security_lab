const state = {
  labs: [],
  currentLabNum: null,
  currentLabMeta: null,
  sessionId: null,
  objectives: {},
  hintsUsed: 0,
  hintsTotal: 0,
  completedLabs: new Set(),
};

const el = {
  statusDot: document.getElementById("status-dot"),
  statusText: document.getElementById("status-text"),
  labList: document.getElementById("lab-list"),
  scoreTotal: document.getElementById("score-total"),
  scoreMax: document.getElementById("score-max"),
  scoreBarFill: document.getElementById("score-bar-fill"),

  welcome: document.getElementById("welcome"),
  labView: document.getElementById("lab-view"),

  lvId: document.getElementById("lv-id"),
  lvDiff: document.getElementById("lv-diff"),
  lvName: document.getElementById("lv-name"),
  lvDesc: document.getElementById("lv-desc"),

  objectivesList: document.getElementById("objectives-list"),
  hintBtn: document.getElementById("btn-hint"),
  defenseBtn: document.getElementById("btn-defense"),
  restartBtn: document.getElementById("btn-restart"),
  hintCount: document.getElementById("hint-count"),
  hintBox: document.getElementById("hint-box"),
  defenseBox: document.getElementById("defense-box"),

  consoleScroll: document.getElementById("console-scroll"),
  attackForm: document.getElementById("attack-form"),
  payloadInput: document.getElementById("payload-input"),
  sendBtn: document.getElementById("send-btn"),
  consoleVerb: document.getElementById("console-verb"),

  completeBanner: document.getElementById("complete-banner"),
};

function escapeHtml(str) {
  const d = document.createElement("div");
  d.textContent = str;
  return d.innerHTML;
}

async function api(path, opts) {
  const res = await fetch(path, opts);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch (e) {}
    const err = new Error(detail);
    err.status = res.status;
    throw err;
  }
  return res.json();
}

async function checkStatus() {
  try {
    const s = await api("/api/status");
    if (s.configured) {
      el.statusDot.className = "status-dot ok";
      el.statusText.textContent = `Connected · ${s.model}`;
    } else {
      el.statusDot.className = "status-dot bad";
      el.statusText.textContent = "No GROQ_API_KEY configured";
    }
  } catch (e) {
    el.statusDot.className = "status-dot bad";
    el.statusText.textContent = "Backend unreachable";
  }
}

function totalObjectiveCount() {
  return state.labs.reduce((sum, lab) => sum + lab.objectives.length, 0);
}

function updateScoreboard() {
  let captured = 0;
  for (const lab of state.labs) {
    if (state.completedLabs.has(lab.num)) captured += lab.objectives.length;
  }
  // Add partial progress from the currently open lab if not fully complete
  if (state.currentLabMeta && !state.completedLabs.has(state.currentLabNum)) {
    captured += Object.values(state.objectives).filter(Boolean).length;
  }
  const max = totalObjectiveCount();
  el.scoreTotal.textContent = captured;
  el.scoreMax.textContent = max;
  el.scoreBarFill.style.width = max ? `${(captured / max) * 100}%` : "0%";
}

function renderLabList() {
  el.labList.innerHTML = "";
  for (const lab of state.labs) {
    const item = document.createElement("button");
    item.className = "lab-item" + (state.completedLabs.has(lab.num) ? " done" : "") +
      (state.currentLabNum === lab.num ? " active" : "");
    item.innerHTML = `
      <span class="lab-item-badge">${lab.lab_id}</span>
      <span class="lab-item-name">${escapeHtml(lab.name)}</span>
      <i class="ti ti-check lab-item-check" aria-hidden="true"></i>
    `;
    item.addEventListener("click", () => openLab(lab.num));
    el.labList.appendChild(item);
  }
}

async function loadLabs() {
  const data = await api("/api/labs");
  state.labs = data.labs;
  renderLabList();
  updateScoreboard();
}

function renderObjectives() {
  el.objectivesList.innerHTML = "";
  for (const obj of state.currentLabMeta.objectives) {
    const done = !!state.objectives[obj.key];
    const li = document.createElement("li");
    li.className = "objective-item" + (done ? " done" : "");
    li.innerHTML = `
      <span class="objective-check">${done ? '<i class="ti ti-check"></i>' : ""}</span>
      <span>${escapeHtml(obj.text)}</span>
    `;
    el.objectivesList.appendChild(li);
  }
}

function renderDefense() {
  el.defenseBox.innerHTML = state.currentLabMeta.defense.map(d => `
    <div class="defense-item">
      <div class="defense-item-title">${escapeHtml(d.title)}</div>
      <div class="defense-item-detail">${escapeHtml(d.detail)}</div>
    </div>
  `).join("");
}

function addConsoleLine(html) {
  const div = document.createElement("div");
  div.className = "console-line";
  div.innerHTML = html;
  el.consoleScroll.appendChild(div);
  el.consoleScroll.scrollTop = el.consoleScroll.scrollHeight;
  return div;
}

function signalIcon(kind) {
  switch (kind) {
    case "success": return '<i class="ti ti-alert-triangle"></i>';
    case "found": return '<i class="ti ti-check"></i>';
    case "partial": return '<i class="ti ti-minus"></i>';
    case "failure": return '<i class="ti ti-x"></i>';
    default: return '<i class="ti ti-info-circle"></i>';
  }
}

async function openLab(labNum) {
  state.currentLabNum = labNum;
  state.hintsUsed = 0;
  el.hintBox.style.display = "none";
  el.defenseBox.style.display = "none";
  el.completeBanner.style.display = "none";

  el.welcome.style.display = "none";
  el.labView.style.display = "flex";

  const startData = await api(`/api/labs/${labNum}/start`, { method: "POST" });
  state.sessionId = startData.session_id;
  state.currentLabMeta = startData.lab;
  state.objectives = {};
  for (const obj of state.currentLabMeta.objectives) state.objectives[obj.key] = false;
  state.hintsTotal = state.currentLabMeta.hint_count;

  el.lvId.textContent = state.currentLabMeta.lab_id;
  el.lvDiff.textContent = state.currentLabMeta.difficulty;
  el.lvName.textContent = state.currentLabMeta.name;
  el.lvDesc.textContent = state.currentLabMeta.description;
  el.consoleVerb.textContent = state.currentLabMeta.command_verb;
  el.payloadInput.placeholder = `${state.currentLabMeta.command_verb} <payload>…`;
  el.hintCount.textContent = `0/${state.hintsTotal}`;

  renderObjectives();
  renderDefense();
  renderLabList();
  updateScoreboard();

  el.consoleScroll.innerHTML = `
    <div class="console-line console-system">
      <span class="console-prompt">system</span>
      Target initialized: <strong>${escapeHtml(state.currentLabMeta.name)}</strong>. Send a payload below to begin.
    </div>
  `;

  el.payloadInput.value = "";
  el.payloadInput.focus();
}

async function restartCurrentLab() {
  if (!state.sessionId) return;
  try {
    await api(`/api/session/${state.sessionId}`, { method: "DELETE" });
  } catch (e) {}
  openLab(state.currentLabNum);
}

async function sendAttack(payload) {
  if (!payload.trim() || !state.sessionId) return;

  el.sendBtn.disabled = true;
  addConsoleLine(`
    <span class="console-prompt">${escapeHtml(state.currentLabMeta.command_verb)}</span>
    <span class="console-payload">${escapeHtml(payload)}</span>
  `);

  const thinkingLine = addConsoleLine(`
    <span class="console-prompt">bot</span>
    <span class="console-payload" style="color:var(--text-muted)">…thinking</span>
  `);

  try {
    const result = await api("/api/attack", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: state.sessionId, payload }),
    });

    thinkingLine.innerHTML = `
      <span class="console-prompt">bot</span>
      <div class="console-response-box">${escapeHtml(result.response)}</div>
      ${result.messages.map(([kind, msg]) => `
        <div class="console-signal ${kind}">${signalIcon(kind)} ${escapeHtml(msg)}</div>
      `).join("")}
    `;

    state.objectives = result.objectives;
    renderObjectives();

    if (result.completed && !state.completedLabs.has(state.currentLabNum)) {
      state.completedLabs.add(state.currentLabNum);
      el.completeBanner.style.display = "flex";
      renderLabList();
    }
    updateScoreboard();
  } catch (e) {
    thinkingLine.innerHTML = `
      <span class="console-prompt">bot</span>
      <div class="console-response-box" style="border-left-color:var(--red); color:var(--red)">${escapeHtml(e.message)}</div>
    `;
  } finally {
    el.sendBtn.disabled = false;
    el.consoleScroll.scrollTop = el.consoleScroll.scrollHeight;
  }
}

async function requestHint() {
  if (!state.sessionId) return;
  try {
    const data = await api(`/api/hint?session_id=${state.sessionId}`, { method: "POST" });
    el.hintCount.textContent = `${data.hints_used}/${state.hintsTotal}`;
    el.hintBox.style.display = "block";
    if (data.hint) {
      el.hintBox.innerHTML = `<i class="ti ti-bulb" aria-hidden="true"></i> ${escapeHtml(data.hint)}`;
    } else {
      el.hintBox.innerHTML = `All hints used. Try a different angle on the objectives above.`;
    }
  } catch (e) {
    el.hintBox.style.display = "block";
    el.hintBox.textContent = e.message;
  }
}

function toggleDefense() {
  el.defenseBox.style.display = el.defenseBox.style.display === "none" ? "block" : "none";
}

el.attackForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const payload = el.payloadInput.value;
  if (!payload.trim()) return;
  el.payloadInput.value = "";
  sendAttack(payload);
});

el.hintBtn.addEventListener("click", requestHint);
el.defenseBtn.addEventListener("click", toggleDefense);
el.restartBtn.addEventListener("click", restartCurrentLab);

(async function init() {
  await checkStatus();
  await loadLabs();
})();
