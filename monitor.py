#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(x#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(xml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(xml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:
        monitor.run(args.interval)


if __name__ == '__main__':
    main()


        monitor.run(args.interval)
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(xml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:
        monitor.run(args.interval)


if __name__ == '__main__':
    main()



if __name__ == '__main__':
    main()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(xml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:
        monitor.run(args.interval)


if __name__ == '__m#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ubuntu server monitoring script: 
Real-time collection of system metrics such as CPU, RAM, and disk usage.
"""

import psutil
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import argparse
from pathlib import Path


class SystemMonitor:
    """System monitoring class, used to collect system metrics"""
    
    def __init__(self, config_file='config.json'):
        """Initialize the monitor and load the configuration."""
        self.config = self.load_config(config_file)
        self.data_dir = Path(self.config.get('data_dir', './data'))
        self.data_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'interval': 300,  # by default, collect data every 5 minutes
            'data_format': 'csv',  # csv or xml
            'data_dir': './data',
            'partitions': ['/', '/var'],  # partitions to monitor
            'log_file': '/var/log/syslog'
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_ram_usage(self):
        """Get RAM usage information"""
        ram = psutil.virtual_memory()
        return {
            'total_gb': round(ram.total / (1024**3), 2),
            'used_gb': round(ram.used / (1024**3), 2),
            'available_gb': round(ram.available / (1024**3), 2),
            'percent': ram.percent
        }
    
    def get_disk_usage(self):
        """Get disk usage information"""
        disk_data = {}
        partitions = self.config.get('partitions', ['/'])
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition)
                disk_data[partition] = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent
                }
            except PermissionError:
                print(f"Warning: Unable to access partition {partition}")
            except Exception as e:
                print(f"Error: Failed to retrieve information for partition {partition}: {e}")
        
        return disk_data
    
    def collect_data(self):
        """Collect all system metrics"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data = {
            'timestamp': timestamp,
            'cpu_percent': self.get_cpu_usage(),
            'ram': self.get_ram_usage(),
            'disk': self.get_disk_usage()
        }
        
        return data
    
    def save_to_csv(self, data):
        """Save data to CSV file"""
        csv_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write headers (if file doesn't exist)
            if not file_exists:
                headers = ['timestamp', 'cpu_percent']
                headers.extend(['ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'ram_percent'])
                
                # Add columns for each partition
                for partition in data['disk'].keys():
                    headers.extend([
                        f'disk_{partition.replace("/", "_")}_total_gb',
                        f'disk_{partition.replace("/", "_")}_used_gb',
                        f'disk_{partition.replace("/", "_")}_free_gb',
                        f'disk_{partition.replace("/", "_")}_percent'
                    ])
                
                writer.writerow(headers)
            
            # Write data row
            row = [
                data['timestamp'],
                data['cpu_percent'],
                data['ram']['total_gb'],
                data['ram']['used_gb'],
                data['ram']['available_gb'],
                data['ram']['percent']
            ]
            
            # Add disk data
            for partition in self.config.get('partitions', ['/']):
                if partition in data['disk']:
                    disk_info = data['disk'][partition]
                    row.extend([
                        disk_info['total_gb'],
                        disk_info['used_gb'],
                        disk_info['free_gb'],
                        disk_info['percent']
                    ])
                else:
                    row.extend([0, 0, 0, 0])
            
            writer.writerow(row)
        
        print(f"Data saved to: {csv_file}")
    
    def save_to_xml(self, data):
        """Save data to XML file"""
        xml_file = self.data_dir / f"monitoring_{datetime.now().strftime('%Y%m%d')}.xml"
        
        # if the file doesn't exist, create the root element
        if xml_file.exists():
            tree = ET.parse(xml_file)
            root = tree.getroot()
        else:
            root = ET.Element('monitoring_data')
            tree = ET.ElementTree(root)
        
        # create a new record element
        record = ET.SubElement(root, 'record')
        record.set('timestamp', data['timestamp'])
        
        # CPU data
        cpu_elem = ET.SubElement(record, 'cpu')
        cpu_elem.set('percent', str(data['cpu_percent']))
        
        # RAM data
        ram_elem = ET.SubElement(record, 'ram')
        ram_elem.set('total_gb', str(data['ram']['total_gb']))
        ram_elem.set('used_gb', str(data['ram']['used_gb']))
        ram_elem.set('available_gb', str(data['ram']['available_gb']))
        ram_elem.set('percent', str(data['ram']['percent']))
        
        # Disk data
        disk_elem = ET.SubElement(record, 'disk')
        for partition, usage in data['disk'].items():
            partition_elem = ET.SubElement(disk_elem, 'partition')
            partition_elem.set('path', partition)
            partition_elem.set('total_gb', str(usage['total_gb']))
            partition_elem.set('used_gb', str(usage['used_gb']))
            partition_elem.set('free_gb', str(usage['free_gb']))
            partition_elem.set('percent', str(usage['percent']))
        
        # Save XML file
        tree.write(xml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:
        monitor.run(args.interval)


if __name__ == '__main__':
    main()

ain__':
    main()


ml_file, encoding='utf-8', xml_declaration=True)
        print(f"Data saved to: {xml_file}")
    
    def save_data(self, data):
        """Save data to specified format based on configuration"""
        if self.config.get('data_format', 'csv').lower() == 'xml':
            self.save_to_xml(data)
        else:
            self.save_to_csv(data)
    
    def run(self, interval=None):
        """Run monitoring loop"""
        if interval is None:
            interval = self.config.get('interval', 300)
        
        print(f"Monitoring system started, collection interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Collecting data...")
                data = self.collect_data()
                
                print(f"CPU usage: {data['cpu_percent']}%")
                print(f"RAM usage: {data['ram']['percent']}% ({data['ram']['used_gb']} GB / {data['ram']['total_gb']} GB)")
                for partition, usage in data['disk'].items():
                    print(f"Disk {partition}: {usage['percent']}% ({usage['used_gb']} GB / {usage['total_gb']} GB)")
                
                self.save_data(data)
                
                print(f"Waiting {interval} seconds before next collection...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

def main():
    parser = argparse.ArgumentParser(description='Ubuntu Server Monitor Script')
    parser.add_argument('-c', '--config', default='config.json', help='Configuration file path')
    parser.add_argument('-i', '--interval', type=int, help='Collection interval in seconds, overrides config file setting')
    parser.add_argument('--once', action='store_true', help='Collect data once and exit')
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.once:
        print("Executing single data collection...")
        data = monitor.collect_data()
        monitor.save_data(data)
        print("Data collection completed")
    else:
        monitor.run(args.interval)


if __name__ == '__main__':
    main()

