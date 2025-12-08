# Server Monitor

## Name
Server Monitoring System

## Projektbeteiligten
1. Rozaliya Aleksandrova
2. Maryam Taeid
3. Liyu Wu

## Projektbeschreibung
### das Ziel des Projekts
Entwicklung Monitoring Script Datei, die die Vitaldaten einen Ubuntu Server in Echtzeit erfasst, daten in .csv oder xml Format speichert. 

### Detaillierte Beschreibung:
1.	Datenerfassung (Ubuntu Serven in einen von unsere Visualbox):
o	Der Script erhebt in konfigurierbaren Intervallen (z.B. alle 5 oder 15 Minuten) lokale Metriken:
	Disk Usage: Von allen Partitionen (z.B. /, /var), dargestellt in Prozent und GB.
	RAM Usage: Auslastung von Arbeitsspeicher.
o	Der Script speichert diese Daten in einen oder meheren Datei.

2.	Datenhaltung:
o	Die Daten werden strukturiert in einer .csv oder .xml Datei  gespeichert. Jeder Datensatz erhält einen Zeitstempel, um Zeitreihen zu ermöglichen.

3.	Visualisierung:
o	Das Herzstück ist ein python-basiertes Interface, das gesammelten Daten visualisiert.
o	Disk/RAM Usage: 
Verwendet die Matplotlib, um die folgenden Diagramme zu erstellen:
CPU-Liniendiagramm
Speichernutzungs(in GB)-Liniendiagramm
Speichernutzungs(in %) -Liniendiagramm
Festplattennutzungs-Liniendiagramm

4.	System Log Analysieren
o	Bei der Analyse von /var/log/syslog werden Schlüsselwörter wie „error“, „failed“, „oom“, „i/o“, „disk“, „warning“ und „restart“ gefunden. Wenn diese Schlüsselwörter im Protokoll erscheinen, wird eine Systembenachrichtigung (ein Popup auf dem Ubuntu-Desktop) generiert.

### Programmiersprache
1. Python
2. 


## Installation

```
cd existing_repo
git remote add origin https://git-iit.fh-joanneum.at/msd24-scripting/server-monitor.git
git branch -M main
git push -uf origin main
```


