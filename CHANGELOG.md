# Changelog

Alle relevanten Änderungen an der KI News Integration.

## [1.0.1] - 2026-03-27

### Bugfix

- Intervall-Auswahl wurde nicht gespeichert: `vol.In()` mit Integer-Keys durch HA-native `SelectSelector` ersetzt
- Interval-Wert wird jetzt explizit als `int` geparst (verhindert String/Int-Typ-Probleme nach JSON-Serialisierung)
- Intervall-Feld von `Optional` auf `Required` geändert, damit es immer im Form-Submit enthalten ist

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
