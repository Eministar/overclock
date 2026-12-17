# Native Performance und Regressionen · 0.2.0-dev

## Versuchsanordnung

[Messdaten](../website/public/data/matrix-20261217-100724/summary.csv) · Prozesse (`reports/matrix-20261217-100724/process.csv`, lokal) · Kontraste (`reports/matrix-20261217-100724/effects.csv`, lokal)

Windows x64, Ryzen 5 7600, FXServer 38435. Varianten B bis E verwenden den öffentlichen Commit fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68, MSVC 14.44 Release x64 MaxSpeed und vier identische VC-Laufzeitdateien. Der Build des offiziellen Artifacts lässt sich keinem zweifelsfrei identischen öffentlichen Commit zuordnen. Originale Serverbasis, Ressourcen und Konfiguration kommen aus lab/A und lab/B. Das Testprogramm stellt jeweils eine Variante unter lab/matrixServer bereit. Es ändert keine Bibliothek im laufenden Prozess. Die Messdateien enthalten die SHA-256-Werte der 512 Dateien. Unabhängige Messgröße ist der Prozessstart.

| ID | Ressourcen-DLL | Scheduler | VC-Runtime | Scripting-DLL |
|---|---|---|---|---|
| A | offiziell | original | 14.34 | offiziell |
| B | Eigenbau Referenz | original | 14.44 | offiziell |
| C | Eigenbau Referenz | Cache v1 | 14.44 | offiziell |
| D | Eigenbau Dispatch | original | 14.44 | offiziell |
| E | Eigenbau Dispatch | Cache v1 | 14.44 | offiziell |
| F | offiziell | original | 14.44 | offiziell |
| G | offiziell | original | 14.44 | Eigenbau Referenz |
| H | offiziell | original | 14.44 | Experiment GetConVar |
| I | Eigenbau Referenz | Cache pro Event | 14.44 | offiziell |

## Hauptserie

Zwei gegenläufige Startfolgen BCDEAF und FAEDCB, je 12 Runden, zwei davon verworfen, ohne verbundene Spieler. Jeder Prozess prüfte Rückgaben und Eventsumme. 14 Tests × 12 Runden × 12 Starts = 2.016 Blöcke. Der Build von Abhängigkeiten überlappte im ersten Durchlauf C, D und E. Die Ergebnisse sind erhalten und in analyse.py für diesen Ordner von den Kontrasten ausgeschlossen. Im ersten E-Start trat eine Hitch-Warnung auf. Nachfolgend stehen ausschließlich Mediane des zweiten Durchgangs in ms. Einzelne Messungen sind auf Millisekunden gerundet.

| Variante | 10k Events | 5k wechselnd | 150k GetConvarInt, fehlend | Lua-Tabellen | Mix | CPU s ungefähr | RSS Spitze MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 55 | 27,5 | 46,5 | 18,5 | 28,5 | 4,80 | 72,48 |
| B | 55,5 | 26,5 | 47 | 20,5 | 27,5 | 4,77 | 72,66 |
| C | 43 | 28 | 44 | 18 | 23,5 | 4,25 | 72,64 |
| D | 52 | 26 | 44 | 19 | 26 | 4,48 | 72,47 |
| E | 42 | 26 | 45,5 | 19,5 | 23 | 4,48 | 72,70 |
| F | 55,5 | 27 | 45,5 | 38 | 29 | 4,72 | 75,47 |

CPU-Sekunden sind aus 250-ms-Samples des Hauptprozesses integriert, ohne das erste und letzte Teilintervall. Die kurzen Läufe schließen Initialisierung ein. Keine belastbare CPU- oder RAM-Reduktion. Der Mix enthält pro Durchlauf 4.000 Native Calls mit dynamischem Standardwert, MsgPack-Rundläufe, lokale Events und 400 JSON-Rundläufe. Er bildet keine Netzwerkspieler ab.

## Interpretation

Der Scheduler senkte in dieser Serie die Zeit gegenüber B um 22,5 %, der native Dispatch allein um 6,3 %. Der kombinierte Effekt ist nicht additiv. Bei wechselnden Namen desselben Handlers kostet C dagegen 5,7 % mehr als B. Die v1-Tabelle ersetzt bei jedem Namenswechsel genau einen Eintrag. Der experimentelle Rust-Befehl scoped erzeugt eine schwache Tabelle je Eventregistrierung. Dadurch steigt der Speicherbedarf bei sehr vielen unterschiedlichen Namen. Keine automatische Umstellung im Server.

