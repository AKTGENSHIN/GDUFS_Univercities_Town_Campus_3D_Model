@echo off
setlocal
pushd "%~dp0" || exit /b 1
node tools\share.mjs
if errorlevel 1 (
  pause
) else (
  start "" ".work\share.html"
)
popd
