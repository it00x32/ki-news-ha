# Changelog

Alle relevanten Änderungen an der KI News Integration.

## [1.0.0] - 2026-03-27

### Erstveröffentlichung

- Sensor-Entity mit State (Zeitstempel) und Attributen (news, provider, model, status)
- LLM-Provider: Gemini (Google), Grok (xAI), OpenRouter
- Fallback-Logik bei Provider-Fehlern
- Config Flow mit API-Key-Validierung beim Setup
- Options Flow zum Ändern von Provider, Key, Modell, Intervall
- Konfigurierbares Aktualisierungsintervall (5 Min. – 24 Std.)
- Deutsche und englische Übersetzung
- HACS-kompatibel