Der alte Kontrolltest verwendet eine fehlende ConVar. Dort endet die Ausführung vor der Wertkonvertierung. Ein schnellerer Parser kann diese Messung nicht verbessern. E war dort im zweiten Durchgang 1 ms schneller als A. Die Lua-Tabellen lagen bei E 1 ms über A. F streute zwischen 17 und 38 ms bereits ohne OVERCLOCK-Änderungen. Diese Differenz beweist weder einen CRT-Effekt noch eine GC-Ursache. Lua-Heap-Differenzen enthalten Allokationen und Freigaben zusammen. Auch die zeitweise Verschlechterung von 29,4 % aus 0.1.0 ist keiner einzelnen Änderung zuverlässig zugeordnet.

## Statistik

analyse.py wertet die zehn bzw. 18 verwerteten Runden je Test als Verteilung innerhalb eines Prozesses aus. Über Startblöcke werden paarweise relative Änderungen gebildet. Bei mindestens zwei Paaren gibt es ein zweiseitiges 95-%-Student-t-Intervall für den Mittelwert dieser Änderungen. Mit weniger als drei unabhängigen Paaren lautet das Ergebnis immer insufficient. Die Prüfungen sind explorativ, ohne Korrektur für Mehrfachvergleiche. Der Schalter --gate meldet erkannte Verschlechterungen mit Exitcode 2. Fehlende Evidenz ist keine Freigabe. Prüfstände mit anderen Probe-Hashes nicht zusammenlegen.

## Wiederholung

```powershell
cargo build --release --locked
./target/release/overclock.exe scoped
./scripts/prepare-lab.ps1
python benchmarks/matrix.py --orders BCDEAF,FAEDCB --rounds 12
python benchmarks/matrix.py --orders GH,HG --rounds 20 --monitor cross --spacing 60
python benchmarks/analyse.py reports/matrix-20261217-100724
python -m unittest discover -s tests
```

Neue Ordner mit passendem Zeitstempel an analyse.py übergeben. Die alten Kompilierüberschneidungen sind nur für den genannten historischen Ordner markiert. Jeder neue Versuch benötigt eine freie Maschine. Keine gleichzeitigen Läufe. Abbruch bei Lizenzfehlern. Für Wiedereinrichtung zuerst BUILD.md lesen. Nur Varianten mit gleicher Scripting-DLL und gleicher CRT erlauben direkte Aussagen über den Dispatch-Patch. Kein öffentliches Release.

## Neue native Komponente

Messblöcke (`reports/matrix-20261217-102025/summary.csv`, lokal) · CPU und RAM (`reports/matrix-20261217-102025/process.csv`, lokal) · Effekte (`reports/matrix-20261217-102025/effects.csv`, lokal) · Quelländerung (`native/convar.patch`, lokal)

Geändert wurde die Umwandlung von 1–9 reinen Dezimalstellen in GetConVar<int>. Zuvor durchlief jeder Wert LowerString und std::stoi. Das neue Verfahren arbeitet ohne Konvertierung in Kleinbuchstaben, wenn der Inhalt ausschließlich aus ASCII-Ziffern besteht. Andere Eingaben verwenden unverändert den alten Pfad. Kein Cache für Berechtigungen oder Werte. 12 Rückgabeprüfungen im Server pro Start sowie 10.010 externe Vergleichsfälle pro Compilerkonfiguration. Änderung unabhängig vom Dispatch-Patch und vom Scheduler.

Zwei gegenläufige Startpaare mit je 20 Runden, zwei davon verworfen. Jeweils 130.000 Aufrufe, Median in ms.

| Argument oder Rückgabe | G → H mit Sampling | G → H ohne Sampling |
|---|---:|---:|
| 00000123 | 57,5 → 44 | 53 → 44 |
| 0 | 54 → 46 | 48,5 → 46 |
| fehlend | 41 → 41 | 38 → 40,5 |
| gemischte Schreibweise true | 54,5 → 50 | 51 → 51 |
| −7 | 52 → 49 | 46,5 → 48 |
| Zeichenkette | 55 → 51 | 51 → 51 |
| Float | 54,5 → 51 | 50 → 51 |
| GetGameTimer | 15 → 14 | 14 → 15 |

