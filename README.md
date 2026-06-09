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

## Deploy to Vercel

### 1. Push to GitHub (already done)

```
https://github.com/Dalmatademi/roast-battles
```

### 2. Import into Vercel

1. Go to https://vercel.com/new
2. Import `Dalmatademi/roast-battles`
3. Vercel auto-detects: Python (api/) + static (root)
4. Set environment variable in Vercel dashboard:
   - `OPENROUTER_API_KEY` = your key from https://openrouter.ai/keys
5. Deploy

**No API key?** The app works in demo mode with built-in mock roasts — deploy without the env var and it'll still work.

### Project structure (Vercel-optimized)

```
roast-battles/
├── api/
│   └── index.py          ← Flask serverless function (/api)
├── index.html            ← Static frontend
├── style.css
├── app.js
├── requirements.txt      ← Python deps (flask, openai, flask-cors)
├── vercel.json           ← 30s function timeout
├── backend/              ← Keep for local dev (python app.py)
└── frontend/             ← Original static files
```

## Local Development

```bash
cd backend
pip install -r requirements.txt
python app.py
# Open frontend/index.html in your browser
```
