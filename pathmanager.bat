@echo off
REM PathManager CLI wrapper - uses full Python path
REM Force cmd.exe if run from PowerShell
if not "%COMSPEC%"=="" if not "cmd.exe"=="%~nxc" (
    cmd /c "%~f0" %*
    exit /b
)

set PYTHON="C:\Users\enzov\AppData\Local\Programs\Python\Python312\python.exe"

if "%~1"=="" (
    %PYTHON% -m pathmanager.cli --no-banner list --scope user
    echo.
    echo ============================================================
    echo  PathManager - Menu Rapido
    echo ============================================================
    echo.
    echo  1. Listar PATH (usuario)       -> list --scope user
    echo  2. Listar PATH (sistema)       -> list --scope system
    echo  3. Verificar PATH (usuario)    -> check --scope user
    echo  4. Verificar PATH (sistema)    -> check --scope system
    echo  5. Backup PATH (usuario)       -> backup --scope user
    echo  6. Variaveis ambiente (user)   -> env list --scope user
    echo  7. Variaveis ambiente (sys)    -> env list --scope system
    echo  8. Ajuda completa              -> --help
    echo.
    set /p escolha="Escolha opcao (1-8): "
    if "%escolha%"=="1" %PYTHON% -m pathmanager.cli list --scope user
    if "%escolha%"=="2" %PYTHON% -m pathmanager.cli list --scope system
    if "%escolha%"=="3" %PYTHON% -m pathmanager.cli check --scope user
    if "%escolha%"=="4" %PYTHON% -m pathmanager.cli check --scope system
    if "%escolha%"=="5" %PYTHON% -m pathmanager.cli backup --scope user
    if "%escolha%"=="6" %PYTHON% -m pathmanager.cli env list --scope user
    if "%escolha%"=="7" %PYTHON% -m pathmanager.cli env list --scope system
    if "%escolha%"=="8" %PYTHON% -m pathmanager.cli --help
) else (
    %PYTHON% -m pathmanager.cli %*
)
pause