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

### HTML Dashboard (gespeicher in ./html_report/) 
- Interaktive Web-Oberfäche mit Dark/Light Mode
- Automatishe Aktualizierung alle 5 Minuten
- Einbettung Aller Diagrame
- Systemstatistiken (Durchschnittswerte)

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
└─ dashboard_html.py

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
```

### Verwendung

1.  **Hautmenü** (Empfolen)

```
bash
./start_monitoring.sh

==========================================
Ubuntu Server Monitoring System
==========================================

Checking Python dependencies...

Please select a service to start:
1) Data Collection Monitor (monitor.py)
2) Log Analyzer (log_analyzer.py) - Requires sudo permissions
3) Generate Visualizations (visualizer.py)
4) Start All Services (Monitor + Log Analyzer, run in background)
5) Generate HTML Dashboard 
6) Exit

Please select [1-6]:
```

2.  **Einzelne Komponenten direkt starten**

```
| Komponente | Befehl | Beschreibung |
|------------|--------|--------------|
| **1. Datenerfassung** | `python3 monitor.py --once` | Einmalige Datenerfassung |
| | `python3 monitor.py` | Kontinuierliche Erfassung (alle 5 Minuten) |
| | `python3 monitor.py -i 60` | Mit angepasstem Intervall (z.B. 60 Sekunden) |
| | `python3 monitor.py -c config_custom.json` | Mit eigener Konfigurationsdatei |
| **2. Log Analyzer** | `sudo python3 log_analyzer.py` | Mit Root-Rechten (für /var/log/syslog Zugriff erforderlich) |
| | `sudo python3 log_analyzer.py -i 30` | Mit angepasstem Intervall (z.B. 30 Sekunden) |
| | `sudo python3 log_analyzer.py -k error warning critical` | Mit eigenen Schlüsselwörtern |
| **3. Visualisierungen** | `python3 visualizer.py` | Alle Diagramme generieren |
| | `python3 visualizer.py -f ./data/monitoring_20240115.csv` | Mit bestimmter Datendatei |
| | `python3 visualizer.py -o ./my_plots` | Ausgabe in eigenes Verzeichnis |
| **4. HTML Dashboard** | `python3 dashboard_html.py` | Dashboard generieren |
| | *(Automatisch öffnen)* | Dashboard wird automatisch im Browser geöffnet<br>Falls nicht: `./html_reports/dashboard.html` öffnen |
```

### Fehlerbehebung

***Häufige Probleme:***

1. "Permission denied" bei `log_analyzer.py`

**Lösung 1:** Mit sudo ausführen
```
sudo python3 log_analyzer.py
```

**Lösung 2:** Benutzer zur adm-Gruppe hinzufügen
```
sudo usermod -a -G adm $USER
```
Danach ab- und wieder anmelden

2. "ModuleNotFoundError: No module named 'psutil'"

**Python Abhängigkeiten installieren**
```
pip install -r requirements.txt
```
**Oder einzeln**
pip install psutil pandas matplotlib

3. "No data files found"

**Zuerst Daten sammeln**
```
python3 monitor.py --once
```
4. Dashboard öffnet nicht automatisch Browser

**Manuell öffnen**
```
xdg-open ./html_reports/dashboard.html  # Linux
```