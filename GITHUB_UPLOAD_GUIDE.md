# GitHub Upload Guide

## Step 1: Install Git (if not already installed)

Download and install Git from: https://git-scm.com/download/win

After installation, restart your terminal/PowerShell.

## Step 2: Initialize Git Repository

Open PowerShell in this directory and run:

```powershell
# Initialize git repository
git init

# Add the remote repository
git remote add origin https://github.com/gagnishsingh2829-007/CPU-management-system.git

# Check remote
git remote -v
```

## Step 3: Create .gitignore (if not exists)

Create a `.gitignore` file with:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
*.db
*.pkl
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Project specific
backend/cpu_monitoring.db
backend/models/*.pkl
output.log
*.log
```

## Step 4: Add and Commit Changes

```powershell
# Add all files
git add .

# Commit with message
git commit -m "Enhanced CPU monitoring system with real-time updates and optimized predictions

- Improved real-time monitoring (2-second collection interval)
- Optimized prediction system (faster and more accurate)
- Added data caching for faster predictions
- Enhanced feature engineering with trend and momentum indicators
- Improved dashboard with real-time timestamps
- Better confidence calculation for predictions
- Reduced model complexity for faster predictions
- Added visual status indicators
- Optimized update frequencies for better responsiveness"
```

## Step 5: Push to GitHub

```powershell
# Set main branch
git branch -M main

# Push to GitHub (first time)
git push -u origin main

# For subsequent updates
git push
```

## Alternative: Using GitHub Desktop

If you prefer a GUI:
1. Download GitHub Desktop: https://desktop.github.com/
2. Open GitHub Desktop
3. File > Add Local Repository
4. Select this folder
5. Click "Publish repository"
6. Enter repository name: CPU-management-system
7. Click "Publish Repository"

## Troubleshooting

### If you get authentication errors:
- Use Personal Access Token instead of password
- Generate token: GitHub Settings > Developer settings > Personal access tokens
- Use token as password when prompted

### If repository already exists on GitHub:
```powershell
git pull origin main --allow-unrelated-histories
git push -u origin main
```


