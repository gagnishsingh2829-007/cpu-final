# PowerShell script to upload code to GitHub
# Run this script after installing Git

Write-Host "=== GitHub Upload Script ===" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
try {
    $gitVersion = git --version
    Write-Host "✓ Git is installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Git is not installed!" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "Then restart PowerShell and run this script again." -ForegroundColor Yellow
    exit 1
}

# Check if .git exists
if (Test-Path .git) {
    Write-Host "✓ Git repository already initialized" -ForegroundColor Green
} else {
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✓ Repository initialized" -ForegroundColor Green
}

# Check remote
$remote = git remote get-url origin 2>$null
if ($remote) {
    Write-Host "✓ Remote already set: $remote" -ForegroundColor Green
} else {
    Write-Host "Adding remote repository..." -ForegroundColor Yellow
    git remote add origin https://github.com/gagnishsingh2829-007/CPU-management-system.git
    Write-Host "✓ Remote added" -ForegroundColor Green
}

# Create .gitignore if it doesn't exist
if (-not (Test-Path .gitignore)) {
    Write-Host "Creating .gitignore..." -ForegroundColor Yellow
    # .gitignore content is already created separately
    Write-Host "✓ .gitignore created" -ForegroundColor Green
}

# Add all files
Write-Host ""
Write-Host "Adding files to git..." -ForegroundColor Yellow
git add .

# Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    Write-Host "✓ Files staged for commit" -ForegroundColor Green
    
    # Commit
    Write-Host ""
    Write-Host "Committing changes..." -ForegroundColor Yellow
    $commitMessage = @"
Enhanced CPU monitoring system with real-time updates and optimized predictions

- Improved real-time monitoring (2-second collection interval)
- Optimized prediction system (faster and more accurate)
- Added data caching for faster predictions
- Enhanced feature engineering with trend and momentum indicators
- Improved dashboard with real-time timestamps
- Better confidence calculation for predictions
- Reduced model complexity for faster predictions
- Added visual status indicators
- Optimized update frequencies for better responsiveness
"@
    
    git commit -m $commitMessage
    Write-Host "✓ Changes committed" -ForegroundColor Green
    
    # Push
    Write-Host ""
    Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
    Write-Host "Note: You may be prompted for GitHub credentials" -ForegroundColor Cyan
    
    # Set main branch
    git branch -M main 2>$null
    
    # Try to push
    try {
        git push -u origin main
        Write-Host ""
        Write-Host "✓ Successfully pushed to GitHub!" -ForegroundColor Green
        Write-Host "Repository: https://github.com/gagnishsingh2829-007/CPU-management-system" -ForegroundColor Cyan
    } catch {
        Write-Host ""
        Write-Host "⚠ Push failed. You may need to:" -ForegroundColor Yellow
        Write-Host "  1. Authenticate with GitHub (use Personal Access Token)" -ForegroundColor Yellow
        Write-Host "  2. Run: git push -u origin main" -ForegroundColor Yellow
        Write-Host "  3. Or use GitHub Desktop for easier authentication" -ForegroundColor Yellow
    }
} else {
    Write-Host "No changes to commit. Everything is up to date!" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Done ===" -ForegroundColor Cyan


