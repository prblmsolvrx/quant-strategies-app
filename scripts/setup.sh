#!/bin/bash

# Setup script for Quant Strategies Platform

echo "🚀 Setting up Quant Strategies Platform..."

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.9+ first."
    exit 1
fi

echo "✅ Prerequisites checked"

# Setup frontend
echo "📦 Setting up frontend..."
cd app
npm install
cd ..

# Setup backend
echo "🐍 Setting up backend..."
cd backend
python3 -m venv venv
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate
pip install -r requirements.txt
cd ..

echo "✅ Setup complete!"
echo ""
echo "To start development:"
echo "  Frontend: cd app && npm run dev"
echo "  Backend:  cd backend && source venv/bin/activate && python main.py"
echo ""
echo "To deploy to Vercel:"
echo "  vercel"

