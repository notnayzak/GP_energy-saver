#!/bin/bash

# AI Saver Energy Backend Setup Script

echo "=========================================="
echo "AI Saver Energy Backend Setup"
echo "=========================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create config directory
echo ""
echo "Creating config directory..."
mkdir -p config

# Copy .env.example to .env
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created. Please update it with your settings."
else
    echo "✓ .env file already exists"
fi

# Run migrations
echo ""
echo "Running Django migrations..."
python manage.py migrate

# Generate secret key
echo ""
echo "Generating Django secret key..."
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
echo "Your secret key: $SECRET_KEY"
echo "Please add this to your .env file as SECRET_KEY=$SECRET_KEY"

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Add your Firebase serviceAccountKey.json to the config/ directory"
echo "2. Update your .env file with the generated SECRET_KEY"
echo "3. Run 'python manage.py runserver' to start the development server"
echo "4. Run 'python manage.py generate_synthetic_data' to start data generation"
echo "5. Run 'python manage.py listen_device_commands' to start command listener"
echo ""