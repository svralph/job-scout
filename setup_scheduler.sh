#!/bin/bash

# Job Scout Scheduler Setup Script
# This script sets up a macOS LaunchAgent to run Job Scout daily at 8 AM

set -e

# Configuration
PLIST_NAME="com.example.jobscout.plist"
LAUNCHAGENTS_DIR="$HOME/Library/LaunchAgents"
PROJECT_DIR="$(pwd)"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"

echo "🚀 Setting up Job Scout scheduler..."

# Check if virtual environment exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "❌ Virtual environment not found at $VENV_PYTHON"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if config file exists
if [ ! -f "$PROJECT_DIR/config.yaml" ]; then
    echo "❌ config.yaml not found. Please configure your API keys first."
    exit 1
fi

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCHAGENTS_DIR"

# Update the plist file with actual paths
sed "s|/path/to/your/job-scout/venv/bin/python|$VENV_PYTHON|g; s|/path/to/your/job-scout|$PROJECT_DIR|g" \
    "$PLIST_NAME" > "$LAUNCHAGENTS_DIR/$PLIST_NAME"

echo "📝 Updated plist file with your paths:"
echo "   Python: $VENV_PYTHON"
echo "   Working Directory: $PROJECT_DIR"

# Load the LaunchAgent
launchctl load "$LAUNCHAGENTS_DIR/$PLIST_NAME"

# Check if it loaded successfully
if launchctl list | grep -q "com.example.jobscout"; then
    echo "✅ Job Scout scheduler installed successfully!"
    echo "📅 Will run daily at 8:00 AM"
    echo "📊 Logs will be saved to:"
    echo "   - $PROJECT_DIR/job_scout.launchd.log"
    echo "   - $PROJECT_DIR/job_scout.launchd.err.log"
    echo ""
    echo "To uninstall, run: ./uninstall_scheduler.sh"
else
    echo "❌ Failed to load LaunchAgent. Check the logs for details."
    exit 1
fi

