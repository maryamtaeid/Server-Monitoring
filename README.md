# Server Monitoring System

## Projektbeteiligte
- Rozaliya Aleksandrova
- Maryam Taeid
- Liyu Wu

---

## Projektbeschreibung
Dieses Projekt implementiert ein Monitoring-System für einen Ubuntu-Server.  
Es sammelt Vitaldaten (CPU, RAM, Disk) in konfigurierbaren Intervallen, speichert die Daten als Zeitreihe im CSV- oder XML-Format und erstellt Diagramme zur Visualisierung.  
Zusätzlich analysiert ein Log-Analyzer die Datei `/var/log/syslog` und erzeugt Desktop-Benachrichtigungen, wenn definierte Schlüsselwörter gefunden werden.

---

## Features

### Datenerfassung (System Monitoring)
- CPU-Auslastung (%)
- RAM-Auslastung
  - Used / Total / Available (GB)
  - Used (%)
- Festplattenauslastung für definierte Partitionen (z.B. `/`, `/var`)
  - Total / Used / Free (GB)
  - Used (%)

### Datenhaltung
- Speicherung als Zeitreihe (jeder Eintrag enthält einen Zeitstempel)
- Ausgabeformat: CSV oder XML (konfigurierbar)

### Visualisierung (Matplotlib)
Es werden folgende Diagramme erzeugt und in `./plots/` gespeichert:
- CPU-Liniendiagramm
- RAM-Nutzung (GB) – Liniendiagramm
- RAM-Nutzung (%) – Liniendiagramm
- Disk-Nutzung (%) – Liniendiagramm (für alle Partitionen aus der Konfiguration)

### System Log Analyse + Desktop Notification
- Überwacht `/var/log/syslog`
- Sucht nach Schlüsselwörtern:
  - `error`, `failed`, `oom`, `i/o`, `disk`, `warning`, `restart`
- Bei Fund wird eine Desktop-Benachrichtigung erzeugt (`notify-send`)

---

## Projektstruktur

```txt
server-monitor/
├─ .gitignore
├─ README.md
├─ config.json
├─ requirements.txt
├─ start_monitoring.sh
├─ monitor.py
├─ log_analyzer.py
└─ visualizer.py

## Installation
cd existing_repo
git remote add origin https://git-iit.fh-joanneum.at/msd24-scripting/server-monitor.git
git branch -M main
git push -uf origin main

### Voraussetzungen
- Ubuntu/Linux
- Python 3
- `pip` / `pip3`
- Für Desktop-Benachrichtigungen: `notify-send` (Ubuntu Paket: `libnotify-bin`)

### Setup
```bash
python3 -m pip install -r requirements.txt
chmod +x start_monitoring.sh