Die gemessenen relativen Unterschiede für 00000123 betragen −23,5 und −17,0 %. Das 95-%-Intervall über zwei Startpaare reicht von −61,5 bis +21,0 %. Der Effekt ist damit vorläufig. Der Fall fehlender Variablen umgeht die neue Konvertierung und war im zweiten Lauf um 2,5 ms langsamer. H bleibt experimentell. Mit Sampling fielen 31,49 bzw. 27,48 Milliarden Prozesszyklen an, ohne Sampling 28,04 bzw. 27,55 Milliarden. Weder ein konstanter Monitoringaufwand noch eine allgemeine Einsparung sind ableitbar. Die Reihenfolge wechselte zugleich. Die Spitzenwerte des abgetasteten Arbeitssatzes lagen bei 71,79 und 71,83 MiB. Keine Hitch-Warnung bei diesen vier Starts.

Die isolierte Konvertierung (ns, jeweils Referenz → Kandidat) ergab MSVC /O1 35,53 → 5,40, /O2 34,62 → 4,78, /GL plus LTCG 35,48 → 4,88 und clang-cl /O2 30,96 → 4,75. Die Referenz des Mikrotests enthält eine Stringkopie. Der Mikrotest umfasst weder die Konsole noch Lua. Der Compiler allein erklärt die Änderung im Server nicht, denn G und H wurden gleich gebaut. Rohdaten (`reports/compiler/`, lokal).

## Eventregistrierungen mit wechselnden Namen

Bei einem zusätzlichen Lauf mit Variante I (`reports/matrix-20261217-102543/summary.csv`, lokal) lagen die Mediane bei 38 ms für 10.000 kurze Events, 40,5 ms für lange Namen und 20 ms für 5.000 alternierende Handleraufrufe. C erreichte in der sauberen Hauptserie 43, 42,5 und 28 ms. Die beiden Varianten verwenden dieselbe Referenz-DLL und denselben Workload, liefen aber in verschiedenen Zeitfenstern. I belegte im Peak 75,05 MiB, C 72,64 MiB. Ein einzelner Start klärt nicht, wie viel zusätzlicher Speicher die getrennten Tabellen dauerhaft beanspruchen. Der Kandidat bleibt abschaltbar und ist nicht Teil von E.

## ESX und MariaDB

[Prozesswerte](../website/public/data/rp-20261217-102422/process.csv) · [Latenzen](../website/public/data/rp-20261217-102422/latency.csv)

ESX Legacy 1.16.3, esx_lib, require, ox_lib, oxmysql und MariaDB 13.0 liefen auf demselben Rechner. Pro Versuch wurde eine neue Datenbank aus demselben Schema geladen. Die Tests verifizierten eine gefüllte ESX-Jobtabelle, simulierten 128 Datensätze mit Inventar, Fahrzeugkennzeichen und Job und führten 240 Transaktionen plus Prüfabfragen aus. Die Datenbankänderungen pro Transaktion gleichen sich aus. Der Endbestand betrug jeweils 12.800. Die Datensätze repräsentieren weder Spieler noch Netzwerk-Entities. Das Skript verarbeitet normalerweise 512 lokale Events je Schritt und alle 20 Schritte 3.072, jeweils inklusive Native und Serialisierung. 1.200 Schritte, davon 20 für die Intervallauswertung verworfen. Ein Start je Variante, zuerst A und dann E. E enthält den bisherigen Scheduler und Dispatch-Patch, keine neue Zahlenkonvertierung.

| Messwert | A | E |
|---|---:|---:|
| Prozessdauer s | 68,42 | 68,53 |
| Abgetastete CPU-Sekunden FXServer | 8,42 | 7,47 |
| Prozesszyklen Mrd. | 32,81 | 28,98 |
| Meistbeschäftigter Thread s | 7,73 | 6,86 |
| Maximaler Arbeitssatz MiB | 161,38 | 160,77 |
| Reguläre Arbeit Mittel ms | 4,03 | 3,37 |
| Spitzenlast P50 / P95 / P99 ms | 21 / 26 / 32 | 18 / 19 / 34 |
| Fortsetzungsintervall P50 / P95 / P99 ms | 50 / 51 / 51 | 50 / 51 / 52 |
| DB-Roundtrip P50 / P95 / P99 ms | 9 / 12 / 14 | 9 / 12 / 14 |
| Hitches | 0 | 0 |

