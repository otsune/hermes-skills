@echo off
REM google-health-oauth-refresh.cmd
REM Google Health API OAuth トークン更新（bash 版ラッパー）
REM 使い方: google-health-oauth-refresh.cmd [--check|--force|--refresh]

setlocal
set "SCRIPT_DIR=%~dp0"
set "SH=%SCRIPT_DIR%google-health-oauth-refresh.sh"

where bash >nul 2>&1
if errorlevel 1 (
  echo ERROR: bash が見つかりません。Git Bash を PATH に入れるか、次を Git Bash で実行してください:
  echo   bash "%SH%" %*
  exit /b 1
)

bash "%SH%" %*
exit /b %ERRORLEVEL%
