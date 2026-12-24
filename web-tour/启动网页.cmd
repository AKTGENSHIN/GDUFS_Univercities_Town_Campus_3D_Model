@echo off
setlocal
pushd "%~dp0" || exit /b 1
node server.mjs --start --lan
if errorlevel 1 (
  pause
) else (
  start "" "http://127.0.0.1:8787/"
)
popd
