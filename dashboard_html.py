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
            print(f"Raw data loaded: {latest_file.name}")

            if 'timestamp' in df.columns:
                df = df[df['timestamp'].astype(str) != 'timestamp'].copy()
                print(f"After removing header rows: {len(df)} rows")

            if not df.empty and 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                df = df.dropna(subset=['timestamp'])

                df['time_group'] = df['timestamp'].dt.floor('min')
                initial_count = len(df)
                df = df.drop_duplicates(subset=['time_group'], keep='first')
                df = df.drop(columns=['time_group'])
                print(f"After removing duplicates: {len(df)} rows (removed {initial_count - len(df)} duplicates)")
            
            
                numeric_columns = ['cpu_percent', 'ram_percent', 'ram_total_gb', 'ram_used_gb', 'ram_available_gb', 'disk__percent', 'disk_var_percent']

                for col in numeric_columns:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce') 
               
                if not df.empty:
                    required_cols = ['cpu_percent', 'ram_percent']
                    existing_cols = [col for col in required_cols if col in df.columns]
                    if existing_cols:
                        df = df.dropna(subset=existing_cols)
            
            print(f"Final clean data: {len(df)} valid records")
            
            if not df.empty:
                print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
                if 'cpu_percent' in df.columns:
                    cpu_vals = df['cpu_percent'].dropna()
                    print(f"CPU stats: {len(cpu_vals)} values, "
                          f"min={df['cpu_percent'].min():.1f}, max={df['cpu_percent'].max():.1f}, "
                          f"avg={df['cpu_percent'].mean():.1f}")

                if 'ram_percent' in df.columns:
                    ram_vals = df['ram_percent'].dropna()
                    print(f"RAM stats: {len(ram_vals)} values, "
                          f"min={df['ram_percent'].min():.1f}, max={df['ram_percent'].max():.1f}, "
                          f"avg={df['ram_percent'].mean():.1f}")
            else:
                print("Warning: No valid data after cleaning!")

            return df, latest_file

        except Exception as e:
            print(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()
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
            print("Error: No data available for statistics")
            return {
                'total': 0,
                'cpu_avg': 0,
                'ram_avg': 0 
            }
        print(f"\nGenerating statistics from {len(df)} records:")  
        stats = {'total': len(df)} 


        # CPU statistics
        if 'cpu_percent' in df.columns:
            cpu_data = df['cpu_percent'].dropna()
            if not cpu_data.empty:
                stats['cpu_avg'] = round(cpu_data.mean(), 1)
                print(f"CPU: {len(cpu_data)} values, average: {stats['cpu_avg']}%")
            else:
                stats['cpu_avg'] = 0
                print("No CPU data found")
        else:
            stats['cpu_avg'] = 0
            print("CPU: Column not found")
            
        # RAM statistics
        if 'ram_percent' in df.columns:
            ram_data = df['ram_percent'].dropna()
            if not ram_data.empty:
                stats['ram_avg'] = round(ram_data.mean(), 1)
                print(f"RAM: {len(ram_data)} values, average: {stats['ram_avg']}%")
           
            else:
                stats['ram_avg'] = 0
                print("No RAM data found") 
        else:
            stats['ram_avg'] = 0
            print("RAM: Column not found")
       

    
        print(f"Statistics: {stats['total']} records, CPU: {stats['cpu_avg']}%, RAM: {stats['ram_avg']}%")
    
        return stats

    def generate_dashboard(self, output_file='dashboard.html'):

        """Generate the HTML dashboard"""
        
        print("\n" + "=" * 50)
        print("Generating Dashboard for Server Monitoring System") 
        print("=" * 50)           

        # Load data
        df, data_file = self.load_latest_data()
        stats = self.generate_stats(df)

        # Load images
        print("\nLoading plot images...")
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
        :root {{
            --bg-color: #f5f5f5;
            --card-bg: white;
            --text-color: #333;
            --stat-color: #2c3e50;
            --shadow: 0 2px 5px rgba(0,0,0,0.1);
            --border-radius: 10px;
            --secondary-text: #666;
        }}

        .dark-mode {{
            --bg-color: #1a1a2e;
            --card-bg: #16213e;
            --text-color: #e6e6e6;
            --stat-color: #4cc9f0;
            --shadow: 0 2px 5px rgba(0,0,0,0.3);
            --secondary-text: #a0a0a0;
        }}

        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            margin: 20px;
            background: var(--bg-color);
            color: var(--text-color);
            transition: background 0.3s, color 0.3s;
        }}

        .header {{
            background: var(--card-bg);
            padding: 20px;
            border-radius: var(--border-radius);
            text-align: center;
            box-shadow: var(--shadow);
            margin-bottom: 20px;
            position: relative;
            border: 1px solid rgba(0,0,0,0.05);
        }}

        .theme-toggle {{
            position: absolute;
            right: 20px;
            top: 50%;
            transform: translateY(-50%);
            background: var(--stat-color);
            color: white;
            border: none;
            padding: 8px 15px;
            border-radius: 20px;
            cursor: pointer;
            font-size: 14px;
            display: flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}

        .theme-toggle:hover {{
            opacity: 0.9;
            transform: translateY(-50%) scale(1.05);
        }}

        .stats {{
            display: flex;
            justify-content:center;
            gap: 20px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}

        .stat-box {{
            background: var(--card-bg);
            padding: 20px;
            border-radius: var(--border-radius);
            text-align: center;
            min-width: 150px;
            box-shadow: var(--shadow);
            transition: transform 0.3s;
            border: 1px solid rgba(0,0,0,0.05);
        }}

        .stat-box:hover {{
            transform: translateY(-5px);
        }}

        .stat-value {{
            font-size: 28px;
            font-weight: bold;
            color: var(--stat-color);
            margin-bottom: 5px;
        }}

        .plots {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-top: 30px;
        }}

        .plot-box {{
            background: var(--card-bg);
            padding: 20px;
            border-radius: var(--border-radius);
            box-shadow: var(--shadow);
            transition: transform 0.3s;
            border: 1px solid rgba(0,0,0,0.05);
        }}

        .plot-box:hover {{
            transform: translateY(-3px);
        }}

        .plot-box img {{
            width: 100%;
            border-radius: 5px;
            border: 1px solid rgba(0,0,0,0.1);
        }}

        .dark-mode .plot-box img {{
            border-color: rgba(255,255,255,0.1);
        }}

        .footer {{
            text-align: center;
            margin-top: 30px;
            color: var(--secondary-text);
            font-size: 14px;
            padding: 20px;
            background: var(--card-bg);
            border-radius: var(--border-radius);
            box-shadow: var(--shadow);
            border: 1px solid rgba(0,0,0,0.05);
        }}

        @media (max-width: 768px) {{
            .plots {{ grid-template-columns: 1fr; }}
            .stats {{ flex-direction: column; align-items: center; }}
            .stat-box {{ width: 100%; max-width: 300px; }}
            .theme-toggle {{
                position: static;
                transform: none;
                margin: 10px auto;
                width: fit-content;
            }}
        }}

        .no-data-message {{
            text-align: center;
            color: var(--secondary-text);
            font-style: italic;
            padding: 40px;
        }}
        .dark-mode .header,
        .dark-mode .stat-box,
        .dark-mode .plot-box,
        .dark-mode .footer {{
            border: 1px solid rgba(255,255,255,0.1);
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Server Monitoring Dashboard</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} |  <span id="current-time"></span></p>
        <button class="theme-toggle" id="themeToggle">
            <span id="themeIcon">🌙</span>
            <span id="themeText">Night Mode</span>
        </button>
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
            {f'<img src="data:image/png;base64,{images["cpu_usage"]}" alt="CPU Usage Graph">' if images["cpu_usage"] else '<p class="no-data-message">No CPU data available</p>'}
        </div>
        <div class="plot-box">
            <h3>RAM Usage (%)</h3>
            {f'<img src="data:image/png;base64,{images["ram_usage_percent"]}" alt="RAM Usage Percentage Graph">' if images["ram_usage_percent"] else '<p class="no-data-message">No RAM percentage data available</p>'}
        </div>
        <div class="plot-box">
            <h3>RAM Usage (GB)</h3>
            {f'<img src="data:image/png;base64,{images["ram_usage_gb"]}" alt="RAM Usage in GB Graph">' if images["ram_usage_gb"] else '<p class="no-data-message">No RAM GB data available</p>'}
        </div>
        <div class="plot-box">
            <h3>Disk Usage</h3>
            {f'<img src="data:image/png;base64,{images["disk_usage"]}" alt="Disk Usage Graph">' if images["disk_usage"] else '<p class="no-data-message">No disk data available</p>'}
        </div>
    </div>
    
    <div class="footer">
        <p>Server Monitoring Dashboard | Data file: {data_file.name if data_file else "None"} | Total records: {stats['total']}</p>
        <p>💡 Have fun collecting data! | Theme: <span id="currentTheme">Light</span></p>
    </div>
    
    <script>
        // Theme toggle functionality
        const themeToggle = document.getElementById('themeToggle');
        const themeIcon = document.getElementById('themeIcon');
        const themeText = document.getElementById('themeText');
        const currentThemeSpan = document.getElementById('currentTheme');
        const body = document.body;

        // Check for saved theme preference or prefer dark mode based on time
        function getInitialTheme() {{
            const savedTheme = localStorage.getItem('dashboardTheme');
            if (savedTheme) return savedTheme;
            
            // Default to dark mode in evening/night hours (6 PM to 6 AM)
            const hour = new Date().getHours();
            return (hour >= 18 || hour < 6) ? 'dark' : 'light';
        }}

        // Apply theme
        function applyTheme(theme) {{
            if (theme === 'dark') {{
                body.classList.add('dark-mode');
                themeIcon.textContent = '☀️';
                themeText.textContent = 'Day Mode';
                currentThemeSpan.textContent = 'Dark';
            }} else {{
                body.classList.remove('dark-mode');
                themeIcon.textContent = '🌙';
                themeText.textContent = 'Night Mode';
                currentThemeSpan.textContent = 'Light';
            }}
            localStorage.setItem('dashboardTheme', theme);
        }}

        // Toggle theme
        function toggleTheme() {{
            const isDark = body.classList.contains('dark-mode');
            applyTheme(isDark ? 'light' : 'dark');
        }}

        // Initialize
        applyTheme(getInitialTheme());
        themeToggle.addEventListener('click', toggleTheme);

        // Auto-refresh every 5 minutes
        setTimeout(() => location.reload(), 300000);
        
        // Update time every minute
        function updateTime() {{
            const now = new Date();
            const timeElement = document.getElementById('current-time');
            if (timeElement) {{
                timeElement.textContent = now.toLocaleTimeString();
            }}
            
            // Auto-switch theme based on time of day
            const hour = now.getHours();
            const currentTheme = body.classList.contains('dark-mode') ? 'dark' : 'light';
            const shouldBeDark = hour >= 18 || hour < 6;
            
            if ((shouldBeDark && currentTheme === 'light') || (!shouldBeDark && currentTheme === 'dark')) {{
                // Only auto-switch if user hasn't manually changed theme recently
                const lastToggle = localStorage.getItem('lastThemeToggle');
                const nowTime = Date.now();
                if (!lastToggle || (nowTime - parseInt(lastToggle)) > 3600000) {{ // 1 hour
                    applyTheme(shouldBeDark ? 'dark' : 'light');
                }}
            }}
        }}

        // Store when user manually toggles theme
        themeToggle.addEventListener('click', () => {{
            localStorage.setItem('lastThemeToggle', Date.now().toString());
        }});

        // Initial time update and interval
        updateTime();
        setInterval(updateTime, 60000);
    </script> 
</body>
</html>'''

        output_path = Path(output_file)

        if output_path.exists():

            print(f"\nFile '{output_path.name}' already exists.")

            choice = input("\nDo you want to overwrite? (y/n):").strip().lower()

            if choice =='y' or choice =='yes':
                print(f"Overwriting:  {output_path.name}")
            else:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                new_filename = f'dashboard_{timestamp}.html'
                output_path = output_path.parent / new_filename
                print(f"Creating new file:  {new_filename}")
        else:
            print(f"\nCreating: {output_path.name}")

        # Save file
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)

        # Get final file size
            file_size_kb = output_path.stat().st_size / 1024

            print(f"\n" + "=" * 50)
            print(f"HTML dashboard successfully generated: {output_path}")
            print(f"File size: {file_size_kb:.1f}KB")
            print(f"=" *  50)

            return output_path

        except Exception as e:
            print(f" Error saving HTML file: {e}")
            return None
        
def main():
    """Main function to run the dashboard generator"""
    print(f"\n" + "=" * 50)
    print("HTML DASHBOARD GENERATOR")
    print(f"=" * 50)

    data_dir = './data'
    plots_dir = './plots'

    reports_dir = Path('./html_reports')
    reports_dir.mkdir(exist_ok=True)

    output_file = 'dashboard.html'
    output_path = reports_dir / output_file

    print(f" Data directory: {data_dir}")
    print(f" Plots directory: {plots_dir}")
    print(f"Reports directory: {reports_dir}")
    print(f" Output file: {output_file}")

    # Create dashboard instance
    dashboard = HTMLDashboard(data_dir, plots_dir) 

    # Generate HTML
    html_file = dashboard.generate_dashboard(output_path)

    if html_file:
        print(f"\nDashboard saved: {html_file}")

    # Try open in browser
        try:
            webbrowser.open(f'file://{html_file.absolute()}')
            print("Dashboard opened in browser automatically")
        except:
            print("To view the dashboard:")
            print(f"1. Open '{html_file}' in your browser")
            print(f"2. Or open any file from '{reports_dir}'")
            print("3. Or run: python3 -m http.server 8080")
            print("   Then visit: http://localhost:8080/")
        print("\nDashboard is ready! Check your browser or open it manually.")
    else:
        print("\nFailed to generate dashboard")

if __name__== '__main__':
    main()




   









               