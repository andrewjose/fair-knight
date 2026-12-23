@echo off
REM Fair Knight regression suite (NES / GBC / Genesis) - runs in WSL.
REM Double-click: quick smoke set. Or pass options, e.g.:  "Run regression.cmd" --full --resume --out ~/fkreg-full
REM First time only: open WSL and run ./setup_wsl.sh in this folder (see README.md).
setlocal
set DIR=regression
set ARGS=%*
if "%~1"=="" set ARGS=--quick --out ~/fkreg-quick
echo Running regression in WSL: run_all.sh %ARGS%
echo.
wsl bash -lc "cd \"%DIR%\" && ./run_all.sh %ARGS%"
echo.
echo Done. Results: results.md in the --out folder (default ~/fkreg-quick inside WSL; \\wsl$ to browse).
pause
