#!/bin/bash

# Job Scout Scheduler Uninstall Script
# This script removes the macOS LaunchAgent for Job Scout

set -e

# Configuration
PLIST_NAME="com.example.jobscout.plist"
LAUNCHAGENTS_DIR="$HOME/Library/LaunchAgents"
PLIST_PATH="$LAUNCHAGENTS_DIR/$PLIST_NAME"

echo "🗑️  Uninstalling Job Scout scheduler..."

# Check if LaunchAgent is loaded
if launchctl list | grep -q "com.example.jobscout"; then
    echo "📤 Unloading LaunchAgent..."
    launchctl unload "$PLIST_PATH"
else
    echo "ℹ️  LaunchAgent not currently loaded"
fi

# Remove the plist file
if [ -f "$PLIST_PATH" ]; then
    echo "🗂️  Removing plist file..."
    rm "$PLIST_PATH"
    echo "✅ Job Scout scheduler uninstalled successfully!"
else
    echo "ℹ️  Plist file not found at $PLIST_PATH"
fi

# Check if it was removed successfully
if ! launchctl list | grep -q "com.example.jobscout"; then
    echo "✅ Uninstall complete - Job Scout will no longer run automatically"
else
    echo "❌ Failed to unload LaunchAgent. You may need to restart your computer."
fi

