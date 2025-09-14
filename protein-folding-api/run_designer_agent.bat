@echo off
echo 🧬 Starting Designer Agent...
echo.

REM Set your Convex URL
set CONVEX_BASE=https://perceptive-armadillo-373.convex.cloud

REM Set parameters
set GOAL=helix
set N=5

echo Configuration:
echo   Convex URL: %CONVEX_BASE%
echo   Goal: %GOAL%
echo   Count: %N%
echo.

REM Run the designer agent
node designer_agent.js

echo.
echo ✅ Designer Agent completed!
pause
