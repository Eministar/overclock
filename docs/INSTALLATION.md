# Lokales Labor

Die öffentliche Vorschau enthält Werkzeuge und Messergebnisse. Vollständige Server, lokale Patches, Drittanbieterressourcen und private Messspuren sind ausgeschlossen. Die nachfolgenden Befehle für Serverläufe setzen das interne Labor voraus. Für die reine Website genügt die [README](../README.md).

Setze `$env:OC_SERVER_CFG` auf den absoluten Pfad einer eigenen autorisierten server.cfg oder verwende die ignorierte Datei `lab/server.cfg`. Eine lokal vorhandene lab/config-path.txt hat Vorrang vor lab/server.cfg. Nur der Pfad gehört in die Umgebungsvariable. Setze `$env:FXSERVER_ROOT` für die Ersteinrichtung auf den eigenen Serverordner.

Das vorhandene lab ist eingerichtet. Im neuen Checkout legt ./scripts/setup.ps1 -Source $env:FXSERVER_ROOT aus STR-TEST zwei Kopien von citizen, DLLs, EXE und JSON an. Keine TLS-Schlüssel oder txAdmin-Daten übernehmen. Der Rust-Builder unterstützt ausschließlich den geprüften Scheduler. Für die DLLs zusätzlich BUILD.md befolgen.

Im Projektverzeichnis bei gestoppten Servern ausführen.

```powershell
./target/release/overclock.exe status
./target/release/overclock.exe build
./native/crt.ps1
python benchmarks/native_toggle.py pair
python benchmarks/run.py BA
```

pair setzt beide selbst gebauten Komponenten ein. combined setzt die Original-DLL in A und den optimierten Build in B. Für einen vollständig originalen A-Server zuerst die Stock-Konfiguration wiederherstellen und dann mit ./native/crt.ps1 -OnlyB die vier Laufzeitdateien in B aktualisieren. Vor dem Test alle Pfade und Prüfsummen kontrollieren. Die abweichenden Laufzeitdateien sind eine zusätzliche Einflussgröße. run.py liest ausschließlich den Schlüssel aus der lokal freigegebenen server.cfg, legt je Prozess eine temporäre local.cfg an und entfernt sie im finally-Block. Nach Stromausfall vor Neustart auf Reste prüfen. Keine Labordateien veröffentlichen. Authentifizierung benötigt Internet. Bei HTTP 429 keine schnellen Neustarts. Kein automatischer Wiederholungsversuch.

## Rückkehr zum Ausgangszustand

```powershell
python benchmarks/native_toggle.py stock
./native/crt.ps1 -Restore
./target/release/overclock.exe rollback
```

Zur Wiederherstellung zuerst die selbst gebaute DLL entfernen, dann die zugehörige C++-Laufzeit zurücksetzen. Ohne zuvor eingerichtete native Module genügt der letzte Befehl. STR-TEST und txData werden durch diese Schritte nicht verändert. Das Labor enthält weder ein Spielprofil noch fremde Ressourcen.

## Neue Prüfstände

In 0.2.0-dev bleiben die alten Server A und B als unveränderte Vorlagen erhalten. Für die Matrix muss lab/A dem Original entsprechen, lab/B die vier neuen Laufzeitdateien und den bisherigen Scheduler enthalten. Neues Labor nach setup und nativen Builds mit native/crt.ps1 -OnlyB und native_toggle.py combined vorbereiten. scripts/prepare-lab.ps1 stellt die externen Testressourcen bereit. Für die neue Scripting-DLL native/scripting.ps1 gemäß BUILD.md ausführen.

Um die aktive Kopie nach einem Versuch bei gestopptem Server auf Vanilla zurückzusetzen, im Projektordner `python -c "from matrix import stage; stage('A')"` ausführen. Die Varianten werden ausschließlich im Labor über die Bibliotheksauswahl aktiviert. Beim nächsten Start prüft der Controller die benötigten Dateihashes. Nach ungeplantem Abbruch Verzeichnisse lab/matrixData, lab/rpData und lab/sceneData auf local.cfg prüfen. Keine Dateien aus lab weitergeben.
