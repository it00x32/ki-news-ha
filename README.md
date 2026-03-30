# KI News – Home Assistant Integration

LLM-basierte Nachrichtenübersicht als Custom Integration für Home Assistant.
Die Integration fragt periodisch einen LLM-Provider (Gemini, Grok oder OpenRouter) nach aktuellen Nachrichten ab und stellt diese als Sensor mit Attributen bereit.

## Features

- **Direkte LLM-Abfrage** — kein externer Server nötig, alles läuft in Home Assistant
- **3 Provider** — Gemini (Google), Grok (xAI), OpenRouter (mit Free-Modellen)
- **Fallback** — automatischer Wechsel auf anderen Provider bei Fehler
- **Konfigurierbares Intervall** — 5 Minuten bis 24 Stunden
- **Config Flow** — Setup und Änderungen komplett über die HA-UI
- **HACS-kompatibel**

## Installation

### HACS (empfohlen)

1. In HACS → **Integrationen** → Drei-Punkte-Menü → **Benutzerdefinierte Repositories**
2. Repository-URL: `https://github.com/it00x32/ki-news-ha`
3. Kategorie: **Integration**
4. Installieren und Home Assistant neustarten

### Manuell

1. `custom_components/ki_news/` in dein HA `config/custom_components/` kopieren
2. Home Assistant neustarten

## Einrichtung

1. **Einstellungen** → **Geräte & Dienste** → **Integration hinzufügen** → „KI News"
2. Provider wählen, API-Key eingeben, optional Modell und Intervall anpassen
3. Der API-Key wird beim Setup getestet (erster News-Abruf als Validierung)

## Sensor

| Feld | Beschreibung |
|------|-------------|
| **State** | Zeitstempel des letzten Abrufs (z.B. `30.03.2026, 08:30`) |
| `news` | Volltext der Nachrichten |
| `provider` | Verwendeter Provider-Name |
| `model` | Verwendetes KI-Modell |
| `status` | `ok` oder `error` |
| `error` | Fehlermeldung (nur bei Fehler) |
| `integration_version` | Installierte Version der Integration |

### Dashboard-Beispiel (Markdown-Card)

```yaml
type: markdown
title: KI News
content: |
  **{{ states('sensor.ki_news') }}** — {{ state_attr('sensor.ki_news', 'provider') }}
  {{ state_attr('sensor.ki_news', 'news') }}
```

## API-Keys

| Provider | Key beantragen |
|----------|---------------|
| Gemini | [Google AI Studio](https://aistudio.google.com/apikey) |
| Grok | [xAI Console](https://console.x.ai/) |
| OpenRouter | [OpenRouter Keys](https://openrouter.ai/keys) |

## Versionen

Siehe [CHANGELOG.md](CHANGELOG.md) für alle Änderungen.

## Lizenz

MIT
