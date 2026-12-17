# Changelog

## 0.3.0 · Development preview · 17 December 2026

- Compact one-page layout with German and English browser detection, saved language preference and reduced-motion support.
- First public-facing documentation and static product site. No server binaries.
- Added a reproducible evidence export with 46 metrics and source CSVs from 0.2.0-dev.
- Separated scenarios, tools, tests, scripts and technical documentation.
- Use OC_SERVER_CFG for the local server configuration path. See [setup](docs/INSTALLATION.md).
- No new runtime performance claims in this version.

## 0.2.0-dev · 17.12.2026

* Matrix A–F mit CRT-Kontrolle, Skripttests und automatischer Hashprüfung.
* Zwei eigene Builds von citizen-scripting-core.dll, isolierter GetConvarInt-Pfad G/H und Compilervergleich.
* Rust-Option scoped für pro Event getrennte Handlernamen.
* Prozesszyklen, blockweise Auswertung, Streuung und Konfidenzintervalle.
* Lokale ESX-/MariaDB-Testumgebung, Resource-Restarts und vorbereiteter Clientlauf mit PresentMon und Spiel-Frametimes.
* Alle neuen Optimierungen sind Versuchskonfigurationen.

* Vollständige FiveM-Aufnahmen für A und E mit Prüfung der Rohdaten, zweite ESX-Serie mit 3.600 Schritten und vier zusätzliche G/H-Messpaare. Siehe [Entwicklungsbericht](docs/PHASE2.md).

## 0.1.0 · 17.12.2026

* Lokales Windows-x64-Labor auf Basis von STR-TEST mit getrennten Serverdaten.
* Rust-Builder mit SHA-256-Prüfung, Sicherung und Wiederherstellung des Lua-Schedulers.
* Native Referenz- und Patch-DLL für die CitizenFX-Ressourcenverwaltung, isolierter MSVC-Vergleich und lokale CRT-Auswahl.
* Serverseitiger Lua-Test mit Assertions, Laststufen und strukturierten Ergebnissen. Abschaltbare Prozessmessung.
* Lesende Prüfung von Lua-, JS- und C#-Dateien, direkten Manifest-Abhängigkeiten und Duplikaten bei acht Asset-Endungen.

Experimenteller Entwicklungsstand. Keine öffentliche Veröffentlichung.

