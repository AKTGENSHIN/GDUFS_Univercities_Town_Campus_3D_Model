@echo off
setlocal
pushd "%~dp0" || exit /b 1
node tools\share.mjs --stop
node server.mjs --stop
if errorlevel 1 pause
popd
