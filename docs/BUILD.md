# Build unter Windows x64

Nur der Rust-Build und die Offline-Tests sind für den öffentlichen Quellstand vorgesehen. Die nativen Labor-Builds benötigen zusätzlich die lokalen Patches dispatch.patch und convar.patch.

Alle Befehle im RustRover-Projektverzeichnis unter PowerShell 7 ausführen. Rust 1.99.1, Python 3.14, Git, Visual Studio 2022 Build Tools 17.14 mit x64 C++ und SDK 10.0.26100.0 wurden lokal verwendet.

```powershell
python -m pip install -r benchmarks/requirements.txt
cargo build --release --locked
python -m unittest discover -s tests
```

Der Builder benötigt zur Laufzeit keine Rust-Installation. Cargo.lock bindet die Bibliotheken. Für ein neues Labor zuerst scripts/setup.ps1 ausführen. Das bereits eingerichtete lab bleibt dabei geschützt.

## Native Komponente

```powershell
./native/prepare.ps1
./native/build.ps1
./native/test.cmd
```

prepare holt den festgelegten öffentlichen Git-Stand, ausgewählte Submodule und lokale Python-Abhängigkeiten für die IDL-Header. build generiert Projektdateien neu, kompiliert citizen-resources-core mit MSBuild in Release x64 ohne und mit dispatch.patch. Im upstream-Verzeichnis keine eigenen Änderungen vornehmen. Nur bei auf Stock zurückgestellten DLLs neu bauen. Lokale Dateien lab/native/A.dll und B.dll sind Testartefakte. Die übrigen Serverkomponenten stammen aus STR-TEST. Keine vollständige FXServer.exe aus Quellen. Die ersten Builds wurden schrittweise erstellt, ein kompletter Neuaufbau auf einer zweiten Maschine steht aus.

test.cmd baut den isolierten C++-Versuch unter target. Die ursprüngliche CSV bleibt unter reports/native.csv erhalten. Bei Upstream-Wechsel Revision und Scheduler-Hash separat verifizieren, Patch prüfen, neue Referenz bilden und alle Tests wiederholen. Keine automatische Übernahme unbekannter Versionen.

## Phase 2

Nach prepare und build aus dem Hauptverzeichnis native/scripting.ps1 ausführen. Das Skript ergänzt unter anderem Submodule für curl, imgui, freetype und Native-Dokumentation, erzeugt die Native-Header und baut citizen-scripting-core.dll zweimal. Neben der bisherigen Umgebung sind Node, Python und Netzwerkzugriff für den offiziellen Native-Prebuild erforderlich. Lokale Dateinamen sind lab/native/ScriptBase.dll und ScriptFast.dll. Die rechtlich und technisch getrennten Originalmodule bleiben im Labor. Der Aufbau erfolgte schrittweise, der komplette Durchlauf auf einem frischen Rechner ist offen.

native/compiler.cmd extrahiert die Dezimalschleife aus dem gepatchten Quelltext und vergleicht MSVC /O1, /O2, /O2 mit /GL und /LTCG sowie clang-cl /O2. Die Vergleichsfunktion bildet die Konvertierung mit eigener Stringkopie nach. Absolute Nanosekunden und Beschleunigungsfaktoren lassen sich nicht auf die komplette Runtime übertragen. Je 10.010 Testwerte gegen die Referenz und Kontrolle über Checksummen. Kein PGO oder SIMD im ausgelieferten Testserver.

Für die erste Einrichtung zusätzlich scripts/prepare-lab.ps1 ausführen. MariaDB 13.0 muss unter dem in rp.py angegebenen Pfad installiert sein. Nicht den vorhandenen Systemdienst konfigurieren. Die standardmäßige lokale Testdatenbank wird pro Versuch neu erstellt.
