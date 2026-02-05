#!/bin/bash
# EC2 Deployment Script for Movie Magic
# Run this script on your EC2 instance after cloning the repository

echo "=========================================="
echo "Movie Magic - EC2 Deployment Script"
echo "=========================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run as root. Use a regular user account."
   exit 1
fi

# Update system
echo "Updating system packages..."
sudo yum update -y 2>/dev/null || sudo apt update && sudo apt upgrade -y

# Install Python and pip if not already installed
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Installing Python 3..."
    sudo yum install python3 python3-pip -y 2>/dev/null || sudo apt install python3 python3-pip -y
fi

# Install git if not already installed
if ! command -v git &> /dev/null; then
    echo "Installing Git..."
    sudo yum install git -y 2>/dev/null || sudo apt install git -y
fi

# Create virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Check for .env file
if [ ! -f .env ]; then
    echo ""
    echo "⚠️  WARNING: .env file not found!"
    echo "Please create a .env file with your AWS credentials:"
    echo ""
    echo "AWS_REGION=us-east-1"
    echo "AWS_ACCESS_KEY_ID=your_key"
    echo "AWS_SECRET_ACCESS_KEY=your_secret"
    echo "SECRET_KEY=your-secret-key"
    echo "FLASK_ENV=production"
    echo "SNS_TOPIC_ARN=your-topic-arn"
    echo ""
    read -p "Press Enter to continue after creating .env file..."
fi

# Create systemd service file
echo "Creating systemd service..."
sudo tee /etc/systemd/system/movie-magic.service > /dev/null <<EOF
[Unit]
Description=Movie Magic Flask Application
After=network.target

[Service]
User=$(whoami)
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin"
ExecStart=$(pwd)/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd and start service
echo "Starting Movie Magic service..."
sudo systemctl daemon-reload
sudo systemctl enable movie-magic
sudo systemctl start movie-magic

# Check service status
sleep 2
if sudo systemctl is-active --quiet movie-magic; then
    echo "✅ Movie Magic service is running!"
    echo ""
    echo "Service status:"
    sudo systemctl status movie-magic --no-pager
else
    echo "❌ Service failed to start. Check logs with:"
    echo "   sudo journalctl -u movie-magic -f"
fi

echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Your application should be running on port 5000"
echo "Check status: sudo systemctl status movie-magic"
echo "View logs: sudo journalctl -u movie-magic -f"
echo "Restart: sudo systemctl restart movie-magic"
echo ""
