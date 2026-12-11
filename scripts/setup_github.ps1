# One-time setup: creates the GitHub repo, uploads every key from .env as a GitHub Secret /
# Variable, and pushes the code. After this, everything runs by itself on GitHub Actions.
#
# Prereqs (once):  winget install --id GitHub.cli   then   gh auth login
# Usage:           powershell -ExecutionPolicy Bypass -File scripts\setup_github.ps1 [-RepoName agentweather] [-Private]
param(
    [string]$RepoName = "agentweather",
    [switch]$Private
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "GitHub CLI not found. Run: winget install --id GitHub.cli ; then: gh auth login" }
gh auth status | Out-Null
if (-not (Test-Path .env)) { throw ".env not found. Copy .env.example to .env and fill in your keys first." }

$secretNames = @("OPENWEATHER_API_KEY", "AQICN_API_KEY", "HOPSWORKS_API_KEY", "HOPSWORKS_PROJECT", "HOPSWORKS_HOST", "GROQ_API_KEY", "HF_TOKEN", "TEAM_WEBHOOK_URL")
$varNames = @("CITY", "CITY_LAT", "CITY_LON", "CITY_TZ", "HF_SPACE_NAME")
$envs = @{}
Get-Content .env | Where-Object { $_ -match '^\s*([A-Z_]+)\s*=\s*(.*)\s*$' } | ForEach-Object {
    if ($_ -match '^\s*([A-Z_]+)\s*=\s*(.*)\s*$') { $envs[$Matches[1]] = $Matches[2].Trim('"').Trim("'") }
}
foreach ($required in @("HOPSWORKS_API_KEY", "OPENWEATHER_API_KEY", "AQICN_API_KEY", "GROQ_API_KEY", "HF_TOKEN")) {
    if (-not $envs[$required]) { Write-Warning "$required is empty in .env (the pipeline will fall back where it can)" }
}

# 1) git repo + GitHub remote
if (-not (Test-Path .git)) { git init -b main | Out-Null }
git add -A
git diff --cached --quiet; if (-not $?) { git commit -m "AgentWeather: initial commit" | Out-Null }
$hasRemote = (git remote) -contains "origin"
if (-not $hasRemote) {
    $vis = if ($Private) { "--private" } else { "--public" }
    gh repo create $RepoName $vis --source . --remote origin | Out-Null
}
$repo = gh repo view --json nameWithOwner -q .nameWithOwner
Write-Host "Repository: https://github.com/$repo"

# 2) secrets + variables (set BEFORE the first push so the first workflow run has them)
# --body, not a pipe: Windows PowerShell 5.1 can prepend a BOM when piping to native programs.
foreach ($n in $secretNames) { if ($envs[$n]) { gh secret set $n --body $envs[$n] --repo $repo; Write-Host "secret   $n set" } }
foreach ($n in $varNames)    { if ($envs[$n]) { gh variable set $n --body $envs[$n] --repo $repo; Write-Host "variable $n set" } }
if ($envs["HF_TOKEN"]) {
    $hfUser = (Invoke-RestMethod -Uri "https://huggingface.co/api/whoami-v2" -Headers @{ Authorization = "Bearer $($envs['HF_TOKEN'])" }).name
    $space = if ($envs["HF_SPACE_NAME"]) { $envs["HF_SPACE_NAME"] } else { "agentweather" }
    $url = ("https://" + ("$hfUser-$space".ToLower() -replace '[^a-z0-9-]', '-') + ".hf.space")
    gh variable set DASHBOARD_URL --body $url --repo $repo
    Write-Host "Dashboard will be at: $url"
}

# 3) push -> triggers: hourly pipeline (auto-backfill + first training + agents) and dashboard deploy
git push -u origin main
Write-Host "`nDone. Watch it bootstrap at https://github.com/$repo/actions - no further clicks needed."
