"""Constants for the KI News integration."""

DOMAIN = "ki_news"
VERSION = "1.0.1"

DEFAULT_INTERVAL = 3600
MIN_INTERVAL = 300
MAX_INTERVAL = 86400

CONF_PROVIDER = "provider"
CONF_API_KEY = "api_key"
CONF_MODEL = "model"
CONF_INTERVAL = "interval"
CONF_FALLBACK = "fallback"

PROVIDERS = {
    "gemini": {
        "name": "Gemini (Google)",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "default_model": "gemini-2.5-flash",
    },
    "grok": {
        "name": "Grok (xAI)",
        "endpoint": "https://api.x.ai/v1/chat/completions",
        "default_model": "grok-3-fast",
    },
    "openrouter": {
        "name": "OpenRouter",
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "default_model": "meta-llama/llama-3.3-70b-instruct:free",
    },
}

INTERVAL_OPTIONS = {
    300: "5 Minuten",
    900: "15 Minuten",
    1800: "30 Minuten",
    3600: "1 Stunde",
    7200: "2 Stunden",
    14400: "4 Stunden",
    21600: "6 Stunden",
    43200: "12 Stunden",
    86400: "24 Stunden",
}

SYSTEM_PROMPT = (
    "Du bist ein professioneller Nachrichtenredakteur mit Zugang zu aktuellen Informationen.\n"
    "Erstelle eine aktuelle Nachrichtenübersicht für heute.\n"
    "Verwende KEIN Markdown. Schreibe reinen, lesbaren Text.\n"
    "Jede Nachricht ist eine eigene Zeile mit \"• \" am Anfang.\n"
    "Antworte auf Deutsch."
)
