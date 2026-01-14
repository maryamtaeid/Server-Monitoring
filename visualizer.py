#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data Visualization Tool
Use Matplotlib to plot system monitoring data charts
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
import argparse
import json
import os
from datetime import datetime
import glob


class DataVisualizer:
    """Data Visualization Class"""
    
    def __init__(self, data_dir='./data', config_file='config.json'):
        """Initialize the visualizer"""
        self.data_dir = Path(data_dir)
        self.config = self.load_config(config_file)
        plt.rcParams['axes.unicode_minus'] = False  # solve negative sign display issue
    
    def load_config(self, config_file):
        """Load configuration file"""
        default_config = {
            'data_format': 'csv',
            'partitions': ['/', '/var']
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def load_csv_data(self, file_path):
        """Load data from CSV file"""
        try:
            df = pd.read_csv(file_path)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception as e:
            print(f"Loading CSV file failed: {e}")
            return None
    
    def load_xml_data(self, file_path):
        """Load data from XML file"""
        try:
            import xml.etree.ElementTree as ET
            
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            data = []
            for record in root.findall('record'):
                row = {'timestamp': pd.to_datetime(record.get('timestamp'))}
                
                # CPU Data
                cpu = record.find('cpu')
                if cpu is not None:
                    row['cpu_percent'] = float(cpu.get('percent', 0))
                
                # RAM Data
                ram = record.find('ram')
                if ram is not None:
                    row['ram_total_gb'] = float(ram.get('total_gb', 0))
                    row['ram_used_gb'] = float(ram.get('used_gb', 0))
                    row['ram_available_gb'] = float(ram.get('available_gb', 0))
                    row['ram_percent'] = float(ram.get('percent', 0))
                
                # Disk Data
                disk = record.find('disk')
                if disk is not None:
                    for partition in disk.findall('partition'):
                        path = partition.get('path', '/')
                        prefix = f'disk_{path.replace("/", "_")}'
                        row[f'{prefix}_total_gb'] = float(partition.get('total_gb', 0))
                        row[f'{prefix}_used_gb'] = float(partition.get('used_gb', 0))
                        row[f'{prefix}_free_gb'] = float(partition.get('free_gb', 0))
                        row[f'{prefix}_percent'] = float(partition.get('percent', 0))
                
                data.append(row)
            
            df = pd.DataFrame(data)
            return df
        except Exception as e:
            print(f"Loading XML file failed: {e}")
            return None
    
    def load_data(self, file_path=None):
        """Load monitoring data"""
        if file_path:
            file_path = Path(file_path)
        else:
            # Look for the latest data file
            data_format = self.config.get('data_format', 'csv').lower()
            pattern = f"monitoring_*.{data_format}"
            files = list(self.data_dir.glob(pattern))
            
            if not files:
                print(f"Error: No data files found in {self.data_dir}")
                return None
            
            file_path = max(files, key=lambda p: p.stat().st_mtime)
            print(f"Using data file: {file_path}")
        
        if not file_path.exists():
            print(f"Error: File {file_path} does not exist")
            return None
        
        if file_path.suffix.lower() == '.csv':
            return self.load_csv_data(file_path)
        elif file_path.suffix.lower() == '.xml':
            return self.load_xml_data(file_path)
        else:
            print(f"Error: unsupported file format {file_path.suffix}")
            return None
    
    def plot_cpu_usage(self, df, output_dir='./plots'):
        """Plot CPU usage line chart"""
        if 'cpu_percent' not in df.columns:
            print("Error: lacked of data in CPU usage information")
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(df['timestamp'], df['cpu_percent'], linewidth=2, color='#2E86AB')
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('CPU Usage (%)', fontsize=12)
        ax.set_title('CPU Usage Trend', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 100)

        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        plt.savefig(output_path / 'cpu_usage.png', dpi=300, bbox_inches='tight')
        print(f"CPU usage chart saved: {output_path / 'cpu_usage.png'}")
        plt.close()
    
    def plot_ram_usage_gb(self, df, output_dir='./plots'):
        """Plot RAM usage (GB) line chart"""
        if 'ram_used_gb' not in df.columns or 'ram_total_gb' not in df.columns:
            print("Error: Data lacks RAM usage information")
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(df['timestamp'], df['ram_used_gb'], linewidth=2, 
               label='Used', color='#A23B72')
        ax.plot(df['timestamp'], df['ram_total_gb'], linewidth=2, 
               linestyle='--', label='Total', color='#6A994E', alpha=0.7)
        ax.fill_between(df['timestamp'], 0, df['ram_used_gb'], alpha=0.3, color='#A23B72')
        
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('RAM Usage (GB)', fontsize=12)
        ax.set_title('RAM Usage Trend (GB)', fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        plt.savefig(output_path / 'ram_usage_gb.png', dpi=300, bbox_inches='tight')
        print(f"RAM usage (GB) chart saved: {output_path / 'ram_usage_gb.png'}")
        plt.close()
    
    def plot_ram_usage_percent(self, df, output_dir='./plots'):
        """Plot RAM usage (percent) line chart"""
        if 'ram_percent' not in df.columns:
            print("Error: Data lacks RAM usage information")
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(df['timestamp'], df['ram_percent'], linewidth=2, color='#F18F01')
        ax.axhline(y=80, color='r', linestyle='--', alpha=0.5, label='Warning threshold (80%)')
        ax.axhline(y=90, color='darkred', linestyle='--', alpha=0.5, label='Danger threshold (90%)')

        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('RAM Usage (%)', fontsize=12)
        ax.set_title('RAM Usage Trend (%)', fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 100)
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        plt.savefig(output_path / 'ram_usage_percent.png', dpi=300, bbox_inches='tight')
        print(f"RAM usage (percent) chart saved: {output_path / 'ram_usage_percent.png'}")
        plt.close()
    
    def plot_disk_usage(self, df, output_dir='./plots'):
        """Plot disk usage line chart"""
        partitions = self.config.get('partitions', ['/'])
        disk_columns = [col for col in df.columns if col.startswith('disk_') and col.endswith('_percent')]
        
        if not disk_columns:
            print("Error: Data lacks disk usage information")
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        colors = ['#E63946', '#457B9D', '#1D3557', '#F77F00', '#FCBF49']
        for i, col in enumerate(disk_columns):
            partition_name = col.replace('disk_', '').replace('_percent', '').replace('_', '/')
            if partition_name.startswith('/'):
                color = colors[i % len(colors)]
                ax.plot(df['timestamp'], df[col], linewidth=2, 
                       label=f'Partition {partition_name}', color=color)
        
        ax.axhline(y=80, color='r', linestyle='--', alpha=0.5, label='Warning threshold (80%)')
        ax.axhline(y=90, color='darkred', linestyle='--', alpha=0.5, label='Danger threshold (90%)')

        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Disk Usage (%)', fontsize=12)
        ax.set_title('Disk Usage Trend', fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 100)
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        plt.savefig(output_path / 'disk_usage.png', dpi=300, bbox_inches='tight')
        print(f"Disk usage chart saved: {output_path / 'disk_usage.png'}")
        plt.close()
    
    def plot_all(self, file_path=None, output_dir='./plots'):
        """Generate all charts"""
        df = self.load_data(file_path)
        
        if df is None or df.empty:
            print("Error: Unable to load data or data is empty")
            return

        print(f"Loaded {len(df)} records")
        print(f"Time range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        print("\nGenerating charts...")
        self.plot_cpu_usage(df, output_dir)
        self.plot_ram_usage_gb(df, output_dir)
        self.plot_ram_usage_percent(df, output_dir)
        self.plot_disk_usage(df, output_dir)
        
        print("\nAll charts have been generated successfully!")


def main():    
    import os
    
    parser = argparse.ArgumentParser(description='Data system monitoring data visualization tool')
    parser.add_argument('-d', '--data-dir', default='./data', 
                       help='Data file directory')
    parser.add_argument('-f', '--file', help='Specify data file path')
    parser.add_argument('-o', '--output', default='./plots', 
                       help='Chart output directory')
    parser.add_argument('-c', '--config', default='config.json',
                       help='Configuration file path')
    
    args = parser.parse_args()
    
    visualizer = DataVisualizer(args.data_dir, args.config)
    visualizer.plot_all(args.file, args.output)


if __name__ == '__main__':
    main()

