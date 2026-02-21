#!/usr/bin/env bash
set -e

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip

echo "Installing dependencies..."
pip install pdfplumber PyMuPDF Pillow

echo "Installing development tools..."
pip install pytest mypy black ruff

echo "Creating requirements.txt..."
pip freeze > requirements.txt

echo ""
echo "✅ Virtual environment created successfully!"
echo "Activate it with: source venv/bin/activate"