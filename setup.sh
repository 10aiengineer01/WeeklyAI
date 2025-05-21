#!/usr/bin/env bash
# Setup script for WeeklyAI development environment
set -e

# Create virtual environment if it does not exist
if [ ! -d ".venv" ]; then
    python -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Apply initial database migrations
python weeklyai/manage.py migrate --noinput

echo "Setup complete. Activate the virtual environment with 'source .venv/bin/activate'"
