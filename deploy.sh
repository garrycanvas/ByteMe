#!/bin/bash

# SkillSwap Deployment Script
# This script helps deploy the SkillSwap application to various platforms

echo "SkillSwap Deployment Helper"
echo "=========================="

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    git add .
    git commit -m "Initial commit"
fi

echo "Choose deployment platform:"
echo "1. Railway (Recommended)"
echo "2. Render"
echo "3. Heroku"
echo "4. Local testing"

read -p "Enter choice (1-4): " choice

case $choice in
    1)
        echo "Deploying to Railway..."
        echo "1. Go to https://railway.app"
        echo "2. Connect your GitHub repository"
        echo "3. Railway will auto-detect Flask and deploy"
        ;;
    2)
        echo "Deploying to Render..."
        echo "1. Go to https://render.com"
        echo "2. Connect your GitHub repository"
        echo "3. Choose 'Web Service'"
        echo "4. Set build command: pip install -r requirements.txt"
        echo "5. Set start command: python app.py"
        ;;
    3)
        echo "Deploying to Heroku..."
        echo "Make sure you have Heroku CLI installed"
        read -p "Enter your Heroku app name: " app_name
        heroku create $app_name
        git push heroku main
        ;;
    4)
        echo "Testing locally..."
        python app.py
        ;;
    *)
        echo "Invalid choice"
        ;;
esac

echo "Deployment files created successfully!"
echo "Don't forget to:"
echo "- Set environment variables if needed"
echo "- Configure your domain if using custom domain"
echo "- Monitor your application logs"