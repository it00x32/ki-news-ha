"""Async LLM provider calls for KI News."""

import logging
from datetime import datetime

import aiohttp

from .const import PROVIDERS, SYSTEM_PROMPT

_LOGGER = logging.getLogger(__name__)


def _build_user_prompt() -> str:
    now = datetime.now()
    weekdays = [
        "Montag", "Dienstag", "Mittwoch", "Donnerstag",
        "Freitag", "Samstag", "Sonntag",
    ]
    months = [
        "", "Jänner", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember",
    ]
    date_str = f"{weekdays[now.weekday()]}, {now.day}. {months[now.month]} {now.year}"
    return (
        f"Heute ist {date_str}.\n\n"
        "Erstelle eine aktuelle Nachrichtenübersicht mit zwei Abschnitten:\n\n"
        "WELTNACHRICHTEN\n"
        "Die 5-8 wichtigsten internationalen Nachrichten von heute. "
        "Kurz und prägnant, je 1-2 Sätze pro Nachricht.\n\n"
        "ÖSTERREICH\n"
        "Die 5-8 wichtigsten Nachrichten aus Österreich von heute. "
        "Kurz und prägnant, je 1-2 Sätze pro Nachricht.\n\n"
        'Gib jede Nachricht als eigene Zeile mit "• " am Anfang aus. '
        "Trenne die Abschnitte klar mit den Überschriften."
    )


async def call_provider(
    provider_id: str,
    api_key: str,
    model: str | None = None,
) -> dict:
    """Call a single LLM provider and return the result."""
    prov = PROVIDERS.get(provider_id)
    if not prov:
        raise ValueError(f"Unbekannter Provider: {provider_id}")

    if not api_key:
        raise ValueError(f"Kein API-Key für {prov['name']}")

    use_model = model or prov["default_model"]
    is_openrouter = "openrouter.ai" in prov["endpoint"]
    is_thinking = any(p in use_model.lower() for p in ("gemini-2", "o1", "deepseek-r"))

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    if is_openrouter:
        headers["HTTP-Referer"] = "https://ki-news-ha.local"
        headers["X-Title"] = "KI News HA"

    timeout = aiohttp.ClientTimeout(total=120 if (is_openrouter or is_thinking) else 60)

    payload = {
        "model": use_model,
        "max_tokens": 16384 if is_thinking else 4096,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt()},
        ],
    }

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(prov["endpoint"], headers=headers, json=payload) as resp:
            if resp.status != 200:
                body = await resp.text()
                raise ConnectionError(
                    f"{prov['name']} API {resp.status}: {body[:200]}"
                )
            data = await resp.json()

    text = ""
    choices = data.get("choices", [])
    if choices:
        text = choices[0].get("message", {}).get("content", "")
    if not text:
        raise ValueError(f"Leere Antwort von {prov['name']} (Modell: {use_model})")

    return {
        "text": text,
        "model": data.get("model", use_model),
        "provider": provider_id,
        "provider_name": prov["name"],
    }


async def call_with_fallback(
    primary_id: str,
    api_key: str,
    model: str | None = None,
    fallback_keys: dict[str, str] | None = None,
) -> dict:
    """Try primary provider, then fall back to others with keys."""
    chain = [primary_id]
    if fallback_keys:
        chain.extend(pid for pid in fallback_keys if pid != primary_id)

    errors = []
    for pid in chain:
        key = api_key if pid == primary_id else (fallback_keys or {}).get(pid, "")
        if not key:
            continue
        use_model = model if pid == primary_id else None
        try:
            _LOGGER.debug("Versuche %s…", PROVIDERS.get(pid, {}).get("name", pid))
            return await call_provider(pid, key, use_model)
        except Exception as exc:
            _LOGGER.warning("%s fehlgeschlagen: %s", pid, exc)
            errors.append(f"{pid}: {exc}")

    raise ConnectionError(
        f"Alle Provider fehlgeschlagen: {' | '.join(errors)}"
    )
