# Aktive Versuche

## Threadnamen im Lua-Eventpfad

Jeder Handler-Aufruf ermittelt Debugdaten und erstellt einen Namen für CreateThreadNow. Die Quelle und die Zeilen der Funktion ändern sich im gewöhnlichen Betrieb nicht. Der geänderte serverseitige Scheduler merkt sich den zuletzt formatierten Namen je Funktion in einer Tabelle mit schwachen Schlüsseln. Bei anderem Eventnamen wird der Eintrag ersetzt. Nur die benötigten Quelldaten werden abgefragt. Es werden weder Eventdaten noch Handlerresultate gespeichert. Threaderzeugung, Deserialisierung, Netzwerkprüfung, Reihenfolge und Yield bleiben im ursprünglichen Pfad.

Der erste Vergleich mit unveränderten DLLs ergab 57 → 38 ms Median für 10.000 lokale Events. Zusätzliche Tabellen kosten Speicher. Bei stark wechselnden Namen kann der Cache unwirksam sein. Änderungen an Debugfunktionen oder dynamische Metatabellen sind gesondert zu prüfen. Rücknahme über overclock.exe rollback bei beendetem Server.

## Native Event-Schlüssel

Der ungefilterte Pfad sucht nur ein Präfix, scannt dafür bisher aber potenziell den ganzen Namen. Eine temporäre Initialisiererliste kopiert ihn zusätzlich. Der Patch prüft die ersten zehn Bytes, besucht zuerst den Wildcard-Schlüssel und anschließend den Namen per Referenz. Bei einem Stern als Namen bleiben zwei Durchläufe erhalten. Die Annahme eines unveränderlichen Namens über den ersten Callback ist bei Reentranz weiter zu prüfen.

Im isolierten MSVC-/O2-Test mit std::hash als Verbraucher sank der Median bei 30 Bytes von 80,4 auf 21,1 ns und bei 7 Bytes von 12,4 auf 6,1 ns. Dieser Test umfasst weder TBB-Lookup noch Skriptaufruf. Der vollständige DLL-Vergleich mit gleichzeitig aktiviertem Lua-Cache erlaubt keine Zuordnung dieses Anteils. Bis zur isolierten Messung bleibt die native Variante experimentell. Rücknahme über native_toggle.py stock.

## Verworfene Konfiguration

Der alleinige Austausch der DLL mit der alten 14.34-Laufzeit führte auf beiden Eigenbauten zu SIGSEGV. Nach lokalem Austausch der vier Laufzeitdateien gegen 14.44 starteten beide Builds. Die Absturzstelle msvcp140.dll+0x13028 beweist keine bestimmte Mutex-Ursache. Kein Eingriff in System32 oder den Originalserver.

## Phase 2 · separat schaltbare Experimente

Die vollständige [Messreihe](PHASE2.md) trennt CRT, Eigenbau, Dispatch und Scheduler. Die Kandidaten H und I sind unabhängig davon. H verändert nur den Dezimalpfad für zulässige Integer-Konvertierungen. I speichert Handlernamen pro Eventtabelle mit schwachen Funktionsschlüsseln. Bei RemoveEventHandler entfällt der starke Verweis des ursprünglichen Handler-Eintrags. Die zusätzliche schwache Tabelle kann bis zur Freigabe der Registrierung weiterleben. Ein mehrfach unter unterschiedlichen Namen registrierter Handler verursacht keine gegenseitige Verdrängung mehr. Die Zahl der Tabellen sowie Metamethoden und Ereignisreihenfolgen sind vor einer Freigabe weiter zu testen. Das Labor nimmt keine automatische Optimierung von Fremdressourcen vor.
