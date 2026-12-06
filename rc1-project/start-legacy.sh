#!/bin/sh
cd "$(dirname "$0")"
exec python3 serve-app.py --open --legacy
