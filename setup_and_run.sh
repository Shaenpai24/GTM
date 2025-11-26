#!/bin/bash

echo "🚀 Setting up GTM Research Explorer..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install flask numpy scipy scikit-learn

echo "✅ Setup complete!"
echo "🌟 Starting Flask server on http://localhost:5000"
echo ""

# Run the app
python app.py
