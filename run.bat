@echo off
chcp 65001 >nul
title VOID.ASCII - by moneygen ^| void.exe
cd /d "%~dp0"
set "PY=python"
where python >nul 2>nul || set "PY=py"
%PY% src\studio.py
if errorlevel 1 pause
