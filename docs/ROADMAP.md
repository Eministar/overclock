# Nächste Freigabekriterien

1. Native Komponente isolieren. Beide Eigenbauten mit identischer CRT und unverändertem Scheduler vergleichen. Lange und kurze Namen, wechselnde Handler, Wildcard, verschachtelte Abbrüche und Remote-Events prüfen. Bei ausbleibendem Vorteil aus dem Standardprofil entfernen.
2. Pro Konfiguration mehrere unabhängige Starts in zufälligen Blöcken, Temperaturprotokoll und serverseitige Profiler-Traces erfassen. CPU-Sekunden pro erfolgreich verarbeitetem Event, Hauptthreadzeiten, GC und Hitches getrennt bewerten. Kontrollregressionen vor Freigabe aufklären.
3. Reale Standalone- und Framework-Tests mit erlaubten Ressourcen, JS und Mono inklusive Restarts, Timer, Exporten und Fehlerfällen ausführen. Für OneSync zwei reguläre Clients und Routing-Bucket-Wechsel, Ownership, Migration und State Bags prüfen. Keine künstliche Entfernung von Entities.
4. Eine isolierte MySQL/MariaDB-Kopie mit oxmysql und anonymisierten Query-Digests einsetzen. Transaktionsgrenzen und Ausführungspläne vor Index- oder Batch-Experimenten sichern. Asset-Analyse mit Decoder und visuellem Vergleich ergänzen.
5. PresentMon-Daten für denselben Client, feste Route, gleiche Grafik, Wetter und Cachezustände erfassen. Erst dann Aussagen zu FPS treffen. Dauerlast, Wiederanlauf, Versionstests, Rechteprüfung und signierte Pakete vor externer Verteilung. Dashboard erst nach stabiler Engine.

## Stand nach der zweiten Phase

Mit der Hauptmatrix liegen separate Experimente zu CRT, Rebuild, Lua und C++ vor. Erneute vollständig unbelastete Startblöcke sind nötig. Die Abnahmekriterien für H sind weitere paarweise Wiederholungen und die Kontrolle fehlender sowie negativer Werte. Für I stehen Speicherverlauf und Wiederanmeldung sehr vieler Handler aus. ESX-Tests auf weitere Job-, Inventar-, Fahrzeug- und Persistenzabläufe erweitern, gefolgt von echten synchronisierten Clients. Die bisherigen Versuche sichern keine produktive Kompatibilität.

## 0.3.0

Implementiert sind Rust-Builder, Scanner, Benchmarks, Regressionserkennung und die statische Website. Dispatch, Scheduler und Parser bleiben experimentell. Die weitere Arbeit betrifft Native Calls, Regressionsanalyse und wiederholte Clientmessungen. Geplant sind Parallelisierung, JSON, MsgPack, OneSync, Netzwerk, Streaming, Linux, Installer, Updates, Wiederanlauf und ein späteres Dashboard. Keine Terminzusagen.