Rund 11,3 % weniger abgetastete CPU-Zeit im FXServer bei dieser einen Paarung. Der Datenbankprozess ist darin nicht enthalten. Die P99-Werte für Spitzenlast und Skriptintervalle sind bei E schlechter. Weder ein RAM-Vorteil noch eine allgemeine Tick-Verbesserung ist belegt. Wait(0) enthält Leerlauf. Bei 59 Lastspitzen ist P99 der höchste Wert. Die Start- und Neustarttests verwendeten jeweils fünf Messungen mit 1, 12 und 64 Lua-Dateien, je acht Eventregistrierungen und gemeinsamer esx_lib-Abhängigkeit. Die Neustartmediane betrugen 3/4/8 ms bei A und 3/5/8 ms bei E.

## FiveM-Client im lokalen Labor

[CSV mit Prozess- und GPU-Daten](../website/public/data/client-results.csv) · A (`reports/client-A-20261217-125715/metrics.json`, lokal) · E (`reports/client-E-20261217-130751/metrics.json`, lokal) · [Ablauf](CLIENT.md)

Ryzen 5 7600, RTX 3060, 1920 × 1080, FiveM b3889 Beta mit vorhandener Benutzerkonfiguration. Das Menü meldete acht Mod-Packs. Je ein echter Client auf demselben Rechner wie FXServer. Kein paralleler ESX-Lastgenerator. Je 15 s Vorlauf und zweimal 45 s Aufnahme bei klarem Wetter und festem Kamerawinkel je Szene. Die zweite Kamera bewegt sich über die Innenstadt. Der Server bestätigt vier aufeinanderfolgende Marker und den Empfang aller Blöcke.

| Szene | Frames | FPS | 1 % Low | 0,1 % Low | P50 / P95 / P99 in ms | über 50 ms |
|---|---:|---:|---:|---:|---:|---:|
| A fest | 4.282 | 95,14 | 43,98 | 19,46 | 10,361 / 13,482 / 15,822 | 2 |
| E fest | 4.914 | 109,19 | 68,72 | 35,15 | 9,125 / 11,243 / 12,331 | 1 |
| A Fahrt | 5.313 | 118,05 | 61,84 | 49,34 | 8,204 / 11,774 / 14,083 | 0 |
| E Fahrt | 5.790 | 128,65 | 77,31 | 66,79 | 7,689 / 10,569 / 11,875 | 0 |

Kein Frame über 250 ms. Die mittlere Gesamtauslastung der GPU lag bei 92,9 bis 97,1 %. GetFrameTime erfasst die Spielzeit pro Frame. Eine ETW-Gegenmessung mit PresentMon scheiterte an fehlenden Rechten. Verbindungszeiten sind nicht vergleichbar. A erforderte einen Buildwechsel, der erste Verbindungsversuch mit E endete vor dem Spawn mit einem Clientabsturz. Die Wiederholung nach Neustart gelang. Auch ein früher A-Versuch ohne Client lieferte keine Daten. Die höhere Bildrate in E kann durch Cachezustand, Hintergrundlast oder Änderungen beim Clientstart beeinflusst sein. Ein Paar ohne umgekehrte Reihenfolge erlaubt keine Zuschreibung zum Server. E enthält weder den neuen Parser H noch die getrennten Tabellen I.

## Zweite ESX-Serie mit umgekehrter Reihenfolge

[Prozesse](../website/public/data/rp-20261217-125354/process.csv) · [Latenzen](../website/public/data/rp-20261217-125354/latency.csv)

3.600 Schritte und 720 Transaktionen je Variante. Nach den 20 Vorlaufschritten blieben 3.401 reguläre Schritte und 179 Spitzen. E lief zuerst. Zwischen E und A fanden die Clientversuche statt. Das offene FiveM-Menü und unterschiedliche Hintergrundlast können den Vergleich beeinflussen. Wiederholung mit `python benchmarks/rp.py EA 3600` und anschließend `python benchmarks/rpstats.py reports/rp-20261217-125354` mit dem jeweils neuen Ordnernamen.

