#!/bin/bash

# Meeting Companion - GitHub Setup Script
# This script helps you push your code to GitHub

echo "🚀 Meeting Companion - GitHub Setup"
echo "=================================="
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "❌ Git repository not initialized. Please run 'git init' first."
    exit 1
fi

# Get GitHub username
echo "📝 Please enter your GitHub username:"
read GITHUB_USERNAME

if [ -z "$GITHUB_USERNAME" ]; then
    echo "❌ GitHub username is required."
    exit 1
fi

# Repository name
REPO_NAME="meeting-companion"

echo ""
echo "🔗 Setting up remote repository..."
echo "Repository: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
echo ""

# Add remote origin
git remote add origin https://github.com/$GITHUB_USERNAME/$REPO_NAME.git 2>/dev/null || echo "Remote already exists"

# Push to GitHub
echo "📤 Pushing code to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Success! Your code has been pushed to GitHub."
    echo "🌐 Repository URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo ""
    echo "📋 Next steps:"
    echo "1. Go to https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo "2. Follow the DEPLOYMENT_GUIDE.md to deploy your app"
    echo "3. Set up your environment variables on your chosen platform"
    echo ""
    echo "🚀 Happy deploying!"
else
    echo ""
    echo "❌ Failed to push to GitHub. Please check:"
    echo "1. Repository exists at https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo "2. You have write access to the repository"
    echo "3. Your GitHub credentials are correct"
    echo ""
    echo "💡 You can also push manually:"
    echo "   git push -u origin main"
fi
