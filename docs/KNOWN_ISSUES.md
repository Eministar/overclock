# Offene Probleme

* Die Daten enthalten einzelne Prozesse mit vielen Wiederholungen. P99 bei 40 Werten entspricht dem Maximum. Schwankungen der Kontrolltests, thermischer Zustand und Hintergrundlast begrenzen die Aussagekraft.
* Ein früher Start endete durch geschlossene Standardeingabe. Danach hält der Runner die Pipe offen. Ein Start lief in den Timeout, ein weiterer endete mit HTTP 429. Die Lizenzprüfung wird unverändert ausgeführt. Eine spätere vollständige Probe wurde wegen Exitcode 1 verworfen. Der Runner akzeptiert 1 jetzt nur mit vollständigen Messreihen und Abschlussmarker.
* Ältere VC-Laufzeit und Eigenbau führten zu Startabstürzen. Keine Installation im Produktivsystem. Die zugehörigen lokalen Dumps wurden nach der Diagnose entfernt. Ordner mit nur meta.json enthalten keine verwertbare Messung.
* Der Testcontroller beendet bei Zeitüberschreitung den gestarteten Prozess. Kein automatischer Wiederanlauf nach einem Rechnerabsturz. Die temporäre Serverkonfiguration ist lokal sensibel. Keine Laborkopien hochladen.
* Die SHA-Prüfung des Schedulers schützt nur den bekannten Stand. PE-Namen ersetzen keinen ABI-Test. Native Komponente und offizielles Artifact haben keinen nachgewiesenen identischen Gesamt-Commit.
* Der Scanner verarbeitet nur lesbare Quellen heuristisch und vergleicht Asset-Dateien byteweise. Keine automatische Quelltextänderung, kein Textur- oder Geometrieparser, keine SQL-Ausführung.
* Kein belastbarer Nachweis für RAM, Dauerlast, reduzierte Hitches oder Spieler-FPS.

## Ergänzungen 0.2.0-dev

Frühere Beschränkungen beziehen sich auf Version 0.1.0. In der ersten Phase-2-Matrix überlappten C, D und E im ersten Block mit Builds. Die Rohwerte sind gekennzeichnet. Die saubere Gegenreihenfolge reicht nicht für Konfidenz in das gesamte Paket. PresentMon fehlt ohne bestätigte UAC-Abfrage die ETW-Berechtigung. Eingaben aus dem Native-Prebuild werden von externen Quellen geladen, siehe reports/NativeInputs.sha256. Keine Annahme eines dauerhaft identischen Downloads.

Beim Wiederverbinden nach A stürzte der FiveM-Client vor dem Spawn im ersten E-Versuch ab. Im Clientlog stehen GTA5_b3889.exe+6144C9 und SendNetPacket. Der lokale FXServer lief weiter. Ursache und Reproduzierbarkeit sind unklar. Ein fehlgeschlagener Verbindungsversuch fließt nicht als FPS-Messung ein. Nach einem Neustart kann FiveM im Hauptmenü bleiben. Dann die lokale Adresse direkt verbinden und bei weniger als zwei Minuten Restzeit einen neuen Lauf beginnen.