| Messwert | A | E |
|---|---:|---:|
| Dauer s | 189,57 | 189,62 |
| FXServer CPU-Sekunden | 29,03 | 22,64 |
| Prozesszyklen Mrd. | 110,41 | 87,43 |
| Meistbeschäftigter Thread s | 26,47 | 20,73 |
| Maximaler Arbeitssatz MiB | 171,25 | 167,51 |
| Reguläre Arbeit Mittel ms | 5,16 | 3,90 |
| Spitzenlast P50 / P95 / P99 ms | 26 / 30 / 52 | 19 / 25 / 28 |
| Fortsetzungsintervall P50 / P95 / P99 ms | 50 / 51 / 52 | 50 / 51 / 52 |
| DB-Roundtrip P50 / P95 / P99 ms | 10 / 12 / 14 | 9 / 13 / 16 |
| Neustartmedian 1 / 12 / 64 Skripte ms | 4 / 4 / 10 | 3 / 4 / 9 |
| Hitches | 0 | 0 |

Die abgetastete Prozess-CPU-Zeit sank in dieser Paarung um 22,0 %. Beide Serien zeigen geringere CPU-Zeit und kürzere reguläre Arbeit bei E. Die Höhe des Effekts schwankt deutlich. Bei den DB-Antworten verschlechterten sich P95 und P99 um 1 bzw. 2 ms. Der Spitzenlast-P99 änderte zwischen den beiden Serien die Richtung. Die Läufe erlauben keine Aussage über stundenlangen Betrieb, echte Server-Tickzeiten oder OneSync-Skalierung.

## Bestätigung des nativen Zahlenpfads

[Einzelmessungen](../website/public/data/matrix-20261217-131335/summary.csv) · Paarweise Effekte (`reports/matrix-20261217-131335/effects.csv`, lokal) · Prozesse (`reports/matrix-20261217-131335/process.csv`, lokal)

`python benchmarks/matrix.py --orders GH,HG,HG,GH --rounds 20 --spacing 60` und `python benchmarks/analyse.py --gate reports/matrix-20261217-131335`. Alle acht Starts erfolgreich mit Prozessmessung. Vier unabhängige Paare mit je 18 ausgewerteten Runden nach zwei Aufwärmrunden. Keine Zusammenlegung mit der früheren Serie. Pro Block 130.000 Aufrufe einschließlich Lua-Schleife und Rückgabekontrolle.

| Messpaar | G Referenz Median ms für 00000123 | H optimiert Median ms |
|---|---:|---:|
| 1 | 62,5 | 48,5 |
| 2 | 61,0 | 49,5 |
| 3 | 62,0 | 48,0 |
| 4 | 60,0 | 49,0 |

Mittlere relative Zeitänderung für 00000123 −20,54 % mit 95-%-Intervall von −24,14 bis −16,94 %. Für die einzelne Ziffer 0 waren es −9,86 % mit Intervall von −12,38 bis −7,34 %. Die sechs übrigen Kontrollen bleiben statistisch unklar. Dazu zählen fehlende Werte mit +2,34 % (−5,58 bis +10,26 %) und der Timer mit +6,33 % (−7,08 bis +19,73 %). Der Regressionstest meldete keine gesicherte Verschlechterung. Kleine Stichprobe und mehrere parallele Vergleiche begrenzen die Aussage.

## Stand und Freigabe

Der neue C++-Pfad zeigt einen reproduzierbaren Vorteil für zwei getestete Eingaben. H bleibt getrennt von E. Die alte Lua-Regression ist nicht abschließend erklärt. Vor einer Auslieferung fehlen insbesondere gemeinsame Kompatibilitätstests der Kandidaten, längere Dauerläufe, echte Mehrspielerlast mit OneSync, präzise Tickprofile und wiederholte Clientläufe. Keine Änderungen an Netzwerk, Threading oder Serialisierung und kein vollständiger eigener FXServer-Build. Acht automatisierte Tests, Rust-Formatprüfung, Clippy und Release-Build erfolgreich. Die temporäre Serverkopie wurde auf A zurückgesetzt. STR-TEST blieb unverändert.
