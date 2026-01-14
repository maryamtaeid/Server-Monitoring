#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""

HTML Dashboard Generator for Server Monitoring System
"""

import pandas as pd
from pathlib import Path
import base64
from datetime import datetime
import webbrowser



class HTMLDashboard:
    """HTML Dashboard Generator for Server Monitoring System"""
    
    def __init__(self, data_dir='./data', plots_dir='./plots'):
        """Initialize with data and plots directories"""
        self.data_dir = Path(data_dir)
        self.plots_dir = Path(plots_dir)

    def load_latest_data(self):
        """Load the latest monitoring data from CSV files"""
        try:
            files = list(self.data_dir.glob("monitoring_*.csv"))
            if not files:
                print("No data files found. Run monitor.py first to collect data.")
                return None, None

            latest_file = max(files, key=lambda f: f.stat().st_mtime)
            print(f"Loading data from {latest_file.name}")

            df = pd.read_csv(latest_file)
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])

            return df, latest_file

        except Exception as e:
            print(f"Error loading data: {e}")
            return None, None

    def image_to_base64(self, image_path):
        """Convert image to base64 for HTML embedding"""
        if not image_path.exists():
            print(f"Image file {image_path} does not exist.")
            return ""

        try:
            with open(image_path, "rb") as f:
                return base64.b64encode(f.read()).decode('utf-8')
        except Exception as e:
            print(f"Error reading image: {e}")
            return ""

    def generate_stats(self, df):
        """Generate simple statistics"""
        if df is None or df.empty:
            return {
                'total': 0,
                'cpu_avg': 0,
                'ram_avg': 0 
            }
        stats = {'total': len(df)}

        if 'cpu_percent' in df.columns:
            stats['cpu_avg'] = round(df['cpu_percent'].mean(), 1)
        else:
            stats['cpu_avg'] = 0
            print("No CPU data found in CSV")

        if 'ram_percent' in df.columns:
            stats['ram_avg'] = round(df['ram_percent'].mean(), 1)
        else:
            stats['ram_avg'] = 0
            print("No RAM data found in CSV")
        print(f"Statistics: {stats['total']} records, CPU: {stats['cpu_avg']}%, RAM: {stats['ram_avg']}%")
        return stats

    def generate_dashbord(self, output_file='dashboard.html'):

        """Generate the HTML dashboard"""
        print("\n" + "=" * 40)
        print("Generating Dashboard for Server Monitoring System") 
        print("=" * 40)           

        # Load data
        df, data_file = self.load_latest_data()   
        stats = self.generate_stats(df)

        # Load images
        print("\n Loading plot images...")
        images = {}
        plot_names = ['cpu_usage', 'ram_usage_gb', 'ram_usage_percent', 'disk_usage']
        
        for name in plot_names:
            img_path = self.plots_dir / f"{name}.png"
            if img_path.exists():
                images[name] = self.image_to_base64(img_path)
                print(f"Found: {name}.png")
            else:
                images[name] = ""
                print(f"Missing: {name}.png")


        # HTML
        html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Server Monitoring Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .header {{ background: white; padding: 20px; border-radius: 10px; text-align: center; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        .stats {{ display: flex; justify-content: center; gap: 20px; margin: 20px 0; }}
        .stat-box {{ background: white; padding: 15px; border-radius: 10px; text-align: center; min-width: 150px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        .stat-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
        .plots {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }}
        .plot-box {{ background: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        .plot-box img {{ width: 100%; border-radius: 5px; }}
        .footer {{ text-align: center; margin-top: 20px; color: #666; }}
        @media (max-width: 768px) {{ .plots {{ grid-template-columns: 1fr; }} .stats {{ flex-direction: column; }} }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Server Monitoring Dashboard</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
    </div>
    
    <div class="stats">
        <div class="stat-box">
            <div class="stat-value">{stats['cpu_avg']}%</div>
            <div>CPU Usage</div>
        </div>
        <div class="stat-box">
            <div class="stat-value">{stats['ram_avg']}%</div>
            <div>RAM Usage</div>
        </div>
        <div class="stat-box">
            <div class="stat-value">{stats['total']}</div>
            <div>Data Points</div>
        </div>
    </div>
    
    <div class="plots">
        <div class="plot-box">
            <h3>CPU Usage</h3>
            {f'<img src="data:image/png;base64,{images["cpu_usage"]}">' if images["cpu_usage"] else '<p style="text-align:center;color:#999;">No CPU plot</p>'}
        </div>
        <div class="plot-box">
            <h3>RAM Usage (%)</h3>
            {f'<img src="data:image/png;base64,{images["ram_usage_percent"]}">' if images["ram_usage_percent"] else '<p style="text-align:center;color:#999;">No RAM plot</p>'}
        </div>
        <div class="plot-box">
            <h3>RAM Usage (GB)</h3>
            {f'<img src="data:image/png;base64,{images["ram_usage_gb"]}">' if images["ram_usage_gb"] else '<p style="text-align:center;color:#999;">No RAM GB plot</p>'}
        </div>
        <div class="plot-box">
            <h3>Disk Usage</h3>
            {f'<img src="data:image/png;base64,{images["disk_usage"]}">' if images["disk_usage"] else '<p style="text-align:center;color:#999;">No disk plot</p>'}
        </div>
    </div>
    
    <div class="footer">
        <p>Student Monitoring Project | Data file: {data_file.name if data_file else "None"} | Total records: {stats['total']}</p>
        <p>💡 Tip: Run monitor.py to collect data, visualizer.py to create plots</p>
    </div>
    
    <script>
        // Simple auto-refresh every 5 minutes
        setTimeout(() => location.reload(), 300000);
        
        // Update time every minute
        function updateTime() {{
            const timeElement = document.getElementById('current-time');
            if (timeElement) {{
                timeElement.textContent = new Date().toLocaleTimeString();
            }}
        }}
        setInterval(updateTime, 60000);
    </script>
</body>
</html>'''

        # Safe file
        output_path = Path(output_file)
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)

        # Get final file size
            file_size_kb = output_path.stat().st_size / 1024

            print(f"\n" + "=" * 40)
            print(f" HTML dashbord  successfully generated: {output_path}")
            print(f"File size: {file_size_kb:.1f}KB")
            print(f"=" *  40)

            return output_path

        except Exception as e:
            print(f" Error saving HTML file: {e}")
            return None
        
def main():
    """Main function to run the dash bord generator"""
    print(f"\n" + "=" * 40)
    print("HTML DASHBOARD GENERATOR")
    print(f"=" * 40)

    data_dir = './data'
    plots_dir = './plots'
    output_file = 'dashboard.html'

    print(f" Data directory: {data_dir}")
    print(f" Plots directory: {plots_dir}")
    print(f" Output file: {output_file}")

    # Create dashboard instance
    dashboard = HTMLDashboard(data_dir, plots_dir) 

    # Generate HTML
    html_file = dashboard.generate_dashboard(output_file)

    if html_file:
        print(f"\nDashboard saved: {html_file}")

    # Try open in browser
        try:
            webbrowser.open(f'file://{html_file.absolute()}')
            print("Dashboard opened in browser automatically")
        except:
            print("To view the dashboard:")
            print(f"    1. Open'{html_file}' in your  browser")
            print("    2. Or run: python3 -m http.server 8080")
            print("        Then visit: http://localhost:8080/")
        print("\nDashboard is ready! Check your  browser or  open it manually.")
    else:
        print("\nFailed to generate dashboard")

if __name__== '__main__':
    main()




   









               