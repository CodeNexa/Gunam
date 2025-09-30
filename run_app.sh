#!/usr/bin/env bash
set -e

echo "🚀 Starting Daddy's Home PDF→Excel Converter with Camelot"

if [ ! -d "venv" ]; then
  echo "📦 Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip

echo "📦 Installing Python packages..."
pip install -r requirements.txt

if command -v apt > /dev/null; then
  echo "📦 Installing system dependencies (Ubuntu/Debian/Termux)..."
  pkg install -y ghostscript poppler tesseract ||   sudo apt install -y ghostscript poppler-utils tesseract-ocr
fi

echo "✅ Setup complete. Launching app..."
python app.py
