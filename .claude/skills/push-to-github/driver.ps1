<#
.SYNOPSIS
  Commit local changes and push them to an existing GitHub repository using a
  Personal Access Token (PAT) supplied via the GITHUB_PAT environment variable.

.DESCRIPTION
  Designed for the push-to-github skill. The PAT is read from $env:GITHUB_PAT and
  is passed to git only at push time via an in-memory HTTP Authorization header
  (git -c http.extraheader=...). The token is NEVER written to .git/config, the
  remote URL, or any file on disk.

  Behavior:
    1. Verifies git is installed and GITHUB_PAT is set.
    2. Initializes a git repo (on the target branch) if one does not exist.
    3. Sets/updates the 'origin' remote to -RepoUrl (token-free URL).
    4. Ensures a commit identity exists (sets a local fallback if missing).
    5. Stages all changes and commits them (skips commit if nothing changed).
    6. Pushes to origin/<branch> authenticating with the PAT header.

.PARAMETER Message
  Commit message. Defaults to "Update: <timestamp>".

.PARAMETER RepoUrl
  HTTPS clone URL of the existing GitHub repo, e.g.
  https://github.com/<owner>/<repo>.git
  Required on first run (when no 'origin' remote exists yet). On later runs the
  existing 'origin' is reused if omitted.

.PARAMETER Branch
  Branch to push to. Defaults to 'main'.

.EXAMPLE
  $env:GITHUB_PAT = "ghp_xxx"
  ./driver.ps1 -RepoUrl "https://github.com/me/car-dekho.git" -Message "Add docs"

.EXAMPLE
  # origin already configured from a previous run:
  ./driver.ps1 -Message "Update deployment guide"
#>
[CmdletBinding()]
param(
  [string]$Message = "",
  [string]$RepoUrl = "",
  [string]$Branch  = "main"
)

$ErrorActionPreference = "Stop"

function Fail([string]$msg) {
  Write-Error $msg
  exit 1
}

function Invoke-Git {
  # Runs git, streams output, and fails on non-zero exit.
  param([Parameter(ValueFromRemainingArguments = $true)] [string[]]$GitArgs)
  & git @GitArgs
  if ($LASTEXITCODE -ne 0) {
    Fail "git $($GitArgs -join ' ') failed with exit code $LASTEXITCODE"
  }
}

# --- 1. Preconditions -------------------------------------------------------
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Fail "git is not installed or not on PATH."
}

$pat = $env:GITHUB_PAT
if ([string]::IsNullOrWhiteSpace($pat)) {
  Fail @"
GITHUB_PAT environment variable is not set.
Set it for this session, e.g.:
    `$env:GITHUB_PAT = '<your-personal-access-token>'
or add it to your PowerShell profile. Do NOT paste the token into any file.
"@
}

# Reject a token accidentally embedded in the URL (keep origin clean).
if ($RepoUrl -match "@github\.com" -and $RepoUrl -match "https?://[^/@]+:[^/@]+@") {
  Fail "Do not embed credentials in -RepoUrl. Pass a clean https URL; the PAT comes from `$env:GITHUB_PAT."
}

# --- 2. Init repo if needed -------------------------------------------------
$insideRepo = $false
try {
  $top = & git rev-parse --is-inside-work-tree 2>$null
  if ($LASTEXITCODE -eq 0 -and $top -eq "true") { $insideRepo = $true }
} catch { $insideRepo = $false }

if (-not $insideRepo) {
  Write-Host "No git repository found. Initializing on branch '$Branch'..."
  Invoke-Git init -b $Branch
}

# --- 3. Configure origin remote --------------------------------------------
$originUrl = & git remote get-url origin 2>$null
$hasOrigin = ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace($originUrl))

if ($RepoUrl) {
  if ($hasOrigin) {
    Invoke-Git remote set-url origin $RepoUrl
  } else {
    Invoke-Git remote add origin $RepoUrl
  }
  $originUrl = $RepoUrl
} elseif (-not $hasOrigin) {
  Fail "No 'origin' remote configured. Re-run with -RepoUrl 'https://github.com/<owner>/<repo>.git'."
}
Write-Host "Remote origin -> $originUrl"

# --- 4. Ensure commit identity ---------------------------------------------
$userEmail = & git config user.email
if ([string]::IsNullOrWhiteSpace($userEmail)) {
  Invoke-Git config user.email "athakur5250@r1rcm.com"
  Invoke-Git config user.name  "athakur5250"
  Write-Host "Set local commit identity (none was configured)."
}

# --- 5. Stage & commit ------------------------------------------------------
Invoke-Git add -A
$pending = & git status --porcelain
if ([string]::IsNullOrWhiteSpace($pending)) {
  Write-Host "No changes to commit."
} else {
  if ([string]::IsNullOrWhiteSpace($Message)) {
    $Message = "Update: " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
  }
  Invoke-Git commit -m $Message
  Write-Host "Committed: $Message"
}

# --- 6. Push with PAT via in-memory auth header ----------------------------
# Token is passed only here, never persisted to .git/config or the remote URL.
$basic   = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("x-access-token:$pat"))
$header  = "AUTHORIZATION: basic $basic"

Write-Host "Pushing to origin/$Branch ..."
& git -c http.extraheader=$header push -u origin $Branch
if ($LASTEXITCODE -ne 0) {
  Fail "Push failed (exit $LASTEXITCODE). Check the PAT scope (needs 'repo'/'Contents: write'), the branch name, and that origin points at an existing repo."
}

Write-Host "Done. Pushed to $originUrl ($Branch)."
exit 0
