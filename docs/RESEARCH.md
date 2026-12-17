# OVERCLOCK™ — Recherche vom 17.12.2026

## Herstellerangaben

[FiveCore](https://fivecore.net/) beschreibt einen Austausch von Windows-x64-Bibliotheken bei beibehaltenen Ressourcen und Einstellungen. Rückkehr durch Wiederherstellen der Originaldateien vor dem nächsten Start. Genannt werden AVX2, AES-NI, rechnergebundene Lizenzen, Lua-Worker, konfigurierbare schnelle Events, Serialisierung, Voice-Routing und Kompatibilität mit Escrow und OneSync. Es gab keinen Zugang zu Kundenbuilds. Preise aus Seitentext und strukturierten Daten widersprechen sich. Daher keine Kalkulation auf dieser Grundlage.

Build 38781, Windows 10, Ryzen 9 7950X3D, sieben Versuche ohne Spieler, schnelle Events für alle Lua-Ressourcen. Veröffentlichte Zeiten in ms, jeweils Stock → FiveCore.

| Vorgang | Herstellerwerte |
|---|---:|
| Lua gesamt | 579,2 → 237,1 |
| 24 Restarts | 185,4 → 138,4 |
| 24 Lua-Ressourcen laden | 121,0 → 95,6 |
| Native Wrapper | 39,2 → 31,5 |
| 150.000 GetConvarInt | 149,2 → 74,3 |
| JSON dekodieren | 137,7 → 58,8 |
| MsgPack packen | 28,7 → 8,0 |

Für 10.000 Lua-Events nennt der Anbieter rund 3,8-fachen Durchsatz. Für 3.072 synthetische Modelle in 48 Ressourcen (1,5 GiB) nennt er 6,000 → 2,772 s kalt, 2,101 → 1,461 s warm und 2,200 → 1,653 s nach einer Änderung. Drei Startpaare bzw. sieben warme Paare. Weder exakte Payloads noch der vollständige Harness liegen uns vor. Absolute Werte sind mit unserem Aufbau nicht vergleichbar. Keine unabhängige Bestätigung, keine Aussage über FPS. Keine proprietären Dateien verwendet.

## Bestätigte Befunde im öffentlichen Code

[Revision fc00247](https://github.com/citizenfx/fivem/tree/fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68) liegt unter upstream. Pfade relativ zu code/components, sofern nicht anders angegeben.

* citizen-server-impl/src/GameServer.cpp trennt Warnungen für svMain, svNetwork und svSync. OnTick und Netzwerkzeiten getrennt erfassen. Ein Wait(0)-Intervall enthält Wartezeit und taugt nicht als reine Ausführungszeit.
* citizen-scripting-core/src/ResourceScriptingComponent.cpp durchläuft registrierte Tick-Runtimes. citizen-scripting-lua/src/LuaScriptRuntime.cpp verwaltet Registry-Referenzen und plant Bookmarks nach Yield. Parallelisierung braucht Nachweise zu Reihenfolge, Laufzeitbesitz und verschachtelten Aufrufen.
* [scheduler.lua](https://github.com/citizenfx/fivem/blob/fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68/data/shared/citizen/scripting/lua/scheduler.lua) deserialisiert vor der Handlerprüfung auch für Referenzverwaltung. Der Netzwerkcheck und die Restaurierung von source sind semantisch relevant. debug.getinfo und Formatierung im Handlerpfad waren unser erster Eingriff. Vergleich mit STR-TEST per SHA-256 identisch vor dem Patch.
* [ResourceEventComponent.cpp](https://github.com/citizenfx/fivem/blob/fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68/code/components/citizen-resources-core/src/ResourceEventComponent.cpp) verarbeitet zunächst globale Handler und nutzt einen threadlokalen Abbruchstack. Im ungefilterten Pfad werden zwei Schlüssel einschließlich einer Kopie des Eventnamens erzeugt. Das Präfix wurde per Teilstringsuche geprüft. Siehe OPTIMIZATIONS.md.
* citizen-scripting-node/src/NodeScriptRuntime.cpp nutzt uv_run mit UV_RUN_NOWAIT. MonoComponentHost und Mono-v2 getrennt profilieren. Aussagen über JS- oder C#-GC sind offen.
* citizen-server-impl/src/state/ServerGameState.cpp filtert anhand von Routing Buckets. citizen-resources-core/src/StateBagComponent.cpp unterdrückt bereits unveränderte Werte unter einem Mutex. Caching vor den Change-Handlern könnte Semantik ändern. [OneSync](https://docs.fivem.net/docs/scripting-reference/onesync/) und [State Bags](https://docs.fivem.net/docs/scripting-manual/networking/state-bags/) beschreiben die Außenwirkung. Keine Änderung an Ownership, Routing, Replikation oder Entity-Dichte.
* citizen-server-impl/src/ResourceStreamComponent.cpp liest bereits resource.sfl aus dem Cache. Vor neuen Indizes I/O und Invalidierung bei Änderung einer einzelnen Datei messen.

## Hypothesen und Grenzen

Weniger temporäre Tabellen könnten GC-Spitzen verringern. Die Messdaten belegen bisher nur Blockzeiten. Worker, schnellere Codecs und Dateihashes sind mögliche Ansätze, ihre Umsetzung bei FiveCore ist unbekannt. Die [Windows-CI](https://github.com/citizenfx/fivem/blob/fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68/code/tools/ci/build_server_windows.ps1) sieht private Eingaben vor. Öffentliche Einzelkomponenten lassen sich bauen. Ein vollständiger offizieller Release ist damit nicht reproduziert.

Weitere Quellen sind das [Windows-Archiv](https://runtime.fivem.net/artifacts/fivem/build_server_windows/master/), die [Installationsanleitung](https://docs.fivem.net/docs/server-manual/setting-up-a-server-vanilla/), der [Profiler](https://docs.fivem.net/docs/scripting-manual/debugging/using-profiler/) und die [Community-Anleitung zur Hitch-Diagnose](https://forum.cfx.re/t/how-to-use-the-profiler-command-to-detect-hitch-warnings-delay-in-fivem-server/859012). Forenbeiträge liefern Diagnosehinweise, keine kontrollierte Vergleichsmessung. [Microsoft STL](https://github.com/microsoft/STL/releases) dokumentiert die Laufzeitabhängigkeit neuer Mutex-Konstruktoren. Lizenzquellen in LICENSE.md.

## Phase 2 · Befunde im Servercode

Der [Hersteller](https://fivecore.net/) nennt weiterhin Build 38781. Keine direkte Messung seines Produkts. Der hier getestete offizielle Build 38435 ist ein anderer Stand.

Im installierten natives_server.lua verwendet GetConvarInt den Hash 0x935c0ab2. LuaScriptNatives.cpp erzeugt in Lua_DoInvokeNative einen Aufrufkontext, übernimmt die Argumente und schiebt die Ergebnisse auf den Lua-Stack. ScriptInvoker.cpp hält für FromHash eine bereits vorhandene Hash-Map, alternativ gibt es Handler per Index. PreInvoke prüft Argumente. Der Handler läuft unter Fehlerbehandlung. PostInvoke prüft Ergebnisse und kopiert isolierte Buffer zurück. Ein weiterer globaler Zeigercache würde Invalidierungsrisiken schaffen. Die Änderungen lassen diesen Pfad vollständig bestehen.

ConsoleScriptFunctions.cpp löst VariableManager über den aktuellen Ressourcenmanager, Serverinstanz und Konsole auf. GetEntryFlags sperrt den shared_mutex exklusiv. FindEntryRaw sucht erneut nach dem Namen. Ein Cache, der beide Schritte ersetzt, könnte dynamische Rechte oder neu registrierte Variablen übersehen. Der Kandidat konvertiert nur tatsächliche positive Dezimalstrings einschließlich Null mit 1–9 Stellen direkt. Die größte zulässige Zahl bleibt unter INT_MAX. Vorherige Restricted-Prüfung, CanReadConVar, Standardwert sowie Originalparser für andere Formate bleiben erhalten. Siehe native/convar.patch.

In ResourceManager.cpp schützt ein rekursiver Mutex GetResource. Ein Handler darf indirekt andere Ressourcen aufrufen oder stoppen. Die Script-Ticks aus ResourceScriptingComponent laufen mit Laufzeitbezug und teilen die Reihenfolge mit Event-Callbacks. ScriptInvoker hält globale Caches. Parallele Aufrufe ohne Ownership-Modell verursachen Risiken für Zugriff und Reentranz. [oneTBB](https://www.intel.com/content/www/us/en/docs/onetbb/developer-guide-api-reference/2021-12/how-task-scheduler-works.html) verteilt unabhängige Tasks. Im ServerGameState läuft bereits tbb::parallel_for_each über Clientreferenzen. Zusätzliche Worker wurden nicht aktiviert. Routing Buckets, Ownership und Migration bleiben unverändert. [OneSync-Dokumentation](https://docs.fivem.net/docs/scripting-reference/onesync/).

Die Header für NativeTypesServer wurden über den offiziellen Prebuild mit ext/native-doc-tooling generiert. Dessen entfernte Eingabedateien sind veränderlich. Ein Commit allein sichert keine bitidentische Reproduktion. Die tatsächlichen Eingaben werden separat gehasht.

[QueryProcessCycleTime](https://learn.microsoft.com/en-us/windows/win32/api/realtimeapiset/nf-realtimeapiset-queryprocesscycletime) liefert aufsummierte User- und Kernel-Zyklen. Keine Umrechnung in Sekunden. WPR listet InstructionRetired, CacheMisses und BranchMispredictions als verfügbare Quellen. Es liegen keine erhobenen PMC-Werte vor. Die ETW-Probe mit [PresentMon](https://github.com/GameTechDev/PresentMon/releases/tag/v2.6.1) endete mit Zugriff verweigert.

## Lokales RP-Labor und Quellen

* [ESX Legacy](https://github.com/esx-framework/esx_core/tree/03c3fc7cf41c91663d24b55b7989bc12e39ebc98) mit esx_lib und es_extended 1.16.3. Das Schema legacy.sql wird ausschließlich in eine neue Datenbank geladen.
* [oxmysql 2.15.0](https://github.com/overextended/oxmysql/releases/tag/v2.15.0) und [ox_lib 3.43.2](https://github.com/overextended/ox/releases/tag/v3.43.2) aus den jeweiligen Release-Archiven, inklusive require 1.0.2.
* [cfx-server-data](https://github.com/citizenfx/cfx-server-data/tree/bb4991a608977650e59c647961dcf39d7ea98599) enthält den Spawnmanager für die Kamera-Probe.
* MariaDB 13.0 ist lokal vorhanden. mariadb-install-db.exe erzeugt das frische Datadir ohne Windows-Dienst. Die Serverinstanz bindet an 127.0.0.1:33947. Die Tests messen den Roundtrip bis zur Skriptfortsetzung, nicht nur SQL-Zeit.
