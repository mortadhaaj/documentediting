#!/bin/bash

echo "=========================================="
echo "PDF Expert Application Setup"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed. Please install Node.js 14 or higher."
    exit 1
fi

echo "✓ Node.js found"

# Check if Tesseract is installed
if ! command -v tesseract &> /dev/null; then
    echo "Warning: Tesseract OCR is not installed."
    echo "Please install Tesseract:"
    echo "  Ubuntu/Debian: sudo apt-get install tesseract-ocr tesseract-ocr-ara"
    echo "  macOS: brew install tesseract tesseract-lang"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ Tesseract OCR found"
fi

echo ""
echo "=========================================="
echo "Setting up Backend..."
echo "=========================================="

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv py_env

# Activate virtual environment
echo "Activating virtual environment..."
source py_env/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✓ Backend setup complete"

echo ""
echo "=========================================="
echo "Setting up Frontend..."
echo "=========================================="

cd frontend

# Install Node dependencies
echo "Installing Node.js dependencies..."
npm install

echo "✓ Frontend setup complete"

cd ..

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start the backend (in one terminal):"
echo "   source py_env/bin/activate"
echo "   cd backend"
echo "   python app.py"
echo ""
echo "2. Start the frontend (in another terminal):"
echo "   cd frontend"
echo "   npm start"
echo ""
echo "The application will be available at http://localhost:3000"
echo "=========================================="
