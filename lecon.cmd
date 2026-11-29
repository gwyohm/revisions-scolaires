@echo off
rem Lanceur Windows (cmd et PowerShell) de lecon.py. Usage : lecon setup | new | render | check | list
setlocal
set "D=%~dp0"
if exist "%D%.venv\Scripts\python.exe" goto venv
where py >nul 2>nul
if not errorlevel 1 goto launcher
where python >nul 2>nul
if not errorlevel 1 goto python
echo Python 3 introuvable : installe-le (winget install Python.Python.3.12) puis relance. 1>&2
exit /b 1
:venv
"%D%.venv\Scripts\python.exe" "%D%lecon.py" %*
exit /b %errorlevel%
:launcher
py -3 "%D%lecon.py" %*
exit /b %errorlevel%
:python
python "%D%lecon.py" %*
exit /b %errorlevel%
