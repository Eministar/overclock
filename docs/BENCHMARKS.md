# Messprotokoll · 17.12.2026

Windows 11 x64, Ryzen 5 7600, 31,1 GiB nutzbarer RAM, FXServer 1.0.0.38435, OVERCLOCK 0.1.0. Gleicher Rechner, sequenzieller Start, keine Spieler, keine Datenbank, OneSync per Startargument angefordert. A stimmt bei allen 512 geprüften Dateien mit STR-TEST überein. B unterscheidet sich bei Scheduler, citizen-resources-core.dll und vier Microsoft-Laufzeitdateien. Dies ist ein Paketvergleich. Kein Nachweis eines isolierten C++-Effekts.

## Zwei direkte Vergleiche

Pro Prozess eine Aufwärmrunde, danach sieben Messungen mit GetGameTimer. Median der Blockzeit in ms. A dann B mit Prozessmessung (`reports/20261217-095404/index.html`, lokal) und B dann A ohne Prozessmessung (`reports/20261217-095715/index.html`, lokal). Reihenfolge und Sampling wechselten gemeinsam. Die Auswirkung des Samplings lässt sich daraus nicht isolieren.

| Szenario | A → B mit | A → B ohne |
|---|---:|---:|
| 10.000 lokale Events mit Zahl und Tabelle | 49 → 39 | 49 → 39 |
| 150.000 GetConvarInt | 43 → 46 | 42 → 43 |
| 20.000 MsgPack-Rundläufe | 10 → 10 | 10 → 10 |
| 300.000 Lua-Tabellen mit Prüfung | 17 → 22 | 18 → 18 |

Die Eventzeit sank in beiden Vergleichen um 20,4 %. Der Lua-Kontrolltest verschlechterte sich einmal um 29,4 %. Die Native-Kontrolle war beide Male langsamer. Der erste Lauf maß einen Spitzenwert des abgetasteten Arbeitssatzes von 68,37 gegen 68,27 MiB, zu wenig Differenz für eine belastbare Einsparung. Keine nachgewiesene Hitch-Reduktion.

## Simulierte Last

Je 0, 32, 64, 128 und 256 Einheiten werden pro Skriptfortsetzung 32 gleichartige lokale Events je Einheit ausgelöst. Die Einheiten sind keine Spieler. Pro Stufe 40 Werte nach einem verworfenen Durchlauf. Intervall zwischen Fortsetzungen einschließlich Wait(0) und reine Arbeitszeit getrennt. Nächster Rang aufgerundet, P99 entspricht hier dem Maximum.

| 8.192 Events pro Durchlauf | A → B mit | A → B ohne |
|---|---:|---:|
| Arbeit P50 | 58 → 34 | 44 → 34 |
| Arbeit P95 | 68 → 43 | 47 → 43 |
| Arbeit P99 | 79 → 45 | 49 → 51 |
| Intervall P95 | 69 → 52 | 51 → 51 |

Die Medianverbesserung bei Arbeitszeit wiederholt sich. Die Intervallverbesserung wiederholt sich nicht. Auch die maximale Arbeitszeit verschlechterte sich im zweiten Vergleich. Keine Verallgemeinerung auf Tickzeit, Netzwerk, Stabilität oder FPS.

## Frühere Versuche

Original-DLL und Scheduler-Änderung (`reports/20261217-094253/index.html`, lokal) und beide selbst gebauten DLLs mit gleicher CRT, B mit Scheduler-Änderung (`reports/20261217-095130/index.html`, lokal) verwendeten reports/initial.lua ohne Laststufen. Nativer Teilversuch (`reports/native.csv`, lokal) mit 250.000 Durchläufen je Block und acht Blöcken je Variante. Fehler und ausgelassene Läufe siehe KNOWN_ISSUES.md.

Die JSON-Dateien enthalten Messblöcke und, soweit aktiviert, Prozesssamples. CPU-Prozent sind auf einen logischen Kern bezogen und der erste Wert ist unbrauchbar. Threadzeiten sind kumulativ in Sekunden. Heap-Differenzen enthalten GC-Effekte. Die Dauer umfasst Start, Skript und Stopp. Das Timing ist auf Millisekunden gerundet. Keine unabhängige Replikation des FiveCore-Benchmarks.

## Nachtrag für 0.2.0-dev

Der [Entwicklungsbericht](PHASE2.md) verwendet neue Variantenbezeichnungen. Das bisherige Paket heißt jetzt E. Vier neue G/H-Paare (`reports/matrix-20261217-131335/effects.csv`, lokal) zeigen 20,54 % kürzere Blockzeit für GetConvarInt mit 00000123. Die [ESX-Serie](../website/public/data/rp-20261217-125354/process.csv) und [Clientmessung](../website/public/data/client-results.csv) vergleichen A und E ohne diesen Parser.
