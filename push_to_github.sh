#!/bin/bash
echo "🚀 Pushing project to GitHub..."

# Ensure we are on the main branch
git branch -M main

# Add all files (just in case)
git add .
git commit -m "Deployment update" 2>/dev/null

# Push to origin
# This will ask for username/password if not cached
git push -u origin main
