# Kompatibilität

Geprüft wurde Windows 11 x64, Ryzen 5 7600, lokaler FXServer 1.0.0.38435, serverseitige Lua-Probe. Das Modul lädt mit MSVC 14.44 im Labor. Der Vergleich der 121 PE-Exporte und DLL-Namen genügte allein nicht zur Erkennung des Laufzeitkonflikts. Keine Zusicherung für andere Builds.

Tests umfassen lokale Datenübergabe, mehrere Namen für dieselbe Funktion, verschachtelten Aufruf, entfernten Handler, Yield und Wiederaufnahme. Keine Tests mit Spielern, Remote-Events, Escrow, Frameworks, Voice, Datenbank oder txAdmin. Keine Modifikation und keine Installation auf dem Client. Linux und RedM offen.

## Phase 2

Die sechs Konfigurationen A bis F starteten erfolgreich mit 38435. G und H laden lokal gebaute Scripting-Komponenten. Ein erfolgreicher Start belegt lediglich die geprüften Pfade. Kein Test mit QBCore, Qbox, vRP oder Escrow-Ressourcen. Der integrierte Standort- und Kameratest benötigt eine normale FiveM-Anmeldung. Details in CLIENT.md.
