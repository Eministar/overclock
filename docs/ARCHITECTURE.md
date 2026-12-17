# Architektur

Rust erzeugt den serverseitigen Lua-Scheduler aus der geprüften Originaldatei. B besitzt einen eigenen Cache pro Lua-Umgebung. Der Builder ist im Spielbetrieb beendet. Der C++-Patch kompiliert in citizen-resources-core.dll und liegt vor dem eigentlichen Handler-Aufruf. Beide Änderungen sind unabhängig schaltbar. Die native Variante benötigt die passende Microsoft-Laufzeit. Die offizielle EXE und die übrigen CitizenFX-Module bleiben erhalten.

run.py startet nur jeweils einen Prozess mit eigenen Datenverzeichnissen, Loopback-Port 32148, OneSync-Anforderung und einer server_only-Ressource. Sie prüft Handler und führt Messungen aus. Der Controller liest über eine Pipe, prüft Marker und misst alle 250 ms den Hauptprozess und kumulierte Threadzeiten. Rohdaten gehen in Zeitstempelordner. Es gibt keine automatische Veröffentlichung oder produktive Überwachung.

inspect_resources.py arbeitet offline. Dateiendungen bestimmen die Auswahl. Regex-Hinweise und Hashgleichheit rechtfertigen keine automatischen Änderungen. Datenbank und Streaming-Assets werden nicht umgeschrieben. Ein laufzeitabhängiges Umschalten wäre vor umfassenden Regressionstests verfrüht.

## Phase 2

matrix.py komponiert aus den Referenzdateien pro Lauf eine eigene Installation. A und B in lab bleiben unverändert. Die Variantenbuchstaben in PHASE2.md stehen für Testkonfigurationen, nicht für Verzeichnisnamen. Eine Änderung von Laufzeit, Scheduler oder DLL wird nur zwischen Prozessen durchgeführt. Originaldateien bleiben in lab/A, lab/B und lab/native. Die Testdaten liegen in getrennten Verzeichnissen für synthetische Last, Roleplay und Client.

G und H führen einen isolierten Vergleich der Scripting-DLL durch. Beide enthalten dieselben upstream-Handler und identische Bindings. Der einzige Quellunterschied ist native/convar.patch. Variante I ist ein separater Scheduler-Kandidat. Die parallele Ausführung von Lua-Ressourcen ist nicht freigeschaltet. Eine Matrix setzt einen einzigen Testcontroller voraus. Keine parallelen Controller starten.

Der Produktionspfad enthält keine Python-Prozesse. Während der Tests erfasst der Controller je nach Flag RSS, Threadzeiten, CPU-Prozent und für neuere Messungen Prozesszyklen. SHA-256 und PE-Exports werden außerhalb der Zeitmessung geprüft. Der Datenbanktest erstellt ein temporäres Verzeichnis, startet die isolierte Instanz ohne Systemkonfiguration, importiert ein frisches Schema und beendet sie über SQL SHUTDOWN.
