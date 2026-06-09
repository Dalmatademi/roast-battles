/**
 * Roast Battles — Frontend App
 * Handles persona selection, chat flow, and API communication with the backend.
 */

const API_BASE = "http://localhost:5000/api";

// ── State ──────────────────────────────────────────────────────────────────
const state = {
    personas: [],
    activePersona: null,
    history: [],       // { user, ai } pairs
    isLoading: false,
};

// ── DOM refs ───────────────────────────────────────────────────────────────
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const dom = {
    personaList:    $("#personaList"),
    chatMessages:   $("#chatMessages"),
    chatForm:       $("#chatForm"),
    messageInput:   $("#messageInput"),
    btnSend:        $("#btnSend"),
    chatHeaderName: $("#chatOpponentName"),
    chatHeaderIcon: $("#chatHeaderIcon"),
    chatStatus:     $("#chatStatus"),
    typingIndicator: $("#typingIndicator"),
    charCount:      $("#charCount"),
    emptyState:     $("#emptyState"),
    btnReset:       $("#btnReset"),
};

// ── Init ───────────────────────────────────────────────────────────────────
async function init() {
    await loadPersonas();
    bindEvents();
}

// ── Load personas from backend ─────────────────────────────────────────────
async function loadPersonas() {
    try {
        const res = await fetch(`${API_BASE}/personas`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        state.personas = Object.entries(data).map(([id, info]) => ({
            id,
            name: info.name,
            description: info.description,
            emoji: info.name.split(" ")[0], // first "word" is the emoji
        }));

        renderPersonas();

        // Auto-select first persona
        if (state.personas.length > 0) {
            selectPersona(state.personas[0].id);
        }
    } catch (err) {
        console.error("Failed to load personas:", err);
        // Fallback: hardcoded personas so the UI still works
        state.personas = [
            { id: "savage-comedian", name: "🎤 Savage Comedian", description: "Brutal stand-up comic", emoji: "🎤" },
            { id: "shakespeare", name: "📜 Shakespearean Insulter", description: "Elizabethan burns", emoji: "📜" },
            { id: "street-poet", name: "🎧 Street Poet", description: "Battle rapper", emoji: "🎧" },
            { id: "sarcastic-bestie", name: "🙄 Sarcastic Bestie", description: "Passive-aggressive friend", emoji: "🙄" },
            { id: "corporate-karen", name: "💼 Corporate Karen", description: "Condescending manager", emoji: "💼" },
            { id: "grandma-no-filter", name: "👵 Grandma No Filter", description: "Sweet but savage", emoji: "👵" },
        ];
        renderPersonas();
        selectPersona(state.personas[0].id);
    }
}

// ── Render persona cards ───────────────────────────────────────────────────
function renderPersonas() {
    dom.personaList.innerHTML = state.personas.map(p => `
        <div class="persona-card" data-persona="${p.id}">
            <span class="persona-emoji">${p.emoji}</span>
            <div class="persona-info">
                <div class="persona-name">${stripEmoji(p.name)}</div>
                <div class="persona-desc">${p.description}</div>
            </div>
        </div>
    `).join("");
}

function stripEmoji(name) {
    return name.replace(/^[^\w]+/, "").trim();
}

// ── Select persona ─────────────────────────────────────────────────────────
function selectPersona(personaId) {
    state.activePersona = personaId;

    // Update card active state
    $$(".persona-card").forEach(card => {
        card.classList.toggle("active", card.dataset.persona === personaId);
    });

    // Update chat header
    const persona = state.personas.find(p => p.id === personaId);
    if (persona) {
        dom.chatHeaderName.textContent = stripEmoji(persona.name);
        dom.chatStatus.textContent = "Ready to roast";
    }

    // Clear history when switching personas
    state.history = [];
    renderMessages();
    dom.messageInput.focus();
}

// ── Send roast ─────────────────────────────────────────────────────────────
async function sendRoast(message) {
    if (state.isLoading || !message.trim()) return;

    // Add user message
    appendMessage("user", message);
    dom.messageInput.value = "";
    updateCharCount();
    hideEmptyState();

    // Show typing indicator
    state.isLoading = true;
    dom.btnSend.disabled = true;
    dom.messageInput.disabled = true;
    dom.chatStatus.textContent = "thinking...";
    showTypingIndicator();

    try {
        const res = await fetch(`${API_BASE}/roast`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message,
                persona: state.activePersona,
                history: state.history,
            }),
        });

        const data = await res.json();

        hideTypingIndicator();

        if (!res.ok || data.error) {
            showError(data.error || `Server error (${res.status})`);
        } else {
            // Add AI response
            appendMessage("ai", data.reply);
            state.history.push({ user: message, ai: data.reply });
            // Keep history from growing too large
            if (state.history.length > 25) {
                state.history = state.history.slice(-20);
            }
            dom.chatStatus.textContent = "Ready to roast";
        }
    } catch (err) {
        hideTypingIndicator();
        showError(`Connection failed: ${err.message}. Is the backend running?`);
    } finally {
        state.isLoading = false;
        dom.btnSend.disabled = false;
        dom.messageInput.disabled = false;
        dom.messageInput.focus();
    }
}

