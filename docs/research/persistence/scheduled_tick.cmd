@echo off
setlocal
cd /d "C:\GitHub\scrabble"
"C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe" "C:\GitHub\scrabble\docs\research\persistence\supervisor.py" --session ses_d47d01ddfffeEXHWg4vEEtkNag --project-dir "C:\GitHub\scrabble" --action tick --act --resume-goal --allow-goal-resume --renew-goal-limits --ensure-service --opencode-cmd "C:\GitHub\opencode-free-setup\opencode.cmd" --opencode-config-dir "C:\GitHub\opencode-free-setup\config" >> "C:\GitHub\scrabble\docs\research\persistence\scheduler.log" 2>&1
"C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe" "C:\GitHub\scrabble\docs\research\persistence\operations_report.py" --write --min-interval-seconds 3600 >> "C:\GitHub\scrabble\docs\research\persistence\scheduler.log" 2>&1
set "GIT_SYNC_DIR=%LOCALAPPDATA%\Mitsake\git_sync"
if not exist "%GIT_SYNC_DIR%" mkdir "%GIT_SYNC_DIR%"
"C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe" "C:\GitHub\scrabble\docs\research\workflow\git_sync.py" --action sync --min-interval-seconds 1800 >> "%GIT_SYNC_DIR%\scheduler.log" 2>&1
exit /b %ERRORLEVEL%
