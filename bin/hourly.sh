#!/bin/sh
# Run on each Always Free VM once an hour.
# Pulls the plan from main, and opens a PR when the RSS feed changes.
set -eu
cd "$(dirname "$0")/.."
git pull --ff-only origin main
python3 -m scan_candidates.cli