// ── Append message to chat ─────────────────────────────────────────────────
function appendMessage(role, text) {
    const div = document.createElement("div");
    div.className = `message ${role}`;

    const label = role === "user" ? "YOU" : stripEmoji(
        state.personas.find(p => p.id === state.activePersona)?.name || "OPPONENT"
    );

    div.innerHTML = `<div class="message-label">${label}</div><div>${escapeHtml(text)}</div>`;
    dom.chatMessages.appendChild(div);
    scrollToBottom();
}

function renderMessages() {
    // Clear all messages and re-render from history
    dom.chatMessages.innerHTML = "";
    if (state.history.length === 0) {
        dom.chatMessages.appendChild(dom.emptyState);
        dom.emptyState.style.display = "";
    } else {
        state.history.forEach(entry => {
            appendMessageSilent("user", entry.user);
            appendMessageSilent("ai", entry.ai);
        });
        scrollToBottom();
    }
}

function appendMessageSilent(role, text) {
    const div = document.createElement("div");
    div.className = `message ${role}`;
    const label = role === "user" ? "YOU" : stripEmoji(
        state.personas.find(p => p.id === state.activePersona)?.name || "OPPONENT"
    );
    div.innerHTML = `<div class="message-label">${label}</div><div>${escapeHtml(text)}</div>`;
    dom.chatMessages.appendChild(div);
}

// ── Helpers ────────────────────────────────────────────────────────────────
function showTypingIndicator() {
    dom.typingIndicator.style.display = "flex";
    scrollToBottom();
}

function hideTypingIndicator() {
    dom.typingIndicator.style.display = "none";
}

function hideEmptyState() {
    if (dom.emptyState && dom.emptyState.parentNode) {
        dom.emptyState.style.display = "none";
    }
}

function showError(msg) {
    const banner = document.createElement("div");
    banner.className = "error-banner";
    banner.textContent = `⚠️ ${msg}`;
    dom.chatMessages.appendChild(banner);
    scrollToBottom();
    dom.chatStatus.textContent = "Error — try again";

    // Auto-remove after 8 seconds
    setTimeout(() => banner.remove(), 8000);
}

function scrollToBottom() {
    dom.chatMessages.scrollTop = dom.chatMessages.scrollHeight;
}

function updateCharCount() {
    const len = dom.messageInput.value.length;
    dom.charCount.textContent = `${len} / 500`;
    dom.charCount.className = "char-count";
    if (len > 400) dom.charCount.classList.add("warning");
    if (len > 475) dom.charCount.classList.add("danger");
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// ── Reset battle ───────────────────────────────────────────────────────────
function resetBattle() {
    state.history = [];
    renderMessages();
    dom.chatStatus.textContent = "Fresh battle — bring the heat 🔥";
    dom.messageInput.focus();
}

// ── Event bindings ─────────────────────────────────────────────────────────
function bindEvents() {
    // Persona card clicks
    dom.personaList.addEventListener("click", (e) => {
        const card = e.target.closest(".persona-card");
        if (card) {
            selectPersona(card.dataset.persona);
        }
    });

    // Form submit
    dom.chatForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const msg = dom.messageInput.value.trim();
        if (msg) sendRoast(msg);
    });

    // Character count
    dom.messageInput.addEventListener("input", updateCharCount);

    // Reset button
    dom.btnReset.addEventListener("click", resetBattle);
}

// ── Boot ───────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", init);
