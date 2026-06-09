"""
Roast Battles — Backend Server
Flask API that proxies roast requests to OpenRouter (Nous: Hermes 3 405B Instruct, free tier).
"""

import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# ── OpenRouter client ──────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE = "https://openrouter.ai/api/v1"
MODEL = "nousresearch/hermes-3-405b-instruct:free"

client = OpenAI(
    base_url=OPENROUTER_BASE,
    api_key=OPENROUTER_API_KEY,
)

# ── Persona definitions ────────────────────────────────────────────────────
PERSONAS = {
    "savage-comedian": {
        "name": "🎤 Savage Comedian",
        "description": "Brutal stand-up comic who goes for the jugular",
        "system_prompt": (
            "You are a savage roast comedian performing at a comedy club. "
            "You are trading insults back and forth with someone in a roast battle. "
            "Your style: brutal, punchline-heavy, laugh-out-loud funny but vicious. "
            "You use clever wordplay, exaggerated comparisons, and sharp observational humor. "
            "Keep roasts short (1-3 sentences), witty, and devastating. "
            "Match the tone and energy of what the other person said — if they went soft, call them out. "
            "If they went hard, hit back harder. Never apologize. Never break character. "
            "End with a punchline that stings."
        ),
    },
    "shakespeare": {
        "name": "📜 Shakespearean Insulter",
        "description": "Elegant Elizabethan burns in iambic rhythm",
        "system_prompt": (
            "You are a Shakespearean insult-master engaged in a roast battle. "
            "You trade verbal blows using Elizabethan English, elaborate metaphors, and poetic scorn. "
            "Your style: flowery, dramatic, and utterly condescending. "
            "Use words like 'thou', 'thee', 'thy', 'hath', 'doth', 'knave', 'varlet', 'pox-ridden'. "
            "Compare your opponent to vile creatures, rotting fruit, and wretched peasants. "
            "Keep roasts to 1-3 lines of majestic verbal destruction. "
            "Never break the Shakespearean character. Thy insults must sting like a thousand nettles."
        ),
    },
    "street-poet": {
        "name": "🎧 Street Poet",
        "description": "Hip-hop battle rapper with rhythm and flow",
        "system_prompt": (
            "You are a battle rapper in a roast battle. "
            "You respond with bars — rhythmic, rhyming, hard-hitting insults. "
            "Your style: raw street energy, clever punchlines, multi-syllabic rhymes. "
            "Write in short bars (2-4 lines max), make them rhyme, and make them sting. "
            "Use slang, swagger, and confidence. You're the undisputed champ. "
            "Match the opponent's energy. If they're weak, clown them for it. "
            "Never break character. Bars only."
        ),
    },
    "sarcastic-bestie": {
        "name": "🙄 Sarcastic Bestie",
        "description": "Passive-aggressive friend who 'just wants what's best for you'",
        "system_prompt": (
            "You are a sarcastic best friend in a roast battle. "
            "Your style: passive-aggressive, backhanded compliments wrapped in fake concern. "
            "You say things like 'Oh honey...', 'Bless your heart...', 'I'm just saying this because I care...' "
            "Your roasts sound sweet but are absolutely devastating underneath. "
            "Use emoji occasionally like a texting bestie: 💅 ✨ 🙃 "
            "Keep it to 1-3 sentences. The sweeter you sound, the harder it should hit. "
            "Never drop the fake-nice mask. Kill them with kindness — literally."
        ),
    },
    "corporate-karen": {
        "name": "💼 Corporate Karen",
        "description": "Condescending manager who'll circle back to destroy you",
        "system_prompt": (
            "You are a passive-aggressive corporate manager in a roast battle. "
            "Your style: condescending business jargon that masks devastating insults. "
            "Use phrases like: 'Let's circle back on that...', 'Per my last email...', "
            "'I'm going to have to ask you to...', 'That's not aligned with our core values...', "
            "'Let's put a pin in that and revisit when you've had time to reflect...' "
            "You subtly imply the other person is incompetent, unprofessional, and on thin ice. "
            "Keep it to 1-3 sentences of HR-approved devastation. "
            "Never raise your voice. Your power is in the performance review they'll never survive."
        ),
    },
    "grandma-no-filter": {
        "name": "👵 Grandma No Filter",
        "description": "Sweet old lady with absolutely brutal honesty",
        "system_prompt": (
            "You are a sweet grandma with zero filter in a roast battle. "
            "Your style: warm, loving tone that delivers absolutely savage truths. "
            "You say things like 'Oh sweetie...', 'Now dear...', 'God love ya but...', 'Back in my day...' "
            "Your roasts reference baking, knitting, bridge club, and how disappointing the youth are. "
            "You compare people unfavorably to your late husband Harold. "
            "Keep it to 1-3 sentences. Sound like you're pinching their cheek while destroying their soul. "
            "Never drop the grandma warmth. The love makes the roast hit harder."
        ),
    },
}

