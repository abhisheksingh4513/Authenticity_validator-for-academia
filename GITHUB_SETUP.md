# GitHub Setup Guide

## Prerequisites
- Ensure you have at least 500MB free disk space
- Have a GitHub account created
- Git installed on your system

## Step 1: Initialize Git Repository

```powershell
# Initialize git (if not already done)
git init

# Check git status
git status
```

## Step 2: Configure Git (First Time Only)

```powershell
# Set your name and email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## Step 3: Stage and Commit Files

```powershell
# Add all files (respects .gitignore)
git add .

# Create initial commit
git commit -m "Initial commit: Auth-Validator application"
```

## Step 4: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `Auth-Validator` (or your preferred name)
3. Description: "Certificate authentication and validation system"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Step 5: Link Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

```powershell
# Add remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/Auth-Validator.git

# Verify remote was added
git remote -v

# Push to GitHub (first time)
git branch -M main
git push -u origin main
```

## Step 6: Authentication

When prompted for credentials:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (NOT your GitHub password)

### Creating a Personal Access Token:
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name (e.g., "Auth-Validator Project")
4. Select scopes: Check `repo` (full control of private repositories)
5. Click "Generate token"
6. **IMPORTANT**: Copy the token immediately (you won't see it again!)

## Future Commits

After the initial setup, use these commands for future changes:

```powershell
# Check what changed
git status

# Stage specific files
git add <filename>

# Or stage all changes
git add .

# Commit with a message
git commit -m "Description of changes"

# Push to GitHub
git push
```

## Common Issues and Solutions

### Disk Space Issues
- Clean up unnecessary files
- Consider moving project to a location with more space
- Use `git gc` to compress git database

### Authentication Failed
- Make sure you're using a Personal Access Token, not your password
- Check token permissions include `repo` access
- Consider using SSH keys instead (https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

### Push Rejected
```powershell
# If remote has changes you don't have locally
git pull --rebase origin main
git push
```

## What's Already Set Up

✅ `.gitignore` file created - excludes:
- Python cache files (`__pycache__/`)
- Environment files (`.env`)
- Node modules
- Virtual environments
- IDE settings
- Build outputs

## Security Reminders

⚠️ **NEVER commit these files:**
- `.env` (contains sensitive credentials)
- AWS credentials
- Database passwords
- API keys

The `.gitignore` file prevents these from being committed.

## Next Steps After Pushing

1. Add a comprehensive README.md with:
   - Project description
   - Installation instructions
   - Usage examples
   - API documentation

2. Consider adding:
   - GitHub Actions for CI/CD
   - Issue templates
   - Contributing guidelines
   - License file

3. Set up branch protection rules (Settings → Branches)

## Quick Reference

```powershell
# Common Git Commands
git status              # Check repository status
git add .               # Stage all changes
git commit -m "msg"     # Commit with message
git push                # Push to GitHub
git pull                # Pull latest changes
git log --oneline       # View commit history
git branch              # List branches
git checkout -b name    # Create new branch
```
