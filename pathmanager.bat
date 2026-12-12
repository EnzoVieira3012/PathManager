@echo off
REM PathManager CLI wrapper - uses full Python path
if "%~1"=="" (
    "C:\Users\enzov\AppData\Local\Programs\Python\Python312\python.exe" -m pathmanager.cli --help
) else (
    "C:\Users\enzov\AppData\Local\Programs\Python\Python312\python.exe" -m pathmanager.cli %*
)
pause