# Website und Datenpflege

Die statische Einzelseite mit sechs Abschnitten verwendet Vite, TypeScript, lokales CSS und zwei lokal ausgelieferte variable Schriften. Die Navigation und die Übersicht entstehen beim Build. Die Diagramme verwenden HTML und SVG. Die Site benötigt keine Datenbank, Telemetrie, CDN oder API.

Im Projektstamm mit Node 24 oder neuer und npm zuerst `npm ci --prefix website` ausführen. Für lokale Änderungen `npm run dev --prefix website` nutzen. Für die Produktionsprüfung `npm run lint --prefix website` und `npm run build --prefix website` ausführen. Der fertige Ordner heißt website/dist. Mit `npm run preview --prefix website -- --host 127.0.0.1 --port 4173 --strictPort` lokal prüfen. In einem zweiten Terminal aus website mit `node check.mjs` die Navigation und Balken in Edge prüfen. Dazu muss target im Projektstamm existieren.

## Messdaten

Die öffentliche Momentaufnahme unter website/public/data enthält ausgewählte CSV-Dateien und results.json. Der lokale Export `python benchmarks/export.py` setzt die Originalordner unter reports voraus. Er regeneriert auch die SVG-Grafik. Der Build benötigt diese privaten Ordner nicht. Bei einer neuen Serie zuerst Version, Datum, Hardware, Varianten, Quellen, Einheiten, Reihenfolge und Grenzen in benchmarks/export.py überprüfen. Nur geprüfte CSV-Dateien ohne Kennungen übernehmen. Anschließend die Zuordnung der Deep Links in website/vite.config.js und die Referenzwerte in tests/test_release.py prüfen. Die Release-Tests mit `python -m unittest discover -s tests` wiederholen.

Die relative Änderung ist der Mittelwert der pro Paar berechneten Änderungen. Ein Referenzwert von null ergibt keine Prozentangabe. Vier G/H-Paare erlauben ein exploratives t-Intervall. Einzelpaare zeigen Beobachtungen. Die Website wählt die erste unterstützte Sprache der Browserliste (Deutsch oder Englisch, sonst Englisch). Die manuelle Auswahl bleibt lokal gespeichert. Auto folgt wieder dem Browser. Die technischen Laborberichte bleiben deutsch.
