#!/bin/bash
# Ubuntu Server Monitoring System Startup Script

echo "=========================================="
echo "Ubuntu Server Monitoring System"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Cannot find Python3, please install Python3 first"
    exit 1
fi

# Check if dependencies are installed
echo "Checking Python dependencies..."
if ! python3 -c "import psutil" 2>/dev/null; then
    echo "Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

# create necessary directories
mkdir -p data
mkdir -p plots

echo ""
echo "Please select a service to start:"
echo "1) Data Collection Monitor (monitor.py)"
echo "2) Log Analyzer (log_analyzer.py) - Requires sudo permissions"
echo "3) Generate Visualizations (visualizer.py)"
echo "4) Start All Services (Monitor + Log Analyzer, run in background)"
echo "5) Generate HTML Dashboard "
echo "6) Exit"
echo ""
read -p "Please select [1-6]: " choice

case $choice in
    1)
        echo "Starting data collection monitor..."
        python3 monitor.py
        ;;
    2)
        echo "Starting log analyzer..."
        echo "Note: Requires sudo permissions to read /var/log/syslog"
        sudo python3 log_analyzer.py
        ;;
    3)
        echo "Generating visualizations..."
        python3 visualizer.py
        ;;
    4)
        echo "Starting all services (run in background)..."
        echo "Data collection monitor will run in background..."
        nohup python3 monitor.py > monitor.log 2>&1 &
        MONITOR_PID=$!
        echo "Data collection monitor started (PID: $MONITOR_PID)"

        echo "Log analyzer will run in background..."
        sudo nohup python3 log_analyzer.py > log_analyzer.log 2>&1 &
        ANALYZER_PID=$!
        echo "Log analyzer started (PID: $ANALYZER_PID)"
        
        echo ""
        echo "All services started!"
        echo "Data collection monitor PID: $MONITOR_PID"
        echo "Log analyzer PID: $ANALYZER_PID"
        echo ""

        
        echo "=== Data Visualization ==="
        echo " Services are now collecting data in background."
        echo " You can generate  visualizations by running:"
        echo "   1) Now (with existing data):"
        echo "   2) Later (after more data has been collected):"
        echo "   3) Skip visualizations"
        echo ""
        read -p "Please select [1-3]: " viz_choice
        case $viz_choice in
            1)
                echo "Generating visualizations now..."
                python3 visualizer.py
                ;;
            2)
                echo "Run './start_monitoring.sh' again later and select option 3 to generate visualizations"
                echo " or run 'python3 visualizer.py' directly."
                ;;
            3)
                echo "Skipping visualizations."
                ;;
            *)
                echo "Invalid selection, skipping visualizations."
                ;;
        esac
        echo ""
        echo "To stop services, run:"
        echo "  kill $MONITOR_PID"
        echo "  sudo kill $ANALYZER_PID"
        echo ""
        echo "View logs:"
        echo "  tail -f monitor.log"
        echo "  tail -f log_analyzer.log"
        ;;
    5)
        echo "Generating HTML Dashboard"
        echo ""
        echo "Dashboard will be saved in './html_reports/' directory"
        echo ""
        python3 dashboard_html.py
        ;;
    6)
        echo "Exiting"
        exit 0
        ;;
    *)
        echo "Invalid selection"
        exit 1
        ;;
esac

