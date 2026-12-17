# Clientvergleich im lokalen Labor

Die reguläre FiveM-Installation und GTA5.exe sind vorhanden. Keine Installation eigener Client-Plugins. Eine Testressource lädt über den Server und zeichnet GetFrameTime in Mikrosekunden auf. Dieser Wert ist keine Messung der tatsächlichen Bildschirmausgabe. PresentMon dient als gesonderte Kontrolle.

1. Alle anderen FXServer im Labor beenden. Im Projektordner PowerShell öffnen. Die Versionen der Testserver stehen in PHASE2.md.
2. Mit `python benchmarks/client_lab.py A --launch` starten. Eine erforderliche Anmeldung bei Rockstar oder Cfx.re persönlich durchführen. Wenn keine automatische Verbindung erfolgt, in FiveM F8 drücken, `connect 127.0.0.1:32148` eingeben, mit Enter bestätigen und F8 schließen. Bei Zeitüberschreitung den Test neu starten. Die generierte local.cfg enthält den Lizenzschlüssel und wird im Normalfall automatisch gelöscht.
3. Das Fenster im Vordergrund lassen, keine Eingabe während der Aufnahme. Das Szenario startet am Parkplatz in der Innenstadt mit festem Sichtfeld, Uhrzeit und Wetter. Nach 15 s Vorlauf folgen 45 s Standbild und 45 s Kamerafahrt. Anschließend überträgt der Client die Samples zum lokalen Testserver, der nach Abschluss herunterfährt. Bei Fehlern gibt es keine Freigabe der Messung.
4. Mit `python benchmarks/client_lab.py E` wiederholen, dann erneut F8 und denselben connect-Befehl verwenden. E bezeichnet das bisherige Gesamtpaket. Für C alleinigen Scheduler-Effekt relativ zu B betrachten. Grafikeinstellungen, Auflösung und Hintergrundprogramme konstant halten. Ersten Durchgang für den Cache verwerfen, Reihenfolge beim nächsten Paar umkehren.
5. Die JSON-Dateien unter reports/client-* enthalten erst nach einem erfolgreichen Durchlauf auswertbare Frames. FPS werden aus Anzahl und Gesamtzeit ermittelt. Die 1-%- und 0,1-%-Lows verwenden den Kehrwert der mittleren Dauer der langsamsten Frames. Schwellen von 50 und 250 ms sind reine Zähler.

## PresentMon

Version 2.6.1 x64 aus dem [offiziellen Release](https://github.com/GameTechDev/PresentMon/releases/tag/v2.6.1). SHA-256 im Skript. Beim normalen Start verweigert Windows die ETW-Sitzung mit Code 6. Nach dem Start des GTA-Spielprozesses in einem zweiten PowerShell-Fenster `./scripts/presentmon.ps1 -Variant A` ausführen und die Windows-Abfrage für PresentMon bestätigen. Für den anderen Lauf E angeben. Das Skript filtert auf die Spiel-PID. Start und Ende müssen beim Vergleich beider CSVs auf dieselben Szenen eingegrenzt werden. Keine automatische Änderung der Benutzergruppen.

[FiveM-Konsole](https://docs.fivem.net/docs/client-manual/console-commands/). Eine echte Fahrzeugroute, Innenräume, hohe Entity-Dichte, dedizierte VRAM-Telemetrie und die Messung der Verbindungszeit sind offen.

## Automatisierte Aufnahme

Die überarbeitete Variante verwendet den vom Client ausgewerteten Link fivem://connect/127.0.0.1:32148 und beobachtet den Start des lokalen Testservers über info.json. Beim ersten Start ist ein Wechsel des Spielbuilds möglich. Bei bereits geöffnetem FiveM nach Abschluss des ersten Labortests kann `python benchmarks/client_lab.py E --reconnect` die lokale Verbindung neu anfordern. Keinen laufenden fremden Server verlassen, solange die Sitzung benötigt wird. Die reguläre Spielverbindung wird nach Übermittlung der Daten vom Testserver beendet.

Der Server erhält die Spielproben erst nach beiden Szenen. Die Marker spawn, still, city und upload grenzen die zusätzlichen Prozessmessungen ab. client_metrics.py erfasst ungefähr alle zwei Sekunden CPU und Arbeitssatz des GTA-Prozesses. CPU kann auf mehreren logischen Kernen über 100 % steigen. NVIDIA-SMI liefert Gesamtwerte der GPU samt anderen Anwendungen. Die optische Ausgabe, Frame-Drops im Compositor, exakte App-VRAM-Werte und Netzwerkdurchsatz lassen sich daraus nicht ableiten. Die Zeit bis zum Spawn umfasst die Serveranmeldung und eventuell einen vollständigen FiveM-Neustart.

`python benchmarks/client_compare.py reports/client-A-... reports/client-E-...` erstellt die gemeinsame CSV aus zwei vollständig empfangenen Spuren. Die Frame-Anzahl und kumulierte Dauer pro Szene werden vor dem Export geprüft. Die Spielerkennung im Spiel ist eine alternative Datenquelle zur weiterhin zugriffsgeschützten ETW-Aufzeichnung.

## Integritätsprüfung

Der CSV-Export erfordert die vier Marker spawn, still, city und upload genau einmal in dieser Reihenfolge bei derselben positiven Auflösung. Er berechnet die Kennzahlen erneut aus trace.json und bricht bei Abweichungen ab. Ein Verzeichnis ohne metrics.json ist keine vollständige Aufnahme. Die Verbindungszeit ist bei Buildwechsel oder Wiederverbindung nicht vergleichbar. Die vorliegenden Erstläufe sind explorativ. Für eine belastbare Wiederholung die Caches aufwärmen und mehrere unabhängige Paare in wechselnder Reihenfolge erfassen.

Die [erste vollständige Gegenüberstellung](../website/public/data/client-results.csv) entstand mit `python benchmarks/client_compare.py reports/client-A-20261217-125715 reports/client-E-20261217-130751`. Rahmenbedingungen und Fehlversuche stehen in [PHASE2.md](PHASE2.md).
