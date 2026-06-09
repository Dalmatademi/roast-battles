# 🔥 Roast Battles

Back-and-forth AI roast battle app. You pick a persona, throw your best roast, and the AI (Nous: Hermes 3 405B Instruct via OpenRouter) fires back in character.

## Personas

| Persona | Style |
|---------|-------|
| 🎤 Savage Comedian | Brutal stand-up comic |
| 📜 Shakespearean Insulter | Elizabethan poetic burns |
| 🎧 Street Poet | Hip-hop battle bars |
| 🙄 Sarcastic Bestie | Passive-aggressive "concern" |
| 💼 Corporate Karen | HR-approved devastation |
| 👵 Grandma No Filter | Sweet tone, savage truth |

## Quick Start

### 1. Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Set your OpenRouter API key (optional — works without it in demo mode)

```bash
cp .env.example .env
# Edit .env and paste your key from https://openrouter.ai/keys
```

### 3. Start the backend

```bash
cd backend
python app.py
```

### 4. Open the frontend

Open `frontend/index.html` in your browser (or use Live Server).

## How It Works

- **Backend**: Flask server on `localhost:5000` that proxies roast requests to the OpenRouter API
- **Frontend**: Vanilla HTML/CSS/JS chat interface with persona selector
- **No API key?** The app falls back to built-in mock roasts so you can still experience the UI
