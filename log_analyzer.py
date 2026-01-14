#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
System Log Analyzer monitors /var/log/syslog, 
detects keywords, and sends desktop notifications.
"""

import subprocess
import re
import time
from datetime import datetime
import argparse
from pathlib import Path


class LogAnalyzer:
    """Log Analyzer Class"""
    
    def __init__(self, log_file='/var/log/syslog', keywords=None):
        """Initialize the log analyzer"""
        self.log_file = log_file
        self.keywords = keywords or ['error', 'failed', 'oom', 'i/o', 'disk', 'warning', 'restart']
        self.last_position = 0
        self.processed_lines = set()  # to track processed lines to avoid duplicate notifications
        
    def check_notify_send(self):
        """Check if notify-send command is available"""
        try:
            subprocess.run(['which', 'notify-send'], 
                         capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def send_notification(self, title, message, urgency='normal'):
        """Send desktop notification"""
        if not self.check_notify_send():
            print(f"Warning: notify-send is not available, cannot send desktop notifications")
            print(f"Notification content: {title} - {message}")
            return False
        
        try:
            subprocess.run([
                'notify-send',
                '--urgency', urgency,
                '--expire-time', '10000',  # Automatically turnoff in 10 seconds
                title,
                message
            ], check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Failed to send notification: {e}")
            return False
    
    def read_new_lines(self):
        """Read new lines from the log file"""
        try:
            with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                # Move to the last read position
                f.seek(self.last_position)
                new_lines = f.readlines()
                self.last_position = f.tell()
                return new_lines
        except FileNotFoundError:
            print(f"Error: Log file {self.log_file} does not exist")
            return []
        except PermissionError:
            print(f"Error: No permission to read log file {self.log_file}")
            print("Hint: Please run this script with sudo or add user to adm group")
            return []
        except Exception as e:
            print(f"Error reading log file: {e}")
            return []
    
    def analyze_line(self, line):
        """Analyze a single line of log, detect keywords"""
        line_lower = line.lower()
        found_keywords = []
        
        for keyword in self.keywords:
            # use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            if re.search(pattern, line_lower):
                found_keywords.append(keyword)
        
        return found_keywords
    
    def get_line_hash(self, line):
        """Generate a hash of the line for deduplication"""
        # Extract timestamp and message content
        parts = line.split(':', 3)
        if len(parts) >= 4:
            # Use timestamp and message content to generate a unique identifier
            return hash(parts[0] + parts[1] + parts[3][:100])
        return hash(line[:200])
    
    def process_logs(self):
        """Process log file"""
        new_lines = self.read_new_lines()
        
        for line in new_lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line has already been processed (deduplication)
            line_hash = self.get_line_hash(line)
            if line_hash in self.processed_lines:
                continue
            
            # Analyze line
            found_keywords = self.analyze_line(line)
            
            if found_keywords:
                # Extract timestamp and message
                parts = line.split(':', 3)
                timestamp = parts[0] + ':' + parts[1] if len(parts) >= 2 else 'Unknown time'
                message = parts[3] if len(parts) >= 4 else line
                
                # Truncate overly long messages
                if len(message) > 200:
                    message = message[:197] + '...'
                
                # Determine notification urgency
                urgency = 'critical' if any(kw in ['error', 'failed', 'oom'] for kw in found_keywords) else 'normal'
                
                # Build notification title and content
                keywords_str = ', '.join(found_keywords)
                title = f"System Log Warning - {keywords_str.upper()}"
                notification_message = f"Time: {timestamp}\nKeywords: {keywords_str}\nMessage: {message}"
                
                # Send notification
                self.send_notification(title, notification_message, urgency)
                
                # Marked as processed
                self.processed_lines.add(line_hash)
                
                # print to console
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] detected keywords: {keywords_str}")
                print(f"  message: {message[:100]}...")

    def run(self, interval=60):
        """run Log Monitor Loop"""
        print(f"Log analyzer started")
        print(f"Monitoring file: {self.log_file}")
        print(f"Keywords: {', '.join(self.keywords)}")
        print(f"Check interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring")
        
        # initialize last position
        with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
            f.seek(0, 2)  # Move to end of file
            self.last_position = f.tell()
        
        try:
            while True:
                self.process_logs()
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nLog analyzer stopped")


def main():    
    parser = argparse.ArgumentParser(description='System Log Analyzer')
    parser.add_argument('-f', '--log-file', default='/var/log/syslog', 
                       help='Path to the log file to monitor')
    parser.add_argument('-k', '--keywords', nargs='+', 
                       default=['error', 'failed', 'oom', 'i/o', 'disk', 'warning', 'restart'],
                       help='List of keywords to detect')
    parser.add_argument('-i', '--interval', type=int, default=60,
                       help='Check interval (seconds)')
    
    args = parser.parse_args()
    
    analyzer = LogAnalyzer(args.log_file, args.keywords)
    analyzer.run(args.interval)


if __name__ == '__main__':
    main()