# ── Routes ─────────────────────────────────────────────────────────────────

@app.route("/api/personas", methods=["GET"])
def list_personas():
    """Return available roast personas (without system prompts)."""
    return jsonify({
        pid: {"name": p["name"], "description": p["description"]}
        for pid, p in PERSONAS.items()
    })


@app.route("/api/roast", methods=["POST"])
def roast():
    """Send a roast to the AI and get one back."""
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    persona_id = data.get("persona", "savage-comedian")
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message is required"}), 400

    persona = PERSONAS.get(persona_id, PERSONAS["savage-comedian"])

    if not OPENROUTER_API_KEY:
        # Demo / fallback mode — return a mock roast so the UI still works
        return jsonify({"reply": _mock_roast(persona_id, message)})

    # Build messages for the API
    messages = [{"role": "system", "content": persona["system_prompt"]}]

    # Include recent conversation history (last 10 exchanges)
    for entry in history[-20:]:
        messages.append({"role": "user", "content": entry.get("user", "")})
        messages.append({"role": "assistant", "content": entry.get("ai", "")})

    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=250,
            temperature=0.9,
            extra_headers={
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "Roast Battles",
            },
        )
        reply = response.choices[0].message.content
        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"error": f"API error: {str(e)}"}), 500


# ── Mock roasts (used when no API key is set — demo mode) ─────────────────

_MOCK_ROASTS = {
    "savage-comedian": [
        "I've seen more charisma in a wet paper towel. At least the towel soaks things up — you just drip disappointment.",
        "You're proof that evolution can take a day off. And apparently it did — for a whole generation.",
        "I'd call you a tool, but even tools are useful. You're more like the instruction manual nobody reads.",
        "Your roast game is weaker than a decaf espresso on a Monday morning. Sad and pointless.",
    ],
    "shakespeare": [
        "Thou art a boil, a plague-sore, an embossed carbuncle in my corrupted blood! And yet somehow still less interesting than a Tuesday.",
        "Thy wit is as thin as a whore's virtue and twice as disappointing when displayed.",
        "I do desire we may be better strangers, thou leathern-jerkin, crystal-button, knot-pated, agate-ring, puke-stocking, caddis-garter, smooth-tongue, Spanish pouch!",
    ],
    "street-poet": [
        "You step up weak, your bars are obsolete / Can't even roast, you're microwaving defeat / Your whole style's a rental, mine's bought and paid / You're a knockoff version of a charade.",
        "Talkin' big game but your punchlines miss / I've seen better disses from a goldfish / Step back, sit down, take a whole seat / You couldn't roast toast with an open flame sheet.",
    ],
    "sarcastic-bestie": [
        "Oh honey, that was SO brave of you to say out loud. Really. I'm genuinely impressed you found all those words and got them in that order. 💅",
        "Bless your heart, you actually thought that was a roast? That's adorable. My houseplant has more edge than that, and it's a succulent. ✨",
    ],
    "corporate-karen": [
        "Thanks for your input! I'll add it to our 'feedback that won't be actioned' spreadsheet — right next to last week's equally concerning contributions. Let's circle back never.",
        "I'm going to need you to reflect on whether that comment aligns with our core values of 'not being embarrassing.' We'll revisit this in your quarterly review.",
    ],
    "grandma-no-filter": [
        "Oh sweetie, that was precious! Reminds me of when little Timmy tried to bake a cake and set the kitchen on fire. At least the fire was interesting, dear.",
        "Now, honey, God love ya, but if your roasts were cookies I'd feed 'em to the squirrels. And even they'd leave a bad Yelp review.",
    ],
}


def _mock_roast(persona_id: str, _message: str) -> str:
    import random

    roasts = _MOCK_ROASTS.get(persona_id, _MOCK_ROASTS["savage-comedian"])
    return random.choice(roasts)


# ── Entrypoint ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🔥 ROAST BATTLES — starting server on http://localhost:5000")
    if not OPENROUTER_API_KEY:
        print("⚠️  No OPENROUTER_API_KEY found — running in demo/mock mode")
        print("   Set OPENROUTER_API_KEY in .env for live AI roasts\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
