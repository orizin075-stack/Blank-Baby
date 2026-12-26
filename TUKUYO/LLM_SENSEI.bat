@echo off
rem r43: a real LLM as the teacher of the child (it asks for your API key and a limit in dollars first). See OSHIEKATA.txt
setlocal
chcp 65001 >nul
set "HERE=%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PY=%HERE%python\python.exe"
if exist "%PY%" goto run
set "PY="
for %%V in (3.14 3.13 3.12) do if not defined PY (py -%%V -c "import sys" >nul 2>nul && set "PY=py -%%V")
if defined PY goto found
python -c "import sys;sys.exit(sys.version_info<(3,12))" >nul 2>nul && set "PY=python"
if defined PY goto found
echo Python 3.12 or newer was not found. Please install it from https://www.python.org/downloads/
start "" notepad "%HERE%OSHIEKATA.txt"
pause
exit /b 1
:run
"%PY%" -X utf8 -B "%HERE%system\tools\llm_sensei.py"
pause
exit /b
:found
%PY% -X utf8 -B "%HERE%system\tools\llm_sensei.py"
pause
