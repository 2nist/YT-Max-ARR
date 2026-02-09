#!/bin/bash

# Script to build and run the Electron app for yt-dlp
# This ensures the renderer is built before launching Electron

set -e  # Exit on any error

# Change to the electron directory
cd "$(dirname "$0")"

echo "Building renderer..."
npm run build

echo "Starting Electron app..."
npm run electron