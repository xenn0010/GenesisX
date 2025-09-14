# Designer Agent Runner
Write-Host "🧬 Starting Designer Agent..." -ForegroundColor Green
Write-Host ""

# Set your Convex URL
$env:CONVEX_BASE = "https://perceptive-armadillo-373.convex.cloud"

# Set parameters
$env:GOAL = "helix"
$env:N = "5"

Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Convex URL: $env:CONVEX_BASE"
Write-Host "  Goal: $env:GOAL"
Write-Host "  Count: $env:N"
Write-Host ""

# Run the designer agent
node designer_agent.js

Write-Host ""
Write-Host "✅ Designer Agent completed!" -ForegroundColor Green
Read-Host "Press Enter to continue"
