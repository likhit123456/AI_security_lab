#!/bin/bash
# AI Security Lab - Quick Setup Script

echo " AI Security Lab Setup"
echo "========================"

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo " Python version: $python_version"

# Install dependencies
echo " Installing dependencies..."
pip install -r requirements.txt

# Setup environment
echo " Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "  Please edit .env and add your GROQ_API_KEY"
else
    echo " .env already exists"
fi

echo ""
echo " Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your Groq API key"
echo "  2. Run: python main.py"
echo ""
